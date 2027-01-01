//! Bounded static PNG reader. The compressed input stays borrowed across
//! IDAT boundaries. Only two unfiltered rows and the inflate window are
//! needed in addition to the destination, including for Adam7.

use super::{SIGNATURE, chunk};
use crate::{encode::Layout, filters::predict};
use nodalia_inflate::{ZlibDecoder, crc32, extend_crc32};
use std::io::{self, Read};

/// Why an image could not be decoded.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Error {
    /// Invalid structure, samples or compressed stream.
    Invalid,
    /// A damaged chunk could change pixel values or hide transparency.
    Checksum,
    /// Dimensions, scratch space or the output exceed the caller's budget.
    Limit,
    /// Requires an animation or extension-aware reader.
    Unsupported,
}

use Error::{Invalid, Limit, Unsupported};

/// Expanded output of a static PNG before allocating or decoding pixels.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Header {
    /// Width in pixels.
    pub width: u32,
    /// Height in pixels.
    pub height: u32,
    /// Channels after unpacking a palette or a transparency key.
    pub layout: Layout,
    /// True for 16-bit samples. Other depths expand to one byte per sample.
    pub deep: bool,
    /// Adam7 images require a complete destination.
    pub interlaced: bool,
    /// A pre-image EXIF chunk may require orientation handling by the host.
    pub has_exif: bool,
}

impl Header {
    /// Output bytes per pixel in the native sample layout.
    pub fn bytes_per_pixel(self) -> u64 {
        self.layout.channels() as u64 * if self.deep { 2 } else { 1 }
    }
}

/// Read the output layout up to the first IDAT header. This needs
/// neither its payload nor a pixel allocation. A successful result says
/// nothing about the validity of the image data or trailing chunks.
pub fn header(bytes: &[u8]) -> Result<Header, Error> {
    Ok(prefix(bytes)?.header)
}

/// Borrowed indexed colour table. Entries without an alpha byte are opaque.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Palette<'a> {
    /// RGB triples in file order, including unused entries.
    pub colors: &'a [[u8; 3]],
    /// One opacity per leading entry, or empty when tRNS is absent.
    pub alpha: &'a [u8],
}

/// Stored and expanded layouts up to the first IDAT, without pixel allocation.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Prefix<'a> {
    /// The expanded output.
    pub header: Header,
    /// Number of bits used per pixel on disk before filtering or compression.
    pub stored_bits: u8,
    /// Only for indexed images. Truecolour files can have a suggested palette.
    pub palette: Option<Palette<'a>>,
}

/// Read structural checksums and palette data. As with [header], the
/// compressed stream and any trailing metadata still need validation.
pub fn prefix(bytes: &[u8]) -> Result<Prefix<'_>, Error> {
    let (image, _) = Decoder::parse(bytes, u64::MAX, Scan::Header)?;
    let header = Header {
        width: image.width,
        height: image.height,
        layout: image.layout(),
        deep: image.is_16_bit(),
        interlaced: image.interlace,
        has_exif: image.exif,
    };
    let palette = (image.samples.kind == 3).then_some(Palette { colors: image.samples.palette.as_chunks::<3>().0, alpha: image.samples.alpha });
    Ok(Prefix { header, stored_bits: image.samples.bits() as u8, palette })
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Scan {
    Header,
    Eager,
    Progressive,
}

/// One static image. No pixel allocation is made during inspection.
pub struct Decoder<'a> {
    width: u32,
    height: u32,
    samples: Samples<&'a [u8]>,
    interlace: bool,
    data: &'a [u8],
    len: usize,
    icc: bool,
    exif: bool,
}

// Offsets let the input be a borrow, an owned file or a shared buffer.
// No table of offsets, even for IDATs split into one-byte fragments.
struct Data<B> {
    bytes: B,
    next: usize,
    payload: std::ops::Range<usize>,
    // Running and expected IDAT CRC for a progressive read.
    check: Option<(u32, u32)>,
}

impl<B: AsRef<[u8]>> Read for Data<B> {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        let bytes = self.bytes.as_ref();
        while self.payload.is_empty() {
            let Some(mut tail) = bytes.get(self.next..) else { return Err(io::ErrorKind::InvalidData.into()) };
            let Some(c) = chunk(&mut tail) else { return Ok(0) };
            if c.kind != b"IDAT" {
                return Ok(0);
            }
            self.next = bytes.len() - tail.len();
            let end = self.next - 4;
            self.payload = end - c.data.len()..end;
            if let Some(check) = &mut self.check {
                *check = (crc32(c.kind), c.crc);
                if self.payload.is_empty() && check.0 != check.1 {
                    return Err(io::ErrorKind::InvalidData.into());
                }
            }
        }
        let mut src = bytes.get(self.payload.clone()).ok_or(io::ErrorKind::InvalidData)?;
        let n = src.read(buf)?;
        self.payload.start += n;
        if let Some((sum, expected)) = &mut self.check {
            *sum = extend_crc32(*sum, &buf[..n]);
            if self.payload.is_empty() && *sum != *expected {
                return Err(io::ErrorKind::InvalidData.into());
            }
        }
        Ok(n)
    }
}

