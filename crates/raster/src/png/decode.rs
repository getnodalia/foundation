//! Bounded static PNG reader. The compressed input stays borrowed across
//! IDAT boundaries. Only two unfiltered rows and the inflate window are
//! needed in addition to the destination, including for Adam7.

use super::{SIGNATURE, chunk};
use crate::{encode::Layout, filters::predict};
use nodalia_inflate::{ZlibDecoder, crc32};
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

/// One static image. No pixel allocation is made during inspection.
pub struct Decoder<'a> {
    width: u32,
    height: u32,
    depth: usize,
    kind: u8,
    interlace: bool,
    palette: &'a [u8],
    alpha: &'a [u8],
    data: &'a [u8],
    layout: Layout,
    len: usize,
    icc: bool,
}

// Compressed bytes across consecutive, already checked chunks. No list of
// offsets to allocate, even for an IDAT sequence split one byte at a time.
struct Data<'a> {
    chunks: &'a [u8],
    current: &'a [u8],
}

impl Read for Data<'_> {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        while self.current.is_empty() {
            let Some(c) = chunk(&mut self.chunks) else { return Ok(0) };
            if c.kind != b"IDAT" {
                self.chunks = &[];
                return Ok(0);
            }
            self.current = c.data;
        }
        self.current.read(buf)
    }
}

impl<'a> Decoder<'a> {
    /// Inspect chunk framing and enforce both the pixel limit and the byte
    /// limit on expanded samples before reading a single compressed pixel.
    /// Metadata is left to the host. APNG needs a frame-aware reader.
    pub fn new(bytes: &'a [u8], max_pixels: u64, max_bytes: u64) -> Result<Self, Error> {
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
            depth: usize::from(depth),
            kind,
            interlace: interlace == 1,
            palette: &[],
            alpha: &[],
            data: &[],
            layout: Layout::Gray,
            len: 0,
            icc: false,
        };
        let compressed = image.scan(rest)?;
        image.layout = match (kind, image.alpha.is_empty()) {
            (0, true) => Layout::Gray,
            (0 | 4, _) => Layout::GrayAlpha,
            (2 | 3, true) => Layout::Rgb,
            _ => Layout::Rgba,
        };
        let stride = image.layout.channels() * image.sample_bytes();
        let size = count.checked_mul(stride as u64).ok_or(Limit)?;
        if size > max_bytes {
            return Err(Limit);
        }
        image.len = usize::try_from(size).map_err(|_| Limit)?;
        // DEFLATE cannot expand beyond 1032:1. Even the packed pixels
        // alone (before filter tags and padding) must fit that envelope.
        let packed = count.checked_mul(image.bits() as u64).ok_or(Limit)?.div_ceil(8);
        if packed > compressed.saturating_mul(1100) {
            return Err(Invalid);
        }
        Ok(image)
    }

    fn scan(&mut self, mut rest: &'a [u8]) -> Result<u64, Error> {
        let mut closed = false;
        let mut total = 0u64;
        loop {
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
            if !metadata && crc32(c.tagged) != c.crc {
                return Err(Error::Checksum);
            }
            match c.kind {
                b"IHDR" => return Err(Invalid),
                b"PLTE" => {
                    if !self.palette.is_empty()
                        || !self.alpha.is_empty()
                        || !self.data.is_empty()
                        || matches!(self.kind, 0 | 4)
                        || c.data.is_empty()
                        || !c.data.len().is_multiple_of(3)
                        || c.data.len() > 768
                        || (self.kind == 3 && c.data.len() / 3 > 1 << self.depth)
                    {
                        return Err(Invalid);
                    }
                    self.palette = c.data;
                }
                b"tRNS" => {
                    if !self.alpha.is_empty() || !self.data.is_empty() {
                        return Err(Invalid);
                    }
                    match self.kind {
                        3 if !c.data.is_empty() && c.data.len() <= self.palette.len() / 3 => {}
                        0 | 2 if c.data.len() == self.stored_channels() * 2 => {
                            if c.data.as_chunks::<2>().0.iter().any(|&v| usize::from(u16::from_be_bytes(v)) >= 1usize << self.depth) {
                                return Err(Invalid);
                            }
                        }
                        _ => return Err(Invalid),
                    }
                    self.alpha = c.data;
                }
                b"IDAT" => {
                    if closed || (self.kind == 3 && self.palette.is_empty()) {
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
                _ if c.kind[0].is_ascii_uppercase() => return Err(Unsupported),
                _ => {}
            }
        }
    }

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

    /// Dimensions in pixels.
    pub fn dimensions(&self) -> (u32, u32) {
        (self.width, self.height)
    }
    /// Channels after unpacking PLTE and tRNS.
    pub fn layout(&self) -> Layout {
        self.layout
    }
    /// True for 16-bit samples. Lower depths are expanded to eight bits.
    pub fn is_16_bit(&self) -> bool {
        self.depth == 16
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
        if self.layout == Layout::Rgba && !self.is_16_bit() {
            return self.read_into(dst);
        }
        self.read_pixels(&mut Target::Rgba { dst, layout: self.layout, deep: self.is_16_bit() })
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
        let mut input = ZlibDecoder::new(Data { chunks: self.data, current: &[] });
        let (w, h) = (self.width as usize, self.height as usize);
        // Full-width direct samples can use the destination for prediction
        // history. Delay the endian swap until the final row is complete.
        if !self.interlace
            && self.kind != 3
            && self.depth >= 8
            && self.alpha.is_empty()
            && let Target::Bytes(bytes) = out
        {
            let stride = self.row_size(w)?;
            let distance = self.bits() / 8;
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
        let skip = matches!(out, Target::Discard) && self.kind != 3;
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
                unfilter(tag[0], &mut row[..len], &prior[..len], self.bits().div_ceil(8))?;
                self.scatter(&row[..len], line * w + x, dx, n, out)?;
                std::mem::swap(&mut prior, &mut row);
            }
        }
        input.finish_exact().map_err(|_| Invalid)
    }

    fn row_size(&self, width: usize) -> Result<usize, Error> {
        usize::try_from((width as u64 * self.bits() as u64).div_ceil(8)).map_err(|_| Limit)
    }

    fn scatter(&self, row: &[u8], start: usize, step: usize, count: usize, out: &mut Target<'_>) -> Result<(), Error> {
        let channels = self.layout.channels();
        let stride = channels * self.sample_bytes();
        if self.depth >= 8 && self.kind != 3 && self.alpha.is_empty() && step == 1 {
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
                    let rgb = self.palette.get(v * 3..v * 3 + 3).ok_or(Invalid)?;
                    let a = self.alpha.get(v).copied().unwrap_or(255);
                    out.put(offset, &[rgb[0], rgb[1], rgb[2], a][..channels]);
                } else {
                    let a = if self.alpha == [0, v as u8] { 0 } else { 255 };
                    out.put(offset, &[(v * 255 / mask) as u8, a][..channels]);
                }
            } else {
                let pixel = &row[i * stored..(i + 1) * stored];
                if self.alpha.is_empty() {
                    out.put(offset, pixel);
                } else {
                    let a =
                        if self.depth == 16 { pixel == self.alpha } else { pixel.iter().copied().eq(self.alpha.iter().skip(1).step_by(2).copied()) };
                    let mut complete = [if a { 0 } else { 255 }; 8];
                    complete[..stored].copy_from_slice(pixel);
                    out.put(offset, &complete[..stride]);
                }
            }
        }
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

