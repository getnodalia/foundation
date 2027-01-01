//! Numeric and input contracts for the Gaussian filter.
use nodalia_raster::{
    blur::{Error, gaussian8},
    encode::Layout,
};

// Direct two-dimensional reference, without separability or cached rows.
fn reference(src: &[u8], w: usize, h: usize, channels: usize, sigma: f64, radius: i32) -> Vec<u8> {
    let mut dst = Vec::new();
    for y in 0..h {
        for x in 0..w {
            for c in 0..channels {
                let (mut value, mut total) = (0.0, 0.0);
                for dy in -radius..=radius {
                    let sy = y.saturating_add_signed(dy as isize).min(h - 1);
                    for dx in -radius..=radius {
                        let sx = x.saturating_add_signed(dx as isize).min(w - 1);
                        let weight = (-f64::from(dx * dx + dy * dy) / (2.0 * sigma * sigma)).exp();
                        value += f64::from(src[(sy * w + sx) * channels + c]) * weight;
                        total += weight;
                    }
                }
                dst.push((value / total).round() as u8);
            }
        }
    }
    dst
}

#[test]
fn matches_direct_convolution_across_rings_and_clamped_edges() -> Result<(), Error> {
    for (layout, channels) in [(Layout::Gray, 1), (Layout::GrayAlpha, 2), (Layout::Rgb, 3), (Layout::Rgba, 4)] {
        for (w, h) in [(1, 21), (11, 1), (2, 3), (7, 37), (32, 11)] {
            let input: Vec<_> = (0..w * h * channels).map(|i| ((i * 193) ^ (i / 9)) as u8).collect();
            for (sigma, radius) in [(0.5, 1), (1.0, 2), (1.5, 3), (2.4, 6)] {
                let result = gaussian8(&input, (w as u32, h as u32), layout, sigma)?;
                let expected = reference(&input, w, h, channels, f64::from(sigma), radius);
                assert_eq!(result.len(), expected.len());
                for (i, (&a, b)) in result.iter().zip(expected).enumerate() {
                    assert!(a.abs_diff(b) <= 1, "{layout:?} {w}x{h} sigma={sigma} at {i}: {a} vs {b}");
                }
            }
        }
    }
    Ok(())
}

#[test]
fn keeps_hidden_colours_and_only_rounds_after_both_axes() -> Result<(), Error> {
    let mut points = [0; 9 * 4];
    points[16..20].copy_from_slice(&[255, 0, 9, 0]);
    let blurred = gaussian8(&points, (3, 3), Layout::Rgba, 1.0)?;
    assert_eq!(&blurred[16..20], &[41, 0, 1, 0]);
    assert!(blurred.as_chunks::<4>().0.iter().all(|p| p[0] > 0 && p[1] == 0 && p[3] == 0));
    let constant = [1, 102, 254, 127];
    for sigma in [f32::MIN_POSITIVE, 0.5, 25.46, 38.9] {
        assert_eq!(gaussian8(&constant, (1, 1), Layout::Rgba, sigma)?, constant);
    }
    Ok(())
}

#[test]
fn rejects_bad_sizes_and_unbounded_kernels() {
    for sigma in [-1.0, 0.0, f32::from_bits(1), f32::NAN, f32::INFINITY, 40.0, f32::MAX] {
        assert_eq!(gaussian8(&[0], (1, 1), Layout::Gray, sigma), Err(Error::Sigma));
    }
    for size in [(0, 1), (1, 0), (u32::MAX, u32::MAX), (2, 1)] {
        assert_eq!(gaussian8(&[0; 4], size, Layout::Rgba, 1.0), Err(Error::Geometry));
    }
    assert_eq!(gaussian8(&[], (0, 0), Layout::Gray, 1.0), Err(Error::Geometry));
}