struct Samples<P> {
    depth: usize,
    kind: u8,
    layout: Layout,
    palette: P,
    alpha: P,
}

impl<'a> Decoder<'a> {
    /// Inspect chunk framing and enforce both the pixel limit and the byte
    /// limit on expanded samples before reading a single compressed pixel.
    /// Metadata is left to the host. APNG needs a frame-aware reader.
    pub fn new(bytes: &'a [u8], max_pixels: u64, max_bytes: u64) -> Result<Self, Error> {
        Self::inspect(bytes, max_pixels, max_bytes, false)
    }

    fn inspect(bytes: &'a [u8], max_pixels: u64, max_bytes: u64, progressive: bool) -> Result<Self, Error> {
        let mode = if progressive { Scan::Progressive } else { Scan::Eager };
        let (mut image, compressed) = Self::parse(bytes, max_pixels, mode)?;
        let count = u64::from(image.width) * u64::from(image.height);
        let stride = image.samples.layout.channels() * image.samples.sample_bytes();
        let size = count.checked_mul(stride as u64).ok_or(Limit)?;
        if size > max_bytes {
            return Err(Limit);
        }
        image.len = usize::try_from(size).map_err(|_| Limit)?;
        // DEFLATE cannot expand beyond 1032:1. Even the packed pixels
        // alone (before filter tags and padding) must fit that envelope.
        let packed = count.checked_mul(image.samples.bits() as u64).ok_or(Limit)?.div_ceil(8);
        if packed > compressed.saturating_mul(1100) {
            return Err(Invalid);
        }
        Ok(image)
    }

    fn parse(bytes: &'a [u8], max_pixels: u64, mode: Scan) -> Result<(Self, u64), Error> {
        let mut rest = bytes.strip_prefix(SIGNATURE).ok_or(Invalid)?;
        let header = chunk(&mut rest).ok_or(Invalid)?;
        if header.kind != b"IHDR" || crc32(header.tagged) != header.crc {
            return Err(Invalid);
        }
        let (&w, tail) = header.data.split_first_chunk::<4>().ok_or(Invalid)?;
        let (&h, tail) = tail.split_first_chunk::<4>().ok_or(Invalid)?;
        let &[depth, kind, 0, 0, interlace] = tail else { return Err(Invalid) };
        let (width, height) = (u32::from_be_bytes(w), u32::from_be_bytes(h));
        if width == 0 || height == 0 || width > i32::MAX as u32 || height > i32::MAX as u32 || interlace > 1 {
            return Err(Invalid);
        }
        let count = u64::from(width) * u64::from(height);
        if count > max_pixels {
            return Err(Limit);
        }
        match (kind, depth) {
            (0 | 3, 1 | 2 | 4 | 8) | (0, 16) | (2 | 4 | 6, 8 | 16) => {}
            _ => return Err(Invalid),
        }
        let mut image = Self {
            width,
            height,
            samples: Samples { depth: usize::from(depth), kind, layout: Layout::Gray, palette: &[], alpha: &[] },
            interlace: interlace == 1,
            data: &[],
            len: 0,
            icc: false,
            exif: false,
        };
        let compressed = image.scan(rest, mode)?;
        image.samples.layout = match (kind, image.samples.alpha.is_empty()) {
            (0, true) => Layout::Gray,
            (0 | 4, _) => Layout::GrayAlpha,
            (2 | 3, true) => Layout::Rgb,
            _ => Layout::Rgba,
        };
        Ok((image, compressed))
    }

