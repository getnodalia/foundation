//! Downsampling packed images. The caller chooses the alpha convention.
//! Premultiply straight colours before filtering to suppress colour bleed,
//! or leave channels independent when hidden colour is needed for editing.

/// Geometry and allocation errors during reduction.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    /// The buffer and dimensions disagree, or a side is empty or enlarged.
    Geometry,
    /// Scratch or output cannot be allocated, or a side exceeds filter precision.
    Limit,
}

fn reserved<T>(count: usize) -> Result<Vec<T>, Error> {
    let mut buf = Vec::new();
    buf.try_reserve_exact(count).map_err(|_| Error::Limit)?;
    Ok(buf)
}

fn check((w, h): (u32, u32), (nw, nh): (u32, u32)) -> Result<(), Error> {
    if nw == 0 || nh == 0 || nw > w || nh > h {
        return Err(Error::Geometry);
    }
    // Pixel centres and adjacent output steps must remain distinct in f32.
    if w.max(h) > 1 << 22 {
        return Err(Error::Limit);
    }
    Ok(())
}

// The footprint spans one scaled pixel on either side of the centre.
// Truncate to the image and normalize the surviving weights at each edge.
fn taps(index: u32, input: u32, output: u32) -> impl Iterator<Item = (usize, f32)> {
    let step = input as f32 / output as f32;
    let centre = (index as f32 + 0.5) * step - 0.5;
    let start = (centre - step).floor() as u32;
    let end = ((centre + step).ceil() as u32 + 1).min(input);
    let weight = move |i: u32| (1.0 - ((i as f32 - centre) / step).abs()).max(0.0);
    let sum: f32 = (start..end).map(weight).sum();
    (start..end).filter_map(move |i| {
        let w = weight(i);
        (w > 0.0).then_some((i as usize, w / sum))
    })
}

/// Reduce tightly packed RGBA8 to the requested dimensions, using a
/// separable triangle filter and rounding only after both passes. The
/// intermediate float buffer is one input row regardless of height.
pub fn triangle_rgba8(data: &[u8], from: (u32, u32), to: (u32, u32)) -> Result<Vec<u8>, Error> {
    check(from, to)?;
    let (w, h) = from;
    let (nw, nh) = to;
    let stride = w as usize * 4;
    if stride.checked_mul(h as usize) != Some(data.len()) {
        return Err(Error::Geometry);
    }
    let mut out = reserved(nw as usize * 4 * nh as usize)?;
    if from == to {
        out.extend_from_slice(data);
        return Ok(out);
    }
    let mut row = reserved(stride)?;
    row.resize(stride, 0.0f32);
    let write = columns(w, nw)?;
    for y in 0..nh {
        row.fill(0.0);
        for (src, weight) in taps(y, h, nh) {
            let start = src * stride;
            for (dst, &sample) in row.iter_mut().zip(&data[start..start + stride]) {
                *dst += f32::from(sample) * weight;
            }
        }
        write(&row, &mut out);
    }
    Ok(out)
}

// Compute the horizontal weights once. Keep exactly the same order of
// accumulation and rounding for resident pixels and streamed PNG rows.
fn columns(w: u32, nw: u32) -> Result<impl Fn(&[f32], &mut Vec<u8>), Error> {
    // Each input centre contributes to at most two neighbouring columns
    // (allow extra taps at rounded boundaries).
    let mut columns = reserved(nw as usize + 1)?;
    let mut weights = reserved(2 * w as usize)?;
    columns.push(0);
    for x in 0..nw {
        for tap in taps(x, w, nw) {
            weights.try_reserve(1).map_err(|_| Error::Limit)?;
            weights.push(tap);
        }
        columns.push(weights.len());
    }
    Ok(move |row: &[f32], out: &mut Vec<u8>| {
        let pixels = row.as_chunks::<4>().0;
        for pair in columns.windows(2) {
            let mut value = [0.0f32; 4];
            for &(i, weight) in &weights[pair[0]..pair[1]] {
                for (sum, p) in value.iter_mut().zip(pixels[i]) {
                    *sum += p * weight;
                }
            }
            out.extend_from_slice(&value.map(|v| v.round() as u8));
        }
    })
}

use crate::png::decode::{Error as DecodeError, Rows};

/// Apply [triangle_rgba8] while reading a fresh, non-interlaced PNG.
/// Keep straight RGBA channels and consume every row, including the final
/// stream check. Scratch space is proportional to the width, not the height.
pub fn triangle_png_rgba8<B: AsRef<[u8]>>(mut rows: Rows<B>, to: (u32, u32)) -> Result<Vec<u8>, DecodeError> {
    use DecodeError::{Invalid, Limit};
    use std::collections::VecDeque;

    let (w, h) = rows.dimensions();
    let (nw, nh) = to;
    check((w, h), to).map_err(|e| if e == Error::Geometry { Invalid } else { Limit })?;
    let len = (nw as usize * 4).checked_mul(nh as usize).ok_or(Limit)?;
    let mut out = reserved(len).map_err(|_| Limit)?;
    if (w, h) == to {
        out.resize(len, 0);
        for dst in out.chunks_exact_mut(w as usize * 4) {
            if !rows.read_rgba8(dst)? {
                return Err(Invalid);
            }
        }
        return Ok(out);
    }

    let stride = w as usize * 4;
    let mut src = reserved(stride).map_err(|_| Limit)?;
    src.resize(stride, 0);
    let write = columns(w, nw).map_err(|_| Limit)?;
    // A source row normally contributes to one or two output rows.
    // Follow the exact nonzero taps, including rounded edges at large sizes.
    let mut windows = (0..nh).map(|y| taps(y, h, nh).peekable()).peekable();
    let mut active = VecDeque::new();
    let mut pool = Vec::<Vec<f32>>::new();
    for y in 0..h as usize {
        if !rows.read_rgba8(&mut src)? {
            return Err(Invalid);
        }
        while windows.peek_mut().is_some_and(|t| t.peek().is_some_and(|&(j, _)| j == y)) {
            let mut row = match pool.pop() {
                Some(row) => row,
                None => reserved(stride).map_err(|_| Limit)?,
            };
            row.clear();
            row.resize(stride, 0.0);
            active.push_back((windows.next().ok_or(Invalid)?, row));
        }
        for (window, row) in &mut active {
            let (j, weight) = window.next().ok_or(Invalid)?;
            if j != y {
                return Err(Invalid);
            }
            for (dst, &sample) in row.iter_mut().zip(&src) {
                *dst += f32::from(sample) * weight;
            }
        }
        while active.front_mut().is_some_and(|(t, _)| t.peek().is_none()) {
            let (_, row) = active.pop_front().ok_or(Invalid)?;
            write(&row, &mut out);
            pool.push(row);
        }
    }
    if out.len() != len {
        return Err(Invalid);
    }
    Ok(out)
}

