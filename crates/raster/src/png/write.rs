//! Streaming PNG framing for prefiltered, compressed samples.
//! Callers supply one zlib stream, optionally split over many writes.
//! The caller owns pixel filtering, compression and Adam7 pass ordering.

use super::{SIGNATURE, density_chunk};
use crate::encode::Layout;
use nodalia_inflate::{crc32, extend_crc32};
use std::io::{self, Write};

/// Stored pixels and their interpretation.
#[derive(Clone, Copy)]
pub enum Format<'a> {
    /// Direct samples in PNG channel order. Sixteen-bit words are big endian.
    Direct {
        /// Channel order.
        layout: Layout,
        /// Sixteen-bit samples when true, eight-bit samples otherwise.
        deep: bool,
    },
    /// Packed indices. The caller packs each row separately.
    Indexed {
        /// One, two, four or eight bits per index.
        bits: u8,
        /// RGB triples, including any unused entries.
        palette: &'a [[u8; 3]],
        /// One optional, fully transparent entry.
        transparent: Option<u8>,
    },
}

/// Optional declarations written before the first IDAT.
#[derive(Clone, Copy, Default)]
pub struct Metadata<'a> {
    /// Uncompressed profile, compressed once by the writer.
    pub icc: Option<&'a [u8]>,
    /// TIFF payload for eXIf.
    pub exif: Option<&'a [u8]>,
    /// Horizontal and vertical pixels per metre.
    pub density: Option<(u32, u32)>,
    /// sTER order, zero for cross-fuse or one for divergent-fuse.
    pub stereo: Option<u8>,
}

fn invalid(message: &'static str) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidInput, message)
}

fn chunk(out: &mut impl Write, kind: &[u8; 4], parts: &[&[u8]]) -> io::Result<()> {
    let len = parts
        .iter()
        .try_fold(0usize, |sum, p| sum.checked_add(p.len()))
        .filter(|&n| n <= i32::MAX as usize)
        .ok_or_else(|| invalid("PNG chunk too large"))?;
    out.write_all(&(len as u32).to_be_bytes())?;
    out.write_all(kind)?;
    let mut crc = crc32(kind);
    for part in parts {
        out.write_all(part)?;
        crc = extend_crc32(crc, part);
    }
    out.write_all(&crc.to_be_bytes())
}

/// A PNG writer. Discard its output after any I/O failure. Only
/// [Writer::finish] writes the end marker and flushes the destination.
pub struct Writer<W> {
    out: W,
    started: bool,
    failed: bool,
}

impl<W: Write> Writer<W> {
    /// Validate dimensions and declarations before writing the header.
    pub fn new(mut out: W, width: u32, height: u32, format: Format<'_>, interlaced: bool, meta: Metadata<'_>) -> io::Result<Self> {
        if width == 0 || height == 0 || width > i32::MAX as u32 || height > i32::MAX as u32 {
            return Err(invalid("invalid PNG dimensions"));
        }
        if meta.stereo.is_some_and(|v| v > 1) || matches!(meta.density, Some((0, _) | (_, 0))) {
            return Err(invalid("invalid PNG metadata"));
        }
        let (bits, kind) = match format {
            Format::Direct { layout, deep } => (if deep { 16 } else { 8 }, layout.color_type()),
            Format::Indexed { bits, palette, transparent } => {
                if !matches!(bits, 1 | 2 | 4 | 8)
                    || palette.is_empty()
                    || palette.len() > 1usize << bits
                    || transparent.is_some_and(|index| usize::from(index) >= palette.len())
                {
                    return Err(invalid("invalid PNG palette or transparent index"));
                }
                (bits, 3)
            }
        };
        let mut header = [0; 13];
        header[..4].copy_from_slice(&width.to_be_bytes());
        header[4..8].copy_from_slice(&height.to_be_bytes());
        header[8] = bits;
        header[9] = kind;
        header[12] = u8::from(interlaced);
        out.write_all(SIGNATURE)?;
        chunk(&mut out, b"IHDR", &[&header])?;
        if let Some(icc) = meta.icc {
            let compressed = nodalia_zlib::compress(icc, 6);
            chunk(&mut out, b"iCCP", &[b"ICC Profile\0\0", &compressed])?;
        }
        if let Format::Indexed { palette, transparent, .. } = format {
            chunk(&mut out, b"PLTE", &[palette.as_flattened()])?;
            if let Some(index) = transparent {
                let mut alpha = [255; 256];
                alpha[usize::from(index)] = 0;
                chunk(&mut out, b"tRNS", &[&alpha[..=usize::from(index)]])?;
            }
        }
        if let Some((x, y)) = meta.density {
            out.write_all(&density_chunk(x, y))?;
        }
        if let Some(exif) = meta.exif {
            chunk(&mut out, b"eXIf", &[exif])?;
        }
        if let Some(mode) = meta.stereo {
            chunk(&mut out, b"sTER", &[&[mode]])?;
        }
        Ok(Self { out, started: false, failed: false })
    }

    fn emit(&mut self, kind: &[u8; 4], parts: &[&[u8]]) -> io::Result<()> {
        if self.failed {
            return Err(io::Error::other("previous PNG write failed"));
        }
        self.failed = true;
        chunk(&mut self.out, kind, parts)?;
        self.failed = false;
        Ok(())
    }

    /// Write uncompressed text before IDAT. Non-Latin-1 values use iTXt.
    /// Set international for fields that must be UTF-8 even when ASCII, such as XMP.
    pub fn text(&mut self, keyword: &str, value: &str, international: bool) -> io::Result<()> {
        if self.started {
            return Err(invalid("PNG text must precede image data"));
        }
        let mut key = [0; 79];
        let mut len = 0;
        for c in keyword.chars() {
            if len == key.len() || !matches!(c,' '..='~'|'\u{a1}'..='\u{ff}') {
                return Err(invalid("invalid PNG keyword"));
            }
            key[len] = c as u8;
            len += 1;
        }
        if len == 0 {
            return Err(invalid("empty PNG keyword"));
        }
        let key = &key[..len];
        if international || value.chars().any(|c| u32::from(c) > 255) {
            return self.emit(b"iTXt", &[key, &[0; 5], value.as_bytes()]);
        }
        if value.is_ascii() {
            return self.emit(b"tEXt", &[key, &[0], value.as_bytes()]);
        }
        let mut latin = Vec::new();
        latin.try_reserve_exact(value.chars().count()).map_err(|_| io::ErrorKind::OutOfMemory)?;
        latin.extend(value.chars().map(|c| c as u8));
        self.emit(b"tEXt", &[key, &[0], &latin])
    }

    /// Append to the same compressed record, splitting on the caller's
    /// chunk limit and the PNG length limit. An empty slice is a no-op.
    pub fn image_data(&mut self, compressed: &[u8], max: usize) -> io::Result<()> {
        for piece in compressed.chunks(max.clamp(1, i32::MAX as usize)) {
            self.emit(b"IDAT", &[piece])?;
            self.started = true;
        }
        Ok(())
    }

    /// Require image data, write IEND exactly once and propagate flush errors.
    pub fn finish(mut self) -> io::Result<()> {
        if !self.started {
            return Err(invalid("missing PNG image data"));
        }
        self.emit(b"IEND", &[])?;
        self.out.flush()
    }
}