    fn scan(&mut self, mut rest: &'a [u8], mode: Scan) -> Result<u64, Error> {
        let mut closed = false;
        let mut total = 0u64;
        loop {
            if mode == Scan::Header && rest.get(4..8) == Some(b"IDAT") {
                if rest[0] >= 128 || (self.samples.kind == 3 && self.samples.palette.is_empty()) {
                    return Err(Invalid);
                }
                return Ok(0);
            }
            let start = rest;
            let c = chunk(&mut rest).ok_or(Invalid)?;
            if c.data.len() > i32::MAX as usize || !c.kind.iter().all(u8::is_ascii_alphabetic) || c.kind[2].is_ascii_lowercase() {
                return Err(Invalid);
            }
            if c.kind != b"IDAT" && !self.data.is_empty() {
                closed = true;
            }
            // Only defer known metadata to the host. A damaged tRNS tag
            // can otherwise look like an unknown ancillary chunk and turn
            // transparent pixels opaque. Valid extensions remain skippable.
            let metadata =
                matches!(c.kind, b"gAMA" | b"cHRM" | b"sRGB" | b"iCCP" | b"cICP" | b"pHYs" | b"tEXt" | b"zTXt" | b"iTXt" | b"eXIf" | b"tIME");
            let deferred = metadata || (mode == Scan::Progressive && c.kind == b"IDAT");
            if !deferred && crc32(c.tagged) != c.crc {
                return Err(Error::Checksum);
            }
            match c.kind {
                b"IHDR" => return Err(Invalid),
                b"PLTE" => {
                    if !self.samples.palette.is_empty()
                        || !self.samples.alpha.is_empty()
                        || !self.data.is_empty()
                        || matches!(self.samples.kind, 0 | 4)
                        || c.data.is_empty()
                        || !c.data.len().is_multiple_of(3)
                        || c.data.len() > 768
                        || (self.samples.kind == 3 && c.data.len() / 3 > 1 << self.samples.depth)
                    {
                        return Err(Invalid);
                    }
                    self.samples.palette = c.data;
                }
                b"tRNS" => {
                    if !self.samples.alpha.is_empty() || !self.data.is_empty() {
                        return Err(Invalid);
                    }
                    match self.samples.kind {
                        3 if !c.data.is_empty() && c.data.len() <= self.samples.palette.len() / 3 => {}
                        0 | 2 if c.data.len() == self.samples.stored_channels() * 2 => {
                            if c.data.as_chunks::<2>().0.iter().any(|&v| usize::from(u16::from_be_bytes(v)) >= 1usize << self.samples.depth) {
                                return Err(Invalid);
                            }
                        }
                        _ => return Err(Invalid),
                    }
                    self.samples.alpha = c.data;
                }
                b"IDAT" => {
                    if closed || (self.samples.kind == 3 && self.samples.palette.is_empty()) {
                        return Err(Invalid);
                    }
                    if self.data.is_empty() {
                        self.data = start;
                    }
                    total += c.data.len() as u64;
                }
                b"IEND" => return if c.data.is_empty() && rest.is_empty() && total != 0 { Ok(total) } else { Err(Invalid) },
                b"acTL" | b"fcTL" | b"fdAT" => return Err(Unsupported),
                b"iCCP" => self.icc = true,
                b"eXIf" if self.data.is_empty() => self.exif = true,
                _ if c.kind[0].is_ascii_uppercase() => return Err(Unsupported),
                _ => {}
            }
        }
    }

    /// Dimensions in pixels.
    pub fn dimensions(&self) -> (u32, u32) {
        (self.width, self.height)
    }
    /// Channels after unpacking PLTE and tRNS.
    pub fn layout(&self) -> Layout {
        self.samples.layout
    }
    /// True for 16-bit samples. Lower depths are expanded to eight bits.
    pub fn is_16_bit(&self) -> bool {
        self.samples.depth == 16
    }
    /// Whether a host that needs colour management must read an iCCP chunk.
    pub fn has_icc(&self) -> bool {
        self.icc
    }
    /// Required destination size in bytes.
    pub fn byte_len(&self) -> usize {
        self.len
    }

    /// Decode to caller-owned native-endian samples. Discard all output on error.
    pub fn read_into(&self, out: &mut [u8]) -> Result<(), Error> {
        if out.len() != self.len {
            return Err(Invalid);
        }
        self.read_pixels(&mut Target::Bytes(out))?;
        if self.is_16_bit() && cfg!(target_endian = "little") {
            for word in out.as_chunks_mut::<2>().0 {
                word.swap(0, 1);
            }
        }
        Ok(())
    }

    /// Return unpacked 8-bit channels without an intermediate full image.
    pub fn samples8(&self) -> Result<Vec<u8>, Error> {
        if self.is_16_bit() {
            return Err(Invalid);
        }
        let mut out = zeros(self.len)?;
        self.read_into(&mut out)?;
        Ok(out)
    }

    /// Return full precision native 16-bit channels without an extra byte buffer.
    pub fn samples16(&self) -> Result<Vec<u16>, Error> {
        if !self.is_16_bit() {
            return Err(Invalid);
        }
        let mut out = zeros(self.len / 2)?;
        self.read_pixels(&mut Target::Words(&mut out))?;
        Ok(out)
    }

    /// Validate every filter tag, palette index, compressed byte and
    /// checksum without allocating a destination. Only indexed images
    /// need unfiltering, since every non-indexed sample pattern is legal.
    pub fn validate(&self) -> Result<(), Error> {
        self.read_pixels(&mut Target::Discard)
    }