// Assign each source pixel to the output cell containing its top-left
// corner. Round each boundary once, sharing it between adjacent cells.
fn edge(index: u32, input: u32, output: u32) -> usize {
    (u64::from(index) * u64::from(input)).div_ceil(u64::from(output)) as usize
}

/// Consume a fresh static PNG reader, keeping just one native input row
/// and a row of exact integer sums. Each channel is averaged independently.
/// Call this before colour transforms, including premultiplication.
pub fn thumbnail8<B: AsRef<[u8]>>(rows: Rows<B>, to: (u32, u32)) -> Result<Vec<u8>, DecodeError> {
    if rows.is_16_bit() {
        return Err(DecodeError::Invalid);
    }
    thumbnail(rows, to, |v| v as u8)
}

/// Like [thumbnail8] for deep samples. No intermediate conversion to bytes.
pub fn thumbnail16<B: AsRef<[u8]>>(rows: Rows<B>, to: (u32, u32)) -> Result<Vec<u16>, DecodeError> {
    if !rows.is_16_bit() {
        return Err(DecodeError::Invalid);
    }
    thumbnail(rows, to, |v| v as u16)
}

fn thumbnail<B: AsRef<[u8]>, T>(rows: Rows<B>, to: (u32, u32), sample: impl Fn(u64) -> T) -> Result<Vec<T>, DecodeError> {
    use crate::encode::Layout;
    match rows.layout() {
        Layout::Gray => average::<1, _, _>(rows, to, sample),
        Layout::GrayAlpha => average::<2, _, _>(rows, to, sample),
        Layout::Rgb => average::<3, _, _>(rows, to, sample),
        Layout::Rgba => average::<4, _, _>(rows, to, sample),
    }
}

fn average<const C: usize, B: AsRef<[u8]>, T>(mut rows: Rows<B>, to: (u32, u32), sample: impl Fn(u64) -> T) -> Result<Vec<T>, DecodeError> {
    use DecodeError::{Invalid, Limit};
    let (w, h) = rows.dimensions();
    let (nw, nh) = to;
    check((w, h), to).map_err(|e| if e == Error::Geometry { Invalid } else { Limit })?;
    let channels = C;
    let bytes = if rows.is_16_bit() { 2 } else { 1 };
    let stride = (nw as usize).checked_mul(channels).ok_or(Limit)?;
    let mut output = reserved(stride.checked_mul(nh as usize).ok_or(Limit)?).map_err(|_| Limit)?;
    let mut buf = reserved(rows.row_bytes()).map_err(|_| Limit)?;
    buf.resize(rows.row_bytes(), 0u8);
    let mut sums = reserved(stride).map_err(|_| Limit)?;
    sums.resize(stride, 0u64);
    let mut ends = reserved(nw as usize + 1).map_err(|_| Limit)?;
    ends.extend((0..=nw).map(|x| edge(x, w, nw)));
    let mut top = 0;
    for y in 1..=nh {
        let bottom = edge(y, h, nh);
        for _ in top..bottom {
            if !rows.read_row(&mut buf)? {
                return Err(Invalid);
            }
            for (bounds, pixel) in ends.windows(2).zip(sums.chunks_exact_mut(channels)) {
                let part = &buf[bounds[0] * channels * bytes..bounds[1] * channels * bytes];
                if bytes == 1 {
                    for p in part.as_chunks::<C>().0 {
                        for (sum, &v) in pixel[..C].iter_mut().zip(p) {
                            *sum += u64::from(v);
                        }
                    }
                } else {
                    for p in part.as_chunks::<2>().0.as_chunks::<C>().0 {
                        for (sum, &v) in pixel[..C].iter_mut().zip(p) {
                            *sum += u64::from(u16::from_ne_bytes(v));
                        }
                    }
                }
            }
        }
        // Both input axes are bounded by 2^22. Even a single cell
        // containing every 16-bit sample fits a 64-bit accumulator.
        for (bounds, pixel) in ends.windows(2).zip(sums.chunks_exact_mut(channels)) {
            let count = (bounds[1] - bounds[0]) as u64 * (bottom - top) as u64;
            if count == 0 {
                return Err(Invalid);
            }
            for sum in pixel {
                output.push(sample((*sum + count / 2) / count));
                *sum = 0;
            }
        }
        top = bottom;
    }
    Ok(output)
}
