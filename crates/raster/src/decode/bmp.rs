//! Windows scanlines and indexed runs. Never infer opacity from the high
//! byte of BI_RGB. Profiles and unusual masks stay with the host reader.
use super::{Decoder, Error, Layout, Source};
use Error::{Invalid, Limit, Unsupported};

mod rle;

#[derive(Clone, Copy, PartialEq, Eq)]
enum Encoding {
    Plain,
    Rgba,
    Rgb555,
    Rgb565,
    Rle(usize),
}

pub(super) struct Bitmap<'a> {
    bytes: &'a [u8],
    offset: usize,
    stride: usize,
    top_down: bool,
    bits: u16,
    encoding: Encoding,
    table: &'a [u8],
}

pub(super) fn parse(b: &[u8]) -> Result<Decoder<'_>, Error> {
    let short = |i| Ok(u16::from_le_bytes(b.get(i..i + 2).ok_or(Invalid)?.try_into().map_err(|_| Invalid)?));
    let word = |i| Ok(u32::from_le_bytes(b.get(i..i + 4).ok_or(Invalid)?.try_into().map_err(|_| Invalid)?));
    if !b.starts_with(b"BM") {
        return Err(Invalid);
    }
    let dib = word(14)? as usize;
    if !matches!(dib, 40 | 52 | 56 | 108 | 124) {
        return Err(Unsupported);
    }
    let mut end = 14 + dib;
    if b.len() < end || short(26)? != 1 {
        return Err(Invalid);
    }
    if dib == 124 && (word(126)? != 0 || word(130)? != 0) {
        return Err(Unsupported);
    }
    let width = word(18)?;
    let signed = word(22)? as i32;
    if !(1..=i32::MAX as u32).contains(&width) || matches!(signed, 0 | i32::MIN) {
        return Err(Invalid);
    }
    let height = signed.unsigned_abs();
    let bits = short(28)?;
    let encoding = match (bits, word(30)?) {
        (1 | 4 | 8 | 24 | 32, 0) => Encoding::Plain,
        (16, 0) => Encoding::Rgb555,
        (8, 1) | (4, 2) => {
            if signed < 0 {
                return Err(Invalid);
            }
            Encoding::Rle(word(34)? as usize)
        }
        (16 | 32, 3) => {
            if dib == 40 {
                end += 12;
            }
            let alpha = if dib >= 56 { word(66)? } else { 0 };
            match (bits, word(54)?, word(58)?, word(62)?, alpha) {
                (16, 0x7c00, 0x03e0, 0x001f, 0) => Encoding::Rgb555,
                (16, 0xf800, 0x07e0, 0x001f, 0) => Encoding::Rgb565,
                (32, 0xff0000, 0xff00, 0xff, 0) => Encoding::Plain,
                (32, 0xff0000, 0xff00, 0xff, 0xff000000) => Encoding::Rgba,
                _ => return Err(Unsupported),
            }
        }
        _ => return Err(Unsupported),
    };
    let offset = word(10)? as usize;
    let table = if bits <= 8 {
        let entries = 1usize << bits;
        let used = word(46)? as usize;
        if used > entries {
            return Err(Invalid);
        }
        let start = end;
        end += 4 * if used == 0 { entries } else { used };
        b.get(start..end).ok_or(Invalid)?
    } else {
        &[][..]
    };
    if offset < end {
        return Err(Invalid);
    }
    let stride = usize::try_from((u64::from(width) * u64::from(bits)).div_ceil(32) * 4).map_err(|_| Limit)?;
    let source = Source::Bmp(Bitmap { bytes: b, offset, stride, top_down: signed < 0, bits, encoding, table });
    Ok(Decoder { width, height, layout: if encoding == Encoding::Rgba { Layout::Rgba } else { Layout::Rgb }, source })
}

impl<'a> Bitmap<'a> {
    pub(super) fn palette(&self) -> Option<Vec<[u8; 3]>> {
        (!self.table.is_empty()).then(|| self.table.as_chunks::<4>().0.iter().map(|&[b, g, r, _]| [r, g, b]).collect())
    }

    pub(super) fn check_payload(&self, width: u32, height: u32) -> Result<(), Error> {
        if let Encoding::Rle(size) = self.encoding {
            return self.rle(width, height, size)?.check();
        }
        self.extent(height).map(|_| ())
    }