    fn rgba_len(&self) -> Result<usize, Error> {
        (self.width as usize).checked_mul(self.height as usize).and_then(|n| n.checked_mul(4)).ok_or(Limit)
    }

    /// Convert stored samples directly to straight RGBA8 in row order.
    /// The output budget is independent of the source sample budget.
    pub fn rgba8(&self, max_bytes: u64) -> Result<Vec<u8>, Error> {
        let len = self.rgba_len()?;
        if len as u64 > max_bytes {
            return Err(Limit);
        }
        let mut bytes = zeros(len)?;
        self.read_rgba8_into(&mut bytes)?;
        Ok(bytes)
    }

    /// Fill a packed RGBA8 surface without retaining a second decoded image.
    /// Colour keys are evaluated before rounding 16-bit channels. On failure
    /// discard the destination, which may contain a partially decoded image.
    pub fn read_rgba8_into(&self, dst: &mut [u8]) -> Result<(), Error> {
        if self.rgba_len()? != dst.len() {
            return Err(Invalid);
        }
        if self.samples.layout == Layout::Rgba && !self.is_16_bit() {
            return self.read_into(dst);
        }
        self.read_pixels(&mut Target::Rgba { dst, layout: self.samples.layout, deep: self.is_16_bit() })
    }

    /// Decode to premultiplied RGBA8, rounding to the nearest byte.
    /// As for [Self::read_rgba8_into], discard the destination on failure.
    pub fn read_premultiplied_rgba8_into(&self, dst: &mut [u8]) -> Result<(), Error> {
        self.read_rgba8_into(dst)?;
        for [r, g, b, a] in dst.as_chunks_mut::<4>().0 {
            if *a != 255 {
                let premultiply = |v: u8| ((u16::from(v) * u16::from(*a) + 127) / 255) as u8;
                *r = premultiply(*r);
                *g = premultiply(*g);
                *b = premultiply(*b);
            }
        }
        Ok(())
    }

    fn read_pixels(&self, out: &mut Target<'_>) -> Result<(), Error> {
        let mut input = ZlibDecoder::new(Data { bytes: self.data, next: 0, payload: 0..0, check: None });
        let (w, h) = (self.width as usize, self.height as usize);
        // Full-width direct samples can use the destination for prediction
        // history. Delay the endian swap until the final row is complete.
        if !self.interlace
            && self.samples.kind != 3
            && self.samples.depth >= 8
            && self.samples.alpha.is_empty()
            && let Target::Bytes(bytes) = out
        {
            let stride = self.row_size(w)?;
            let distance = self.samples.bits() / 8;
            let mut rows = bytes.chunks_exact_mut(stride);
            if let Some(first) = rows.next() {
                let mut tag = [0];
                input.read_exact(&mut tag).map_err(|_| Invalid)?;
                input.read_exact(first).map_err(|_| Invalid)?;
                // No prior scanline. Up is None, Paeth is Sub.
                match tag[0] {
                    0 | 2 => {}
                    1 | 4 => sub(first, distance),
                    3 => {
                        for i in distance..first.len() {
                            first[i] = first[i].wrapping_add(first[i - distance] / 2);
                        }
                    }
                    _ => return Err(Invalid),
                }
                let mut prior = first;
                for row in rows {
                    input.read_exact(&mut tag).map_err(|_| Invalid)?;
                    input.read_exact(row).map_err(|_| Invalid)?;
                    unfilter(tag[0], row, prior, distance)?;
                    prior = row;
                }
            }
            return input.finish_exact().map_err(|_| Invalid);
        }
        let skip = matches!(out, Target::Discard) && self.samples.kind != 3;
        let width = self.row_size(w)?;
        let mut prior = zeros(if skip { 0 } else { width })?;
        let mut row = zeros(if skip { width.min(8192) } else { width })?;
        let passes = if self.interlace { &ADAM7[..] } else { &[(0, 0, 1, 1)][..] };
        for &(x, y, dx, dy) in passes {
            if x >= w || y >= h {
                continue;
            }
            let n = (w - x).div_ceil(dx);
            let len = self.row_size(n)?;
            if !skip {
                prior[..len].fill(0);
            }
            for line in (y..h).step_by(dy) {
                let mut tag = [0];
                input.read_exact(&mut tag).map_err(|_| Invalid)?;
                if skip {
                    if tag[0] > 4 {
                        return Err(Invalid);
                    }
                    let mut left = len;
                    while left != 0 {
                        let count = left.min(row.len());
                        input.read_exact(&mut row[..count]).map_err(|_| Invalid)?;
                        left -= count;
                    }
                    continue;
                }
                input.read_exact(&mut row[..len]).map_err(|_| Invalid)?;
                unfilter(tag[0], &mut row[..len], &prior[..len], self.samples.bits().div_ceil(8))?;
                self.samples.scatter(&row[..len], line * w + x, dx, n, out)?;
                std::mem::swap(&mut prior, &mut row);
            }
        }
        input.finish_exact().map_err(|_| Invalid)
    }

