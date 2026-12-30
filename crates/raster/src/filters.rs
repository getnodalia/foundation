//! Adaptive PNG scanline filtering. Each call starts a new image or Adam7 pass.

/// Failure before any row was emitted.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum FilterError {
    /// Invalid row length, pixel width or input length.
    Geometry,
    /// Unable to reserve temporary row storage.
    Allocation,
}

fn score(row: &[u8]) -> u64 {
    row.iter().map(|&v| u64::from((v as i8).unsigned_abs())).sum()
}

#[inline]
pub(crate) fn predict(left: u8, above: u8, diagonal: u8) -> u8 {
    // Distances from the Paeth estimate to left, above and upper left.
    let x = i16::from(above) - i16::from(diagonal);
    let y = i16::from(left) - i16::from(diagonal);
    let corner = (x + y).abs();
    let nearest = if x.abs() <= y.abs() { left } else { above };
    if corner < x.abs().min(y.abs()) { diagonal } else { nearest }
}

fn consider<'a>(tag: u8, choice: &mut (u64, u8), best: &mut &'a mut [u8], work: &mut &'a mut [u8]) {
    let cost = score(work);
    if cost < choice.0 {
        *choice = (cost, tag);
        std::mem::swap(best, work);
    }
}

/// Filter a complete pass of packed PNG bytes, in scanline order.
///
/// Supply the byte stride without filter tags. Use a distance of one for
/// sub-byte pixels. A caller can feed each borrowed result into a compressor.
/// Minimize the sum of absolute signed residuals, keeping the lowest tag on
/// ties. The two scratch rows are reused across the pass.
pub fn filter_rows(bytes: &[u8], stride: usize, distance: usize, emit: impl FnMut(u8, &[u8])) -> Result<(), FilterError> {
    filter_band(bytes, None, stride, distance, emit)
}

/// Filter a band independently, using the last unfiltered scanline of the
/// previous band for prediction. Pass None for the first band in each pass.
/// The result is identical to filtering the contiguous pass with [`filter_rows`].
pub fn filter_band<'a>(
    bytes: &'a [u8],
    mut previous: Option<&'a [u8]>,
    stride: usize,
    distance: usize,
    mut emit: impl FnMut(u8, &[u8]),
) -> Result<(), FilterError> {
    if previous.is_some_and(|p| p.len() != stride) || !valid_stride(stride, distance) || !bytes.len().is_multiple_of(stride) {
        return Err(FilterError::Geometry);
    }
    if bytes.is_empty() {
        return Ok(());
    }
    let mut scratch = reserve_rows(stride, 2)?;
    for row in bytes.chunks_exact(stride) {
        filter_line(row, previous.replace(row), distance, &mut scratch, &mut emit);
    }
    Ok(())
}

/// Generate and filter a pass one scanline at a time, with four rows of storage.
///
/// The producer receives the zero-based row number and a zeroed row of packed
/// bytes. Each filtered result is emitted before the next row is requested.
/// Use a new call per Adam7 pass to reset the predictor. Allocation or geometry
/// errors occur before either callback runs. For contiguous bytes use [`filter_rows`].
pub fn filter_generated_rows(
    height: usize,
    stride: usize,
    distance: usize,
    mut fill: impl FnMut(usize, &mut [u8]),
    mut emit: impl FnMut(u8, &[u8]),
) -> Result<(), FilterError> {
    if !valid_stride(stride, distance) {
        return Err(FilterError::Geometry);
    }
    if height == 0 {
        return Ok(());
    }
    let mut storage = reserve_rows(stride, 4)?;
    let (source, scratch) = storage.split_at_mut(2 * stride);
    let (mut current, mut previous) = source.split_at_mut(stride);
    for y in 0..height {
        current.fill(0);
        fill(y, current);
        let above = (y != 0).then_some(&*previous);
        filter_line(current, above, distance, scratch, &mut emit);
        std::mem::swap(&mut current, &mut previous);
    }
    Ok(())
}

fn valid_stride(stride: usize, distance: usize) -> bool {
    matches!(distance, 1 | 2 | 3 | 4 | 6 | 8) && stride >= distance && stride.is_multiple_of(distance)
}

fn reserve_rows(stride: usize, rows: usize) -> Result<Vec<u8>, FilterError> {
    let size = stride.checked_mul(rows).ok_or(FilterError::Allocation)?;
    let mut scratch = Vec::new();
    scratch.try_reserve_exact(size).map_err(|_| FilterError::Allocation)?;
    scratch.resize(size, 0);
    Ok(scratch)
}

fn filter_line(row: &[u8], above: Option<&[u8]>, distance: usize, scratch: &mut [u8], emit: &mut impl FnMut(u8, &[u8])) {
    let stride = row.len();
    let (mut best, mut work) = scratch.split_at_mut(stride);
    let cost = score(row);
    if cost == 0 {
        emit(0, row);
        return;
    }
    // With a nonzero row, neither None nor Sub can score zero.
    if above == Some(row) {
        best.fill(0);
        emit(2, best);
        return;
    }
    let mut choice = (cost, 0);
    work[..distance].copy_from_slice(&row[..distance]);
    let tail = &row[distance..];
    for ((out, &pixel), &left) in work[distance..].iter_mut().zip(tail).zip(row) {
        *out = pixel.wrapping_sub(left);
    }
    consider(1, &mut choice, &mut best, &mut work);
    if let Some(top) = above {
        for ((out, &pixel), &up) in work.iter_mut().zip(row).zip(top) {
            *out = pixel.wrapping_sub(up);
        }
        consider(2, &mut choice, &mut best, &mut work);
        work[..distance].iter_mut().enumerate().for_each(|(i, v)| *v = row[i].wrapping_sub(top[i] >> 1));
        let upper = &top[distance..];
        for (((out, &pixel), &left), &up) in work[distance..].iter_mut().zip(tail).zip(row).zip(upper) {
            *out = pixel.wrapping_sub(u8::midpoint(left, up));
        }
        consider(3, &mut choice, &mut best, &mut work);
        for i in 0..distance {
            work[i] = row[i].wrapping_sub(top[i]);
        }
        for ((((out, &pixel), &left), &up), &corner) in work[distance..].iter_mut().zip(tail).zip(row).zip(upper).zip(top) {
            *out = pixel.wrapping_sub(predict(left, up, corner));
        }
        consider(4, &mut choice, &mut best, &mut work);
    } else {
        // In the first row Up duplicates None and Paeth duplicates Sub.
        work[..distance].copy_from_slice(&row[..distance]);
        for i in distance..stride {
            work[i] = row[i].wrapping_sub(row[i - distance] >> 1);
        }
        consider(3, &mut choice, &mut best, &mut work);
    }
    let tag = choice.1;
    emit(tag, if tag == 0 { row } else { best });
}
