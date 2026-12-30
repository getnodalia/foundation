//! Uncompressed, bottom-up BMP output for packed 8-bit channels.
//! RGB and indexed files use BITMAPINFOHEADER. An explicit alpha mask
//! in BITMAPV4HEADER distinguishes straight BGRA from opaque BGRX.
use crate::encode::Layout;

/// Encoding failures before the first byte is written.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Error {
    /// Invalid dimensions or input length.
    Geometry,
    /// The table is empty, too long or missing an index.
    Palette,
    /// The BMP length is unrepresentable or allocation failed.
    Limit,
}

/// Encode a tightly packed top-down index plane with its complete RGB table.
pub fn indexed(width: u32, height: u32, indices: &[u8], palette: &[[u8; 3]]) -> Result<Vec<u8>, Error> {
    if !(1..=256).contains(&palette.len()) || (palette.len() < 256 && indices.iter().any(|&i| usize::from(i) >= palette.len())) {
        return Err(Error::Palette);
    }
    write(width, height, Layout::Gray, indices, palette)
}

/// Encode straight samples. Grayscale uses a 256-entry ramp. Gray with
/// alpha expands to BGRA so transparent values survive a round trip.
pub fn samples8(width: u32, height: u32, layout: Layout, data: &[u8]) -> Result<Vec<u8>, Error> {
    write(width, height, layout, data, &[])
}

fn write(width: u32, height: u32, layout: Layout, data: &[u8], palette: &[[u8; 3]]) -> Result<Vec<u8>, Error> {
    if width == 0 || height == 0 || width > i32::MAX as u32 || height > i32::MAX as u32 {
        return Err(Error::Geometry);
    }
    let row = (width as usize).checked_mul(layout.channels()).ok_or(Error::Geometry)?;
    if row.checked_mul(height as usize) != Some(data.len()) {
        return Err(Error::Geometry);
    }
    let (bpp, colors) = match layout {
        Layout::Gray => (1u32, if palette.is_empty() { 256 } else { palette.len() as u32 }),
        Layout::Rgb => (3, 0),
        Layout::GrayAlpha | Layout::Rgba => (4, 0),
    };
    let alpha = bpp == 4;
    let dib = if alpha { 108u32 } else { 40 };
    let offset = 14 + dib + colors * 4;
    let packed = width.checked_mul(bpp).ok_or(Error::Limit)?;
    let stride = packed.checked_add(3).ok_or(Error::Limit)? & !3;
    let pixels = height.checked_mul(stride).ok_or(Error::Limit)?;
    let total = offset.checked_add(pixels).ok_or(Error::Limit)?;
    let mut out = Vec::new();
    out.try_reserve_exact(total as usize).map_err(|_| Error::Limit)?;
    out.extend_from_slice(b"BM");
    for word in [total, 0, offset, dib, width, height] {
        out.extend_from_slice(&word.to_le_bytes());
    }
    out.extend_from_slice(&1u16.to_le_bytes());
    out.extend_from_slice(&((bpp * 8) as u16).to_le_bytes());
    for word in [if alpha { 3 } else { 0 }, pixels, 0, 0, colors, 0] {
        out.extend_from_slice(&word.to_le_bytes());
    }
    if alpha {
        for mask in [0x00ff0000u32, 0x0000ff00, 0x000000ff, 0xff000000, 0x73524742] {
            out.extend_from_slice(&mask.to_le_bytes());
        }
        out.resize(offset as usize, 0);
    }
    for i in 0..colors {
        let [r, g, b] = palette.get(i as usize).copied().unwrap_or([i as u8; 3]);
        out.extend_from_slice(&[b, g, r, 0]);
    }
    for line in data.rchunks_exact(row) {
        match layout {
            Layout::Gray => out.extend_from_slice(line),
            Layout::GrayAlpha => {
                for &[g, a] in line.as_chunks::<2>().0 {
                    out.extend_from_slice(&[g, g, g, a]);
                }
            }
            Layout::Rgb => {
                for &[r, g, b] in line.as_chunks::<3>().0 {
                    out.extend_from_slice(&[b, g, r]);
                }
            }
            Layout::Rgba => {
                for &[r, g, b, a] in line.as_chunks::<4>().0 {
                    out.extend_from_slice(&[b, g, r, a]);
                }
            }
        }
        out.resize(out.len() + (stride - packed) as usize, 0);
    }
    Ok(out)
}
