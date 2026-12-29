//! Independent PNG decoder and filter choice oracle.
use nodalia_raster::filters::{FilterError, filter_generated_rows, filter_rows};

fn predictor(tag: u8, a: u8, b: u8, c: u8) -> u8 {
    let target = i32::from(a) + i32::from(b) - i32::from(c);
    match tag {
        0 => 0,
        1 => a,
        2 => b,
        3 => ((u16::from(a) + u16::from(b)) >> 1) as u8,
        _ => [a, b, c].into_iter().min_by_key(|&v| target.abs_diff(i32::from(v))).unwrap_or_default(),
    }
}

#[test]
fn every_png_pixel_width_agrees_with_a_scalar_oracle() {
    let mut seen = [false; 5];
    let mut seed = 41_u32;
    for distance in [1, 2, 3, 4, 6, 8] {
        for width in [1, 2, 7, 31, 257] {
            let stride = width * distance;
            let mut raw = vec![0_u8; stride * 22];
            for v in &mut raw[stride..] {
                seed = seed.wrapping_mul(1664525).wrapping_add(1013904223);
                *v = (seed >> 24) as u8;
            }
            raw.copy_within(stride..2 * stride, 2 * stride);
            let mut offset = 0;
            let result = filter_rows(&raw, stride, distance, |tag, line| {
                assert_eq!(line.len(), stride);
                seen[usize::from(tag)] = true;
                let mut costs = [0_u64; 5];
                for (i, &v) in line.iter().enumerate() {
                    let pos = offset + i;
                    let a = if i >= distance { raw[pos - distance] } else { 0 };
                    let b = if offset > 0 { raw[pos - stride] } else { 0 };
                    let c = if offset > 0 && i >= distance { raw[pos - stride - distance] } else { 0 };
                    assert_eq!(v.wrapping_add(predictor(tag, a, b, c)), raw[pos]);
                    for f in 0..5_u8 {
                        let diff = raw[pos].abs_diff(predictor(f, a, b, c));
                        costs[usize::from(f)] += u64::from(diff.min(diff.wrapping_neg()));
                    }
                }
                let winner = (0..5_u8).min_by_key(|&f| costs[usize::from(f)]);
                assert_eq!(Some(tag), winner);
                offset += stride;
            });
            assert_eq!(result, Ok(()));
            assert_eq!(offset, raw.len());
        }
    }
    assert!(seen.into_iter().all(|v| v));
}

#[test]
fn malformed_passes_never_invoke_the_consumer() {
    let mut calls = 0;
    for (n, stride, distance) in [(0, 0, 1), (4, 2, 0), (10, 5, 5), (12, 3, 2), (4, 2, 4), (7, 4, 1)] {
        assert_eq!(filter_rows(&vec![0; n], stride, distance, |_, _| calls += 1), Err(FilterError::Geometry));
    }
    assert_eq!(filter_rows(&[], 8, 4, |_, _| calls += 1), Ok(()));
    assert_eq!(calls, 0);
}

#[test]
fn streamed_passes_match_borrowed_rows_with_zeroed_padding() {
    use std::cell::Cell;
    for dist in [1, 2, 3, 4, 6, 8] {
        for height in [1, 2, 3, 64, 257] {
            let stride = dist * 11;
            let mut raw = vec![0; height * stride];
            for (y, row) in raw.chunks_exact_mut(stride).enumerate() {
                let len = stride - y % 4;
                for (i, v) in row[..len].iter_mut().enumerate() {
                    *v = (i * 19 + y * 151) as u8;
                }
            }
            let mut expected = Vec::new();
            assert_eq!(filter_rows(&raw, stride, dist, |tag, bytes| expected.push((tag, bytes.to_vec()))), Ok(()));
            let done = Cell::new(0);
            let result = filter_generated_rows(
                height,
                stride,
                dist,
                |y, row| {
                    assert_eq!(y, done.get());
                    assert!(row.iter().all(|&b| b == 0));
                    let len = stride - y % 4;
                    row[..len].copy_from_slice(&raw[y * stride..][..len]);
                },
                |tag, bytes| {
                    let (want, line) = &expected[done.get()];
                    assert_eq!((*want, line.as_slice()), (tag, bytes));
                    done.set(done.get() + 1);
                },
            );
            assert_eq!(result, Ok(()));
            assert_eq!(done.get(), height);
        }
    }
}

#[test]
fn invalid_or_empty_generated_passes_do_not_call_the_producer() {
    for (height, stride, distance, expected) in [
        (1, 0, 0, Err(FilterError::Geometry)),
        (1, 7, 3, Err(FilterError::Geometry)),
        (1, usize::MAX, 1, Err(FilterError::Allocation)),
        (0, usize::MAX, 1, Ok(())),
    ] {
        let (mut reads, mut writes) = (0, 0);
        let result = filter_generated_rows(height, stride, distance, |_, _| reads += 1, |_, _| writes += 1);
        assert_eq!(result, expected);
        assert_eq!((reads, writes), (0, 0));
    }
}

#[test]
fn band_boundaries_do_not_reset_the_predictor() -> Result<(), FilterError> {
    use nodalia_raster::filters::filter_band;
    let data: Vec<u8> = (0..1932).map(|i| (i / 42 + i % 5) as u8).collect();
    let mut whole = Vec::new();
    filter_rows(&data, 42, 6, |tag, row| whole.push((tag, row.to_vec())))?;
    for n in 1..=46 {
        let mut split = Vec::new();
        let mut above = None;
        for band in data.chunks(42 * n) {
            filter_band(band, above, 42, 6, |tag, row| split.push((tag, row.to_vec())))?;
            above = band.last_chunk::<42>().map(|r| r.as_slice());
        }
        assert_eq!(split, whole);
    }
    assert_eq!(filter_band(&data, Some(&[1; 41]), 42, 6, |_, _| {}), Err(FilterError::Geometry));
    Ok(())
}