    fn extent(&self, height: u32) -> Result<&'a [u8], Error> {
        let length = self.stride.checked_mul(height as usize).ok_or(Limit)?;
        self.bytes.get(self.offset..).and_then(|b| b.get(..length)).ok_or(Invalid)
    }

    pub(super) fn read(&self, width: u32, height: u32, channels: usize, out: &mut [u8]) -> Result<(), Error> {
        if let Encoding::Rle(size) = self.encoding {
            return self.rle(width, height, size)?.read(channels, out);
        }
        let bytes = self.extent(height)?;
        if self.bits <= 8 {
            return if channels == 4 { self.indexed::<4>(width, bytes, out) } else { self.indexed::<3>(width, bytes, out) };
        }
        let mut lines = bytes.chunks_exact(self.stride);
        for row in out.chunks_exact_mut(width as usize * channels) {
            let line = if self.top_down { lines.next() } else { lines.next_back() }.ok_or(Invalid)?;
            if self.bits == 24 && channels == 3 {
                for (p, &[b, g, r]) in row.as_chunks_mut::<3>().0.iter_mut().zip(line.as_chunks::<3>().0) {
                    *p = [r, g, b];
                }
            } else if self.bits == 32 && channels == 4 {
                // Read BGRA as a big-endian word. Rotating to ABGR gives RGBA
                // in little-endian order, independent of the host byte order.
                // BGRX has a reserved byte instead of alpha, so force opacity.
                let alpha = if self.encoding == Encoding::Rgba { 0 } else { 0xff00_0000 };
                for (p, &pixel) in row.as_chunks_mut::<4>().0.iter_mut().zip(line.as_chunks::<4>().0) {
                    *p = (u32::from_be_bytes(pixel).rotate_right(8) | alpha).to_le_bytes();
                }
            } else if self.bits == 24 {
                for (p, &[b, g, r]) in row.as_chunks_mut::<4>().0.iter_mut().zip(line.as_chunks::<3>().0) {
                    *p = [r, g, b, 255];
                }
            } else if self.bits == 16 {
                let six = self.encoding == Encoding::Rgb565;
                for (p, &pair) in row.chunks_exact_mut(channels).zip(line.as_chunks::<2>().0) {
                    let value = u16::from_le_bytes(pair);
                    let five = |v: u16| (((v & 31) * 255 + 15) / 31) as u8;
                    let r = five(value >> if six { 11 } else { 10 });
                    let g = if six { ((((value >> 5) & 63) * 255 + 31) / 63) as u8 } else { five(value >> 5) };
                    p[..3].copy_from_slice(&[r, g, five(value)]);
                    if channels == 4 {
                        p[3] = 255;
                    }
                }
            } else {
                for (p, &[b, g, r, _]) in row.as_chunks_mut::<3>().0.iter_mut().zip(line.as_chunks::<4>().0) {
                    *p = [r, g, b];
                }
            }
        }
        Ok(())
    }

    // Decode the palette once into destination order. Narrow rows can end
    // mid-byte, and their unused bits and DWORD padding are not indices.
    fn indexed<const C: usize>(&self, width: u32, bytes: &[u8], out: &mut [u8]) -> Result<(), Error> {
        let entries = self.table.as_chunks::<4>().0;
        let mut palette = [[255; C]; 256];
        for (color, &[b, g, r, _]) in palette.iter_mut().zip(entries) {
            color[..3].copy_from_slice(&[r, g, b]);
        }
        let colors = &palette[..entries.len()];
        let mut lines = bytes.chunks_exact(self.stride);
        for dst in out.as_chunks_mut::<C>().0.chunks_exact_mut(width as usize) {
            let line = if self.top_down { lines.next() } else { lines.next_back() }.ok_or(Invalid)?;
            match self.bits {
                8 => expand::<1, C>(line, dst, colors)?,
                4 => expand::<2, C>(line, dst, colors)?,
                _ => expand::<8, C>(line, dst, colors)?,
            }
        }
        Ok(())
    }
}

// N is the number of pixels per source byte. A complete table covers
// every masked value. A short table must reject missing colours even
// in the last partial group of the scanline.
fn expand<const N: usize, const C: usize>(line: &[u8], dst: &mut [[u8; C]], colors: &[[u8; C]]) -> Result<(), Error> {
    let bits = 8 / N;
    let mask = 255 >> (8 - bits);
    let index = |byte: u8, i: usize| usize::from((byte >> ((N - 1 - i) * bits)) & mask);
    let (whole, tail) = dst.as_chunks_mut::<N>();
    if colors.len() == 1 << bits {
        for (group, &byte) in whole.iter_mut().zip(line) {
            *group = std::array::from_fn(|i| colors[index(byte, i)]);
        }
    } else {
        for (group, &byte) in whole.iter_mut().zip(line) {
            for (i, pixel) in group.iter_mut().enumerate() {
                *pixel = *colors.get(index(byte, i)).ok_or(Invalid)?;
            }
        }
    }
    for (i, pixel) in tail.iter_mut().enumerate() {
        *pixel = *colors.get(index(line[whole.len()], i)).ok_or(Invalid)?;
    }
    Ok(())
}
