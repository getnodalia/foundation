//! Non-interlaced RGBA8 PNG export from a premultiplied rendering surface.
//! Unpremultiply into the scanline workspace instead of cloning the surface.

use crate::filters::{FilterError, filter_generated_rows};
use nodalia_inflate::{crc32, extend_crc32};

/// Colour tags for a rendered PNG, written before any image data.
#[derive(Clone, Copy, Default)]
pub enum Color<'a> {
    /// No colour declaration.
    #[default]
    Untagged,
    /// Standard RGB, perceptual rendering intent.
    Srgb,
    /// The caller's full ICC profile and matching four-byte coding description.
    Profile {
        /// Uncompressed profile bytes.
        icc: &'a [u8],
        /// Primaries, transfer, matrix and range.
        cicp: [u8; 4],
    },
}

const LIMIT: usize = 1 << 20;

fn chunk(out: &mut Vec<u8>, kind: &[u8; 4], bytes: &[u8]) {
    out.extend_from_slice(&(bytes.len() as u32).to_be_bytes());
    out.extend_from_slice(kind);
    out.extend_from_slice(bytes);
    out.extend_from_slice(&extend_crc32(crc32(kind), bytes).to_be_bytes());
}

fn color_chunks(out: &mut Vec<u8>, color: Color<'_>) -> Result<(), FilterError> {
    match color {
        Color::Untagged => {}
        Color::Srgb => chunk(out, b"sRGB", &[0]),
        Color::Profile { icc, cicp } => {
            if icc.is_empty() || icc.len() > i32::MAX as usize {
                return Err(FilterError::Geometry);
            }
            chunk(out, b"cICP", &cicp);
            let mut profile = b"ICC Profile\0\0".to_vec();
            nodalia_zlib::Encoder::new(6).finish_with(&mut profile, icc);
            if profile.len() > i32::MAX as usize {
                return Err(FilterError::Geometry);
            }
            chunk(out, b"iCCP", &profile);
        }
    }
    Ok(())
}

fn straighten(src: &[u8], dst: &mut [u8]) {
    for (&[r, g, b, a], pixel) in src.as_chunks::<4>().0.iter().zip(dst.as_chunks_mut::<4>().0) {
        *pixel = match a {
            0 => [0; 4],
            255 => [r, g, b, a],
            _ => {
                let alpha = u32::from(a);
                let un = |v| ((u32::from(v) * 255 + alpha / 2) / alpha).min(255) as u8;
                [un(r), un(g), un(b), a]
            }
        };
    }
}

/// Encode exactly width × height premultiplied RGBA pixels in row order.
/// Reject invalid dimensions or length before allocating any row buffers.
/// Fully transparent pixels become transparent black. The compressor spans
/// all rows and IDAT chunks, retaining no second full pixel surface.
pub fn premultiplied_rgba8(width: u32, height: u32, pixels: &[u8], color: Color<'_>) -> Result<Vec<u8>, FilterError> {
    let stride = (width as usize).checked_mul(4).ok_or(FilterError::Geometry)?;
    if width == 0 || height == 0 || width > i32::MAX as u32 || height > i32::MAX as u32 || stride.checked_mul(height as usize) != Some(pixels.len()) {
        return Err(FilterError::Geometry);
    }
    let mut out = b"\x89PNG\r\n\x1a\n".to_vec();
    let mut header = [0; 13];
    header[..4].copy_from_slice(&width.to_be_bytes());
    header[4..8].copy_from_slice(&height.to_be_bytes());
    header[8..10].copy_from_slice(&[8, 6]);
    chunk(&mut out, b"IHDR", &header);
    color_chunks(&mut out, color)?;

    let mut encoder = nodalia_zlib::Encoder::new(6);
    let mut pending = Vec::new();
    let mut flush = |pending: &mut Vec<u8>| {
        for bytes in pending.chunks(LIMIT) {
            chunk(&mut out, b"IDAT", bytes);
        }
        pending.clear();
    };
    filter_generated_rows(
        height as usize,
        stride,
        4,
        |y, row| straighten(&pixels[y * stride..(y + 1) * stride], row),
        |tag, row| {
            encoder.push(&mut pending, &[tag]);
            encoder.push(&mut pending, row);
            if pending.len() >= LIMIT {
                flush(&mut pending);
            }
        },
    )?;
    encoder.finish(&mut pending);
    flush(&mut pending);
    chunk(&mut out, b"IEND", &[]);
    Ok(out)
}