    fn row_size(&self, width: usize) -> Result<usize, Error> {
        usize::try_from((width as u64 * self.samples.bits() as u64).div_ceil(8)).map_err(|_| Limit)
    }
}

impl<P: AsRef<[u8]>> Samples<P> {
    fn stored_channels(&self) -> usize {
        match self.kind {
            0 | 3 => 1,
            2 => 3,
            4 => 2,
            _ => 4,
        }
    }
    fn bits(&self) -> usize {
        self.stored_channels() * self.depth
    }
    fn sample_bytes(&self) -> usize {
        if self.depth == 16 { 2 } else { 1 }
    }

    fn scatter(&self, row: &[u8], start: usize, step: usize, count: usize, out: &mut Target<'_>) -> Result<(), Error> {
        let palette = self.palette.as_ref();
        let alpha = self.alpha.as_ref();
        let channels = self.layout.channels();
        let stride = channels * self.sample_bytes();
        if self.depth >= 8 && self.kind != 3 && alpha.is_empty() && step == 1 {
            out.put(start * stride, row);
            return Ok(());
        }
        let stored = self.stored_channels() * self.sample_bytes();
        for i in 0..count {
            let offset = (start + i * step) * stride;
            if self.depth < 8 || self.kind == 3 {
                let per = 8 / self.depth;
                let mask = (1usize << self.depth) - 1;
                let v = usize::from(row[i / per] >> ((per - 1 - i % per) * self.depth)) & mask;
                if self.kind == 3 {
                    let rgb = palette.get(v * 3..v * 3 + 3).ok_or(Invalid)?;
                    let a = alpha.get(v).copied().unwrap_or(255);
                    out.put(offset, &[rgb[0], rgb[1], rgb[2], a][..channels]);
                } else {
                    let a = if alpha == [0, v as u8] { 0 } else { 255 };
                    out.put(offset, &[(v * 255 / mask) as u8, a][..channels]);
                }
            } else {
                let pixel = &row[i * stored..(i + 1) * stored];
                if alpha.is_empty() {
                    out.put(offset, pixel);
                } else {
                    let a = if self.depth == 16 { pixel == alpha } else { pixel.iter().copied().eq(alpha.iter().skip(1).step_by(2).copied()) };
                    let mut complete = [if a { 0 } else { 255 }; 8];
                    complete[..stored].copy_from_slice(pixel);
                    out.put(offset, &complete[..stride]);
                }
            }
        }
        Ok(())
    }
}

/// Pausable, top-to-bottom decoder for static, non-interlaced images.
/// Holds the input handle, a zlib window, two packed rows and at most
/// 1024 bytes of palette and transparency. No full-size pixel allocation.
pub struct Rows<B> {
    input: Option<ZlibDecoder<Data<B>>>,
    samples: Samples<Vec<u8>>,
    prior: Vec<u8>,
    row: Vec<u8>,
    width: u32,
    height: u32,
    left: u32,
    line: usize,
}

impl<B: AsRef<[u8]>> Rows<B> {
    /// Apply the same framing, checksum and expanded output budgets as
    /// [Decoder::new]. The source must keep returning the same bytes.
    /// Adam7 requires a full destination and returns [Error::Unsupported].
    pub fn new(bytes: B, max_pixels: u64, max_bytes: u64) -> Result<Self, Error> {
        Self::open(bytes, max_pixels, max_bytes, false)
    }

    /// Check IDAT payloads as zlib consumes them. Like [Self::new], this
    /// verifies the chunk framing and all colour-critical metadata first.
    /// A damaged payload can fail during [Self::read_row] with [Error::Invalid].
    /// Treat all rows as provisional until the last row succeeds.
    pub fn progressive(bytes: B, max_pixels: u64, max_bytes: u64) -> Result<Self, Error> {
        Self::open(bytes, max_pixels, max_bytes, true)
    }