impl Target<'_> {
    fn put(&mut self, start: usize, data: &[u8]) {
        match self {
            Self::Discard => {}
            Self::Rgba { dst, layout, deep } => {
                let stride = layout.channels() * if *deep { 2 } else { 1 };
                let start = start / stride * 4;
                for (pixel, src) in dst[start..].as_chunks_mut::<4>().0.iter_mut().zip(data.chunks_exact(stride)) {
                    let value = |channel: usize| {
                        if *deep {
                            let i = 2 * channel;
                            let word = u16::from_be_bytes([src[i], src[i + 1]]);
                            ((u32::from(word) + 128) / 257) as u8
                        } else {
                            src[channel]
                        }
                    };
                    *pixel = match layout {
                        Layout::Gray => [value(0), value(0), value(0), 255],
                        Layout::GrayAlpha => [value(0), value(0), value(0), value(1)],
                        Layout::Rgb => [value(0), value(1), value(2), 255],
                        Layout::Rgba => [value(0), value(1), value(2), value(3)],
                    };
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
        for i in 0..N {
            let value = if PAETH { predict(left[i], up[i], corner[i]) } else { (left[i] & up[i]) + ((left[i] ^ up[i]) >> 1) };
            pixel[i] = pixel[i].wrapping_add(value);
        }
        left = *pixel;
        corner = up;
    }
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
        4 => reconstruct::<true>(row, prior, distance)?,
        _ => return Err(Invalid),
    }
    Ok(())
}
