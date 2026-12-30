//! Non-interlaced PNG export. Borrow straight samples directly or convert
//! a rendered surface into the scanline workspace without cloning it.

use crate::filters::{FilterError, filter_generated_rows, filter_rows};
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

/// Channel order for tightly packed, straight (unassociated) PNG samples.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Layout {
    /// One intensity sample per pixel.
    Gray,
    /// Intensity followed by opacity.
    GrayAlpha,
    /// Red, green, blue.
    Rgb,
    /// Red, green, blue, opacity.
    Rgba,
}

impl Layout {
    pub(crate) fn channels(self) -> usize {
        match self {
            Self::Gray => 1,
            Self::GrayAlpha => 2,
            Self::Rgb => 3,
            Self::Rgba => 4,
        }
    }

    pub(crate) fn color_type(self) -> u8 {
        match self {
            Self::Gray => 0,
            Self::GrayAlpha => 4,
            Self::Rgb => 2,
            Self::Rgba => 6,
        }
    }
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

fn straighten(&[r, g, b, a]: &[u8; 4]) -> [u8; 4] {
    match a {
        0 => [0; 4],
        255 => [r, g, b, a],
        _ => {
            let alpha = u32::from(a);
            let un = |v| ((u32::from(v) * 255 + alpha / 2) / alpha).min(255) as u8;
            [un(r), un(g), un(b), a]
        }
    }
}

/// Encode a premultiplied RGBA surface in row order. Fully transparent
/// pixels become transparent black. For straight samples use [`rgba8`].
pub fn premultiplied_rgba8(width: u32, height: u32, pixels: &[u8], color: Color<'_>) -> Result<Vec<u8>, FilterError> {
    let (pixels, tail) = pixels.as_chunks::<4>();
    if !tail.is_empty() {
        return Err(FilterError::Geometry);
    }
    mapped_rgba8(width, height, pixels, color, straighten)
}

/// Encode packed, straight RGBA8 bytes. The exact length must match the
/// dimensions. Even RGB beneath zero alpha survives a round trip.
pub fn rgba8(width: u32, height: u32, pixels: &[u8], color: Color<'_>) -> Result<Vec<u8>, FilterError> {
    samples8(width, height, Layout::Rgba, pixels, color)
}

/// Encode packed 8-bit samples without converting to RGBA. The number of
/// samples must be exactly width × height × channels, with no row padding.
pub fn samples8(width: u32, height: u32, layout: Layout, samples: &[u8], color: Color<'_>) -> Result<Vec<u8>, FilterError> {
    let distance = layout.channels();
    let stride = checked_stride(width, height, distance, samples.len())?;
    write(width, height, layout, 8, color, |emit| filter_rows(samples, stride, distance, emit))
}

/// Encode native 16-bit samples at full precision. Only the current row is
/// converted to PNG byte order. The input is never swapped in place.
pub fn samples16(width: u32, height: u32, layout: Layout, samples: &[u16], color: Color<'_>) -> Result<Vec<u8>, FilterError> {
    let distance = layout.channels() * 2;
    let len = samples.len().checked_mul(2).ok_or(FilterError::Geometry)?;
    let stride = checked_stride(width, height, distance, len)?;
    let count = stride / 2;
    write(width, height, layout, 16, color, |emit| {
        filter_generated_rows(
            height as usize,
            stride,
            distance,
            |y, row| {
                let source = &samples[y * count..(y + 1) * count];
                for (dst, sample) in row.as_chunks_mut::<2>().0.iter_mut().zip(source) {
                    *dst = sample.to_be_bytes();
                }
            },
            emit,
        )
    })
}

/// Convert one source element per pixel to straight RGBA8 in row order.
/// Dimensions and length are checked before the first call to `convert`.
/// Four temporary rows suffice regardless of the image height.
pub fn mapped_rgba8<T>(
    width: u32,
    height: u32,
    pixels: &[T],
    color: Color<'_>,
    mut convert: impl FnMut(&T) -> [u8; 4],
) -> Result<Vec<u8>, FilterError> {
    let len = pixels.len().checked_mul(4).ok_or(FilterError::Geometry)?;
    let stride = checked_stride(width, height, 4, len)?;
    let w = width as usize;
    write(width, height, Layout::Rgba, 8, color, |emit| {
        filter_generated_rows(
            height as usize,
            stride,
            4,
            |y, row| {
                for (dst, src) in row.as_chunks_mut::<4>().0.iter_mut().zip(&pixels[y * w..(y + 1) * w]) {
                    *dst = convert(src);
                }
            },
            emit,
        )
    })
}

fn checked_stride(width: u32, height: u32, distance: usize, len: usize) -> Result<usize, FilterError> {
    let stride = (width as usize).checked_mul(distance).ok_or(FilterError::Geometry)?;
    if width == 0 || height == 0 || width > i32::MAX as u32 || height > i32::MAX as u32 || stride.checked_mul(height as usize) != Some(len) {
        return Err(FilterError::Geometry);
    }
    Ok(stride)
}

fn write(
    width: u32,
    height: u32,
    layout: Layout,
    depth: u8,
    color: Color<'_>,
    filter: impl FnOnce(&mut dyn FnMut(u8, &[u8])) -> Result<(), FilterError>,
) -> Result<Vec<u8>, FilterError> {
    let mut out = b"\x89PNG\r\n\x1a\n".to_vec();
    let mut header = [0; 13];
    header[..4].copy_from_slice(&width.to_be_bytes());
    header[4..8].copy_from_slice(&height.to_be_bytes());
    header[8..10].copy_from_slice(&[depth, layout.color_type()]);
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
    filter(&mut |tag, row| {
        encoder.push(&mut pending, &[tag]);
        encoder.push(&mut pending, row);
        if pending.len() >= LIMIT {
            flush(&mut pending);
        }
    })?;
    encoder.finish(&mut pending);
    flush(&mut pending);
    chunk(&mut out, b"IEND", &[]);
    Ok(out)
}