    fn open(bytes: B, max_pixels: u64, max_bytes: u64, progressive: bool) -> Result<Self, Error> {
        let source = bytes.as_ref();
        let image = match Decoder::inspect(source, max_pixels, max_bytes, progressive) {
            // Callers may delegate unsupported layouts or metadata tails
            // to a compatibility decoder. Keep checksums strict on that path.
            Err(Invalid | Unsupported) if progressive => Decoder::new(source, max_pixels, max_bytes)?,
            result => result?,
        };
        if image.interlace {
            return Err(Unsupported);
        }
        let packed = image.row_size(image.width as usize)?;
        let (width, height) = image.dimensions();
        let next = source.len() - image.data.len();
        let line = image.len / height as usize;
        let s = image.samples;
        let samples = Samples { depth: s.depth, kind: s.kind, layout: s.layout, palette: s.palette.to_vec(), alpha: s.alpha.to_vec() };
        Ok(Self {
            input: Some(ZlibDecoder::new(Data { bytes, next, payload: 0..0, check: progressive.then_some((0, 0)) })),
            samples,
            prior: zeros(packed)?,
            row: zeros(packed)?,
            width,
            height,
            left: height,
            line,
        })
    }

    /// Original dimensions, independent of how many rows remain.
    pub fn dimensions(&self) -> (u32, u32) {
        (self.width, self.height)
    }

    /// Number of bytes in one unpacked row.
    pub fn row_bytes(&self) -> usize {
        self.line
    }

    /// Channels after unpacking PLTE and tRNS.
    pub fn layout(&self) -> Layout {
        self.samples.layout
    }

    /// True for samples returned as native-endian 16-bit words.
    pub fn is_16_bit(&self) -> bool {
        self.samples.depth == 16
    }

    /// Fill exactly one row. The last row verifies the zlib trailer and
    /// rejects excess data before returning true. Subsequent calls return
    /// false. Discard all rows on error, including already delivered rows.
    pub fn read_row(&mut self, dst: &mut [u8]) -> Result<bool, Error> {
        if self.left == 0 {
            return Ok(false);
        }
        if dst.len() != self.line {
            return Err(Invalid);
        }
        let deep = self.is_16_bit();
        self.next_row(&mut Target::Bytes(dst))?;
        if deep && cfg!(target_endian = "little") {
            for word in dst.as_chunks_mut::<2>().0 {
                word.swap(0, 1);
            }
        }
        Ok(true)
    }

    /// Like [Self::read_row], returning straight RGBA8 in exactly width × 4
    /// bytes. Match [Decoder::read_rgba8_into] for packed and deep samples.
    /// The last row verifies the entire compressed stream before success.
    pub fn read_rgba8(&mut self, dst: &mut [u8]) -> Result<bool, Error> {
        if self.left == 0 {
            return Ok(false);
        }
        if (self.width as usize).checked_mul(4) != Some(dst.len()) {
            return Err(Invalid);
        }
        let layout = self.layout();
        let deep = self.is_16_bit();
        if layout == Layout::Rgba && !deep {
            return self.read_row(dst);
        }
        self.next_row(&mut Target::Rgba { dst, layout, deep })?;
        Ok(true)
    }

    fn next_row(&mut self, target: &mut Target<'_>) -> Result<(), Error> {
        let mut input = self.input.take().ok_or(Invalid)?;
        let mut tag = [0];
        input.read_exact(&mut tag).map_err(|_| Invalid)?;
        input.read_exact(&mut self.row).map_err(|_| Invalid)?;
        unfilter(tag[0], &mut self.row, &self.prior, self.samples.bits().div_ceil(8))?;
        self.samples.scatter(&self.row, 0, 1, self.width as usize, target)?;
        std::mem::swap(&mut self.prior, &mut self.row);
        if self.left == 1 {
            input.finish_exact().map_err(|_| Invalid)?;
        } else {
            self.input = Some(input);
        }
        self.left -= 1;
        Ok(())
    }
}

const ADAM7: [(usize, usize, usize, usize); 7] = [(0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)];

fn zeros<T: Default + Clone>(len: usize) -> Result<Vec<T>, Error> {
    let mut v = Vec::new();
    v.try_reserve_exact(len).map_err(|_| Limit)?;
    v.resize(len, T::default());
    Ok(v)
}

