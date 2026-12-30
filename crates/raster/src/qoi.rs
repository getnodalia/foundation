//! Lossless QOI. Each operation changes a single current pixel or repeats
//! it up to 62 times. The 64 remembered colours live on the stack.
//! Use [`crate::decode::Decoder::qoi`] for input.
use crate::{decode::Error, encode::Layout};
use Error::{Invalid, Limit};

const END: &[u8] = &[0, 0, 0, 0, 0, 0, 0, 1];
const FIRST: [u8; 4] = [0, 0, 0, 255];

fn slot([r, g, b, a]: [u8; 4]) -> usize {
    (usize::from(r) * 3 + usize::from(g) * 5 + usize::from(b) * 7 + usize::from(a) * 11) & 63
}

pub(crate) fn payload(data: &[u8], pixels: u64) -> Result<&[u8], Error> {
    let codes = data.strip_suffix(END).ok_or(Invalid)?;
    if (codes.len() as u64) < pixels.div_ceil(62) {
        return Err(Invalid);
    }
    Ok(codes)
}

pub(crate) fn read(data: &[u8], layout: Layout, channels: usize, out: &mut [u8]) -> Result<(), Error> {
    let mut codes = payload(data, (out.len() / channels) as u64)?.iter().copied();
    let mut table = [[0; 4]; 64];
    let mut color = FIRST;
    let mut dest = out.chunks_exact_mut(channels);
    while dest.len() != 0 {
        let op = codes.next().ok_or(Invalid)?;
        let mut count = 1;
        match op {
            0xfe | 0xff => {
                for c in color.iter_mut().take(if op == 0xfe { 3 } else { 4 }) {
                    *c = codes.next().ok_or(Invalid)?;
                }
            }
            0..=63 => color = table[usize::from(op)],
            64..=127 => {
                for (c, shift) in color.iter_mut().zip([4, 2, 0]) {
                    *c = c.wrapping_add((op >> shift) & 3).wrapping_sub(2);
                }
            }
            128..=191 => {
                let more = codes.next().ok_or(Invalid)?;
                let dg = (op & 63).wrapping_sub(32);
                for (c, offset) in color.iter_mut().zip([more >> 4, 8, more & 15]) {
                    *c = c.wrapping_add(dg).wrapping_add(offset).wrapping_sub(8);
                }
            }
            _ => count = usize::from(op & 63) + 1,
        }
        if count > dest.len() {
            return Err(Invalid);
        }
        table[slot(color)] = color;
        for p in dest.by_ref().take(count) {
            p.copy_from_slice(&color[..channels]);
            if channels == 4 && layout == Layout::Rgb {
                p[3] = 255;
            }
        }
    }
    if codes.next().is_some() {
        return Err(Invalid);
    }
    Ok(())
}

/// Encode tightly packed RGB or straight RGBA with the default sRGB flag.
/// The writer borrows the source and grows the result with actual usage.
pub fn samples8(width: u32, height: u32, layout: Layout, data: &[u8]) -> Result<Vec<u8>, Error> {
    if !matches!(layout, Layout::Rgb | Layout::Rgba) || width == 0 || height == 0 {
        return Err(Invalid);
    }
    let channels = layout.channels();
    if (u64::from(width) * u64::from(height)).checked_mul(channels as u64) != Some(data.len() as u64) {
        return Err(Invalid);
    }
    let mut out = Vec::new();
    out.try_reserve(22 + data.len().min(64 * 1024)).map_err(|_| Limit)?;
    out.extend_from_slice(b"qoif");
    out.extend_from_slice(&width.to_be_bytes());
    out.extend_from_slice(&height.to_be_bytes());
    out.extend_from_slice(&[channels as u8, 0]);
    let mut table = [[0; 4]; 64];
    let mut prev = FIRST;
    let mut repeats = 0;
    for p in data.chunks_exact(channels) {
        // A pending run, the largest literal and the end marker must fit.
        out.try_reserve(14).map_err(|_| Limit)?;
        let current = [p[0], p[1], p[2], p.get(3).copied().unwrap_or(255)];
        if current == prev {
            repeats += 1;
            if repeats == 62 {
                out.push(0xfd);
                repeats = 0;
            }
            continue;
        }
        if repeats != 0 {
            out.push(0xc0 | (repeats - 1));
            repeats = 0;
        }
        let index = slot(current);
        if table[index] == current {
            out.push(index as u8);
        } else {
            table[index] = current;
            if current[3] != prev[3] {
                out.push(0xff);
                out.extend_from_slice(&current);
            } else {
                let dr = current[0].wrapping_sub(prev[0]);
                let dg = current[1].wrapping_sub(prev[1]);
                let db = current[2].wrapping_sub(prev[2]);
                let rd = dr.wrapping_sub(dg).wrapping_add(8);
                let bd = db.wrapping_sub(dg).wrapping_add(8);
                if [dr, dg, db].iter().all(|d| d.wrapping_add(2) < 4) {
                    out.push(0x40 | (dr.wrapping_add(2) << 4) | (dg.wrapping_add(2) << 2) | db.wrapping_add(2));
                } else if dg.wrapping_add(32) < 64 && rd < 16 && bd < 16 {
                    out.extend_from_slice(&[0x80 | dg.wrapping_add(32), (rd << 4) | bd]);
                } else {
                    out.push(0xfe);
                    out.extend_from_slice(&current[..3]);
                }
            }
        }
        prev = current;
    }
    if repeats != 0 {
        out.push(0xc0 | (repeats - 1));
    }
    out.extend_from_slice(END);
    Ok(out)
}
