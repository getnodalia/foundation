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

fn predict(left: u8, above: u8, diagonal: u8) -> u8 {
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
pub fn filter_rows(bytes: &[u8], stride: usize, distance: usize, mut emit: impl FnMut(u8, &[u8])) -> Result<(), FilterError> {
    if !matches!(distance, 1 | 2 | 3 | 4 | 6 | 8) || stride < distance || !stride.is_multiple_of(distance) || !bytes.len().is_multiple_of(stride) {
        return Err(FilterError::Geometry);
    }
    if bytes.is_empty() {
        return Ok(());
    }
    let size = stride.checked_mul(2).ok_or(FilterError::Allocation)?;
    let mut scratch = Vec::new();
    scratch.try_reserve_exact(size).map_err(|_| FilterError::Allocation)?;
    scratch.resize(size, 0);
    let (mut best, mut work) = scratch.split_at_mut(stride);
    let mut previous = None;
    for row in bytes.chunks_exact(stride) {
        let above = previous.replace(row);
        let cost = score(row);
        if cost == 0 {
            emit(0, row);
            continue;
        }
        // With a nonzero row, neither None nor Sub can score zero.
        if above == Some(row) {
            best.fill(0);
            emit(2, best);
            continue;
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
    Ok(())
}