enum Target<'a> {
    Bytes(&'a mut [u8]),
    Words(&'a mut [u16]),
    Discard,
    Rgba { dst: &'a mut [u8], layout: Layout, deep: bool },
}

fn expand<const N: usize>(dst: &mut [[u8; 4]], src: &[u8], pixel: impl Fn([u8; N]) -> [u8; 4]) {
    for (out, &sample) in dst.iter_mut().zip(src.as_chunks::<N>().0) {
        *out = pixel(sample);
    }
}

fn narrow(hi: u8, lo: u8) -> u8 {
    ((u32::from(u16::from_be_bytes([hi, lo])) + 128) / 257) as u8
}

impl Target<'_> {
    fn put(&mut self, start: usize, data: &[u8]) {
        match self {
            Self::Discard => {}
            Self::Rgba { dst, layout, deep } => {
                let stride = layout.channels() * if *deep { 2 } else { 1 };
                let start = start / stride * 4;
                let out = dst[start..].as_chunks_mut::<4>().0;
                // Select the source stride once per span. Fixed-size samples let the
                // compiler expand an entire scanline without per-pixel layout checks.
                match (*layout, *deep) {
                    (Layout::Gray, false) => expand(out, data, |[g]| [g, g, g, 255]),
                    (Layout::GrayAlpha, false) => expand(out, data, |[g, a]| [g, g, g, a]),
                    (Layout::Rgb, false) => expand(out, data, |[r, g, b]| [r, g, b, 255]),
                    (Layout::Rgba, false) => expand(out, data, |rgba: [u8; 4]| rgba),
                    (Layout::Gray, true) => expand(out, data, |[hi, lo]| {
                        let g = narrow(hi, lo);
                        [g, g, g, 255]
                    }),
                    (Layout::GrayAlpha, true) => expand(out, data, |[hi, lo, a, b]| {
                        let g = narrow(hi, lo);
                        [g, g, g, narrow(a, b)]
                    }),
                    (Layout::Rgb, true) => expand(out, data, |[r, rr, g, gg, b, bb]| [narrow(r, rr), narrow(g, gg), narrow(b, bb), 255]),
                    (Layout::Rgba, true) => {
                        expand(out, data, |[r, rr, g, gg, b, bb, a, aa]| [narrow(r, rr), narrow(g, gg), narrow(b, bb), narrow(a, aa)])
                    }
                }
            }
            Self::Bytes(buf) => {
                let dst = &mut buf[start..start + data.len()];
                dst.copy_from_slice(data);
            }
            Self::Words(buf) => {
                for (d, s) in buf[start / 2..].iter_mut().zip(data.as_chunks::<2>().0) {
                    *d = u16::from_be_bytes(*s);
                }
            }
        }
    }
}

fn sub(row: &mut [u8], distance: usize) {
    if distance == 4 {
        let mut last = [0u8; 4];
        for px in row.as_chunks_mut::<4>().0 {
            for i in 0..4 {
                last[i] = last[i].wrapping_add(px[i]);
            }
            *px = last;
        }
        return;
    }
    for i in distance..row.len() {
        row[i] = row[i].wrapping_add(row[i - distance]);
    }
}

// Track independent channel histories. This also keeps sub-byte pixels
// byte-aligned for filtering, before unpacking.
fn horizontal<const N: usize, const PAETH: bool>(row: &mut [u8], prior: &[u8]) {
    let mut left = [0; N];
    let mut corner = [0; N];
    for (pixel, &up) in row.as_chunks_mut::<N>().0.iter_mut().zip(prior.as_chunks::<N>().0) {
        // For RGB Paeth, an exact match cancels the diagonal in left + up - corner.
        // Test the whole pixel: a single differing channel still needs prediction.
        if PAETH && N == 3 && left == corner {
            for i in 0..N {
                pixel[i] = pixel[i].wrapping_add(up[i]);
            }
        } else if PAETH && N == 3 && up == corner {
            for i in 0..N {
                pixel[i] = pixel[i].wrapping_add(left[i]);
            }
        } else {
            for i in 0..N {
                let value = if PAETH { predict(left[i], up[i], corner[i]) } else { (left[i] & up[i]) + ((left[i] ^ up[i]) >> 1) };
                pixel[i] = pixel[i].wrapping_add(value);
            }
        }
        left = *pixel;
        corner = up;
    }
}

// A zero Paeth residual repeats the upper sample when left and corner
// coincide. That equality then holds for the whole zero run. A constant
// upper neighbour instead propagates the sample on the left. Both cases
// are common between edges in RGBA artwork.
fn paeth_runs(row: &mut [u8], prior: &[u8]) {
    let mut left = [0; 4];
    let mut corner = [0; 4];
    for (block, up) in row.chunks_mut(32).zip(prior.chunks(32)) {
        let above = up.as_chunks::<4>().0;
        if block == [0; 32] {
            if left == corner {
                block.copy_from_slice(up);
                left = above[7];
                corner = left;
                continue;
            }
            if above.iter().all(|v| *v == corner) {
                block.as_chunks_mut::<4>().0.fill(left);
                continue;
            }
        }
        for (pixel, &u) in block.as_chunks_mut::<4>().0.iter_mut().zip(above) {
            for i in 0..4 {
                pixel[i] = pixel[i].wrapping_add(predict(left[i], u[i], corner[i]));
            }
            left = *pixel;
            corner = u;
        }
    }
}

// On a ramp the vertical difference can be constant. The first
// pixel gives that difference. Check every other byte before writing:
// if the left and corner coincide, Paeth chooses up. If up equals
// the corner it chooses left. If left equals up it chooses that byte.
// These identities remain exact even at byte wraparound.
fn vertical_delta(row: &mut [u8], prior: &[u8]) -> bool {
    let Some((&delta, rest)) = row.split_first_chunk::<4>() else { return false };
    if delta == [0; 4] {
        return false;
    }
    let (groups, tail) = rest.as_chunks::<16>();
    let (upper, above_tail) = prior[4..].as_chunks::<16>();
    let (corner, corner_tail) = prior[..rest.len()].as_chunks::<16>();
    for ((residual, up), prev) in groups.iter().zip(upper).zip(corner) {
        let mut valid = true;
        for i in 0..16 {
            let dx = up[i].wrapping_sub(prev[i]);
            let dy = delta[i % 4];
            let r = residual[i];
            valid &= ((r == 0) & ((dy == 0) | (dx == 0))) | ((dx == dy) & (r == dy));
        }
        if !valid {
            return false;
        }
    }
    for (i, &r) in tail.iter().enumerate() {
        let dx = above_tail[i].wrapping_sub(corner_tail[i]);
        let dy = delta[i % 4];
        if !(r == 0 && (dy == 0 || dx == 0) || dx == dy && r == dy) {
            return false;
        }
    }
    for (pixel, up) in row.as_chunks_mut::<4>().0.iter_mut().zip(prior.as_chunks::<4>().0) {
        for i in 0..4 {
            pixel[i] = up[i].wrapping_add(delta[i]);
        }
    }
    true
}

fn reconstruct<const PAETH: bool>(row: &mut [u8], prior: &[u8], distance: usize) -> Result<(), Error> {
    match distance {
        1 => horizontal::<1, PAETH>(row, prior),
        2 => horizontal::<2, PAETH>(row, prior),
        3 => horizontal::<3, PAETH>(row, prior),
        4 => horizontal::<4, PAETH>(row, prior),
        6 => horizontal::<6, PAETH>(row, prior),
        8 => horizontal::<8, PAETH>(row, prior),
        _ => return Err(Invalid),
    }
    Ok(())
}

fn unfilter(tag: u8, row: &mut [u8], prior: &[u8], distance: usize) -> Result<(), Error> {
    match tag {
        0 => {}
        1 => sub(row, distance),
        2 => {
            for (b, up) in row.iter_mut().zip(prior) {
                *b = b.wrapping_add(*up);
            }
        }
        3 => reconstruct::<false>(row, prior, distance)?,
        4 if distance == 4 && row.len() >= 68 && vertical_delta(row, prior) => {}
        4 if distance == 4 && row.as_chunks::<32>().0.iter().take(8).any(|block| *block == [0; 32]) => paeth_runs(row, prior),
        4 => reconstruct::<true>(row, prior, distance)?,
        _ => return Err(Invalid),
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::{horizontal, vertical_delta};

    #[test]
    fn rgb_paeth_shortcuts_match_scalar_prediction_across_edges() {
        // A flat upper run, a matching left neighbour, a single-channel
        // change and a transition back to general prediction. Include wraps.
        let prior = [[80, 90, 255], [80, 90, 255], [80, 91, 255], [255, 0, 0], [1, 0, 0], [1, 0, 0]];
        let expected = [[3u8, 10, 0], [200, 125, 3], [80, 91, 255], [255, 0, 1], [92, 0, 255], [1, 0, 0]];
        let mut row = expected;
        let mut left = [0; 3];
        let mut corner = [0; 3];
        for ((pixel, original), up) in row.iter_mut().zip(expected).zip(prior) {
            for i in 0..3 {
                pixel[i] = original[i].wrapping_sub(super::predict(left[i], up[i], corner[i]));
            }
            left = original;
            corner = up;
        }
        horizontal::<3, true>(row.as_flattened_mut(), prior.as_flattened());
        assert_eq!(row, expected);
    }

    #[test]
    fn constant_vertical_offsets_match_paeth_or_leave_the_row_untouched() {
        for width in 17..64 {
            for dy in [1u8, 17, 127, 128, 191, 255] {
                let mut up = vec![];
                let mut residuals = vec![];
                for x in 0..width {
                    up.extend_from_slice(&[x as u8, 17, dy.wrapping_mul(x as u8), 255]);
                    residuals.extend_from_slice(&[0, if x == 0 { dy } else { 0 }, dy, 0]);
                }
                let mut reference = residuals.clone();
                horizontal::<4, true>(&mut reference, &up);
                let mut row = residuals.clone();
                assert!(vertical_delta(&mut row, &up));
                assert_eq!(row, reference);
                for at in [4, 17, row.len() - 2, row.len() - 1] {
                    let mut changed = residuals.clone();
                    changed[at] ^= 1;
                    let mut out = changed.clone();
                    assert!(!vertical_delta(&mut out, &up));
                    assert_eq!(out, changed);
                }
            }
        }
    }
}
