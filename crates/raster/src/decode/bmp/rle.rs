//! Bottom-up RLE4 and RLE8. Walk the commands before allocation, then
//! expand directly into the destination without a separate index plane.
use super::{Bitmap, Error, Invalid, Limit};

pub(super) struct Stream<'a> {
    bytes: &'a [u8],
    table: &'a [[u8; 4]],
    width: u32,
    height: u32,
    packed: bool,
}

impl<'a> Bitmap<'a> {
    pub(super) fn rle(&self, width: u32, height: u32, size: usize) -> Result<Stream<'a>, Error> {
        let data = self.bytes.get(self.offset..).ok_or(Invalid)?;
        // Some writers leave biSizeImage at zero. Never read beyond a supplied size.
        let bytes = if size == 0 { data } else { data.get(..size).ok_or(Invalid)? };
        Ok(Stream { bytes, table: self.table.as_chunks::<4>().0, width, height, packed: self.bits == 4 })
    }
}

enum Run<'a> {
    Repeat(u8),
    Literal(&'a [u8]),
}

// Some RLE8 writers encode the scanline's DWORD padding as zero indices.
// Only consume enough zeroes to reach that boundary, immediately before
// an explicit EOL. A 255-byte run may end in the middle of the padding.
fn finish_padding(mut data: &[u8], mut x: u32, width: u32) -> Result<&[u8], Error> {
    let aligned = width.next_multiple_of(4);
    while x < aligned {
        let Some((&[n @ 1..=255, 0], rest)) = data.split_first_chunk() else { return Err(Invalid) };
        x += u32::from(n);
        data = rest;
    }
    if x == aligned && data.starts_with(&[0, 0]) { Ok(data) } else { Err(Invalid) }
}

impl Stream<'_> {
    pub(super) fn check(&self) -> Result<(), Error> {
        self.walk(|_, _, _, _| Ok(()))
    }

    fn walk(&self, mut emit: impl FnMut(u32, u32, u8, Run<'_>) -> Result<(), Error>) -> Result<(), Error> {
        let mut data = self.bytes;
        let (mut x, mut y) = (0u32, 0u32);
        loop {
            let (&[count, value], rest) = data.split_first_chunk().ok_or(Invalid)?;
            data = rest;
            // Accept the final EOL alone as well as EOL followed by EOB.
            if count == 0 && value == 1 {
                break;
            }
            if y >= self.height {
                return Err(Invalid);
            }
            let (mut n, run) = match (count, value) {
                (0, 0) => {
                    x = 0;
                    y += 1;
                    if y == self.height && data.is_empty() {
                        break;
                    }
                    continue;
                }
                (0, 2) => {
                    let (&[dx, dy], rest) = data.split_first_chunk().ok_or(Invalid)?;
                    data = rest;
                    // Coordinates are at most i32::MAX before an 8-bit delta.
                    x += u32::from(dx);
                    y += u32::from(dy);
                    if x > self.width || y >= self.height {
                        return Err(Invalid);
                    }
                    continue;
                }
                (0, n) => {
                    let len = if self.packed { usize::from(n).div_ceil(2) } else { usize::from(n) };
                    let (padded, rest) = data.split_at_checked(len.next_multiple_of(2)).ok_or(Invalid)?;
                    data = rest;
                    (n, Run::Literal(&padded[..len]))
                }
                (n, v) => (n, Run::Repeat(v)),
            };
            if x + u32::from(n) > self.width {
                if self.packed || !matches!(run, Run::Repeat(0)) {
                    return Err(Invalid);
                }
                data = finish_padding(data, x + u32::from(n), self.width)?;
                if x == self.width {
                    continue;
                }
                n = (self.width - x) as u8;
            }
            emit(self.height - 1 - y, x, n, run)?;
            x += u32::from(n);
        }
        // A two-byte EOB alone can specify any canvas. Keep Lienzo's 256 MiB
        // sparse allowance and charge only actual command bytes beyond it.
        let used = (self.bytes.len() - data.len()) as u64;
        if u64::from(self.width) * u64::from(self.height) * 3 > used.saturating_mul(1 << 14).saturating_add(1 << 28) {
            return Err(Limit);
        }
        Ok(())
    }

    pub(super) fn read(&self, channels: usize, out: &mut [u8]) -> Result<(), Error> {
        // The compatibility reader leaves holes black, even if palette[0]
        // has another colour. RGB comes zeroed from Decoder::collect.
        // Only RGBA can be a reused surface, and holes must be opaque.
        if channels == 4 {
            out.as_chunks_mut::<4>().0.fill([0, 0, 0, 255]);
        }
        self.walk(|row, x, n, run| {
            // The caller checked the complete output length and walk bounds each run.
            let start = (row as usize * self.width as usize + x as usize) * channels;
            let dst = out.get_mut(start..start + usize::from(n) * channels).ok_or(Invalid)?;
            let color = |idx: u8| {
                let &[b, g, r, _] = self.table.get(usize::from(idx)).ok_or(Invalid)?;
                Ok([r, g, b, 255])
            };
            match run {
                Run::Repeat(v) => {
                    let first = color(if self.packed { v >> 4 } else { v })?;
                    let second = if self.packed && n > 1 { color(v & 15)? } else { first };
                    if first == second {
                        if channels == 4 {
                            dst.as_chunks_mut::<4>().0.fill(first);
                        } else {
                            let [r, g, b, _] = first;
                            dst.as_chunks_mut::<3>().0.fill([r, g, b]);
                        }
                        return Ok(());
                    }
                    for (i, p) in dst.chunks_exact_mut(channels).enumerate() {
                        let c = if i % 2 == 0 { &first } else { &second };
                        p.copy_from_slice(&c[..channels]);
                    }
                }
                Run::Literal(bytes) => {
                    for (i, p) in dst.chunks_exact_mut(channels).enumerate() {
                        let idx = if self.packed {
                            let pair = bytes[i / 2];
                            if i % 2 == 0 { pair >> 4 } else { pair & 15 }
                        } else {
                            bytes[i]
                        };
                        p.copy_from_slice(&color(idx)?[..channels]);
                    }
                }
            }
            Ok(())
        })
    }
}
