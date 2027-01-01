//! Separable Gaussian filtering for packed images.

use crate::encode::Layout;

/// Errors returned before filtering starts.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Error {
    /// An axis is empty or the byte count disagrees with the given geometry.
    Geometry,
    /// Sigma must be positive, normal, and require a radius of at most 128 pixels.
    Sigma,
    /// The output or working rows do not fit in memory.
    Limit,
}

fn buffer<T: Default + Clone>(n: usize) -> Result<Vec<T>, Error> {
    let mut values = Vec::new();
    values.try_reserve_exact(n).map_err(|_| Error::Limit)?;
    values.resize(n, T::default());
    Ok(values)
}

// A symmetric kernel needs one weight per distance. Normalize over the
// complete footprint in scan order to keep rounding stable across axes.
fn weights(sigma: f32) -> Result<Vec<f32>, Error> {
    if !sigma.is_normal() || sigma < 0.0 {
        return Err(Error::Sigma);
    }
    let radius = (((sigma - 0.8) / 0.3 + 1.5) as usize).max(1);
    if radius > 128 {
        return Err(Error::Sigma);
    }
    let mut half = buffer(radius + 1)?;
    let scale = (sigma * std::f32::consts::TAU.sqrt()).recip();
    for (offset, value) in half.iter_mut().enumerate() {
        let x = offset as f32 / sigma;
        *value = (-0.5 * (x * x)).exp() * scale;
    }
    let norm = half[1..].iter().rev().chain(&half).sum::<f32>().recip();
    for weight in &mut half {
        *weight *= norm;
    }
    Ok(half)
}

// Accumulate entire spans so adjacent samples can be processed together.
// Use a fused operation only where it is available in hardware.
#[inline]
fn add_pair(sums: &mut [f32], first: &[f32], second: &[f32], weight: f32) {
    for ((value, &a), &b) in sums.iter_mut().zip(first).zip(second) {
        if cfg!(any(target_feature = "fma", all(target_arch = "aarch64", target_feature = "neon"))) {
            *value = (a + b).mul_add(weight, *value);
        } else {
            *value += (a + b) * weight;
        }
    }
}

fn horizontal(src: &[u8], dst: &mut [f32], padded: &mut [f32], channels: usize, kernel: &[f32]) {
    let pad = (kernel.len() - 1) * channels;
    let (left, rest) = padded.split_at_mut(pad);
    let (row, right) = rest.split_at_mut(src.len());
    for ((pixel, sum), &sample) in row.iter_mut().zip(dst.iter_mut()).zip(src) {
        *pixel = f32::from(sample);
        *sum = *pixel * kernel[0];
    }
    for pixel in left.chunks_exact_mut(channels) {
        pixel.copy_from_slice(&row[..channels]);
    }
    for pixel in right.chunks_exact_mut(channels) {
        pixel.copy_from_slice(&row[row.len() - channels..]);
    }
    for (d, &weight) in kernel.iter().enumerate().skip(1).rev() {
        let delta = d * channels;
        add_pair(dst, &padded[pad - delta..], &padded[pad + delta..], weight);
    }
}

/// Blur a tightly packed byte image, clamping neighbours to the nearest edge.
/// All channels, including alpha, are filtered independently. The caller
/// chooses whether to premultiply the colour channels before filtering.
///
/// The radius is the nearest integer to `1 + (sigma - 0.8) / 0.3`, with a
/// minimum of 1 and a maximum supported radius of 128. Only the final
/// samples are rounded. Scratch holds at most `2 * radius + 1` filtered rows,
/// one padded input row and one row of sums.
pub fn gaussian8(data: &[u8], size: (u32, u32), layout: Layout, sigma: f32) -> Result<Vec<u8>, Error> {
    let (width, height) = (size.0 as usize, size.1 as usize);
    let channels = layout.channels();
    let stride = width.checked_mul(channels).ok_or(Error::Geometry)?;
    if data.is_empty() || stride.checked_mul(height) != Some(data.len()) {
        return Err(Error::Geometry);
    }
    let kernel = weights(sigma)?;
    let radius = kernel.len() - 1;
    let capacity = height.min(2 * radius + 1);
    let mut cache = buffer(stride.checked_mul(capacity).ok_or(Error::Limit)?)?;
    let mut padded = buffer(stride.checked_add(2 * radius * channels).ok_or(Error::Limit)?)?;
    let mut sums = buffer(stride)?;
    let mut out = buffer(data.len())?;

    let mut next = 0;
    for (y, dst) in out.chunks_exact_mut(stride).enumerate() {
        // Each source row is filtered once. The next write replaces the
        // row immediately above the current vertical footprint.
        while next <= (y + radius).min(height - 1) {
            let at = next * stride;
            let slot = (next % capacity) * stride;
            horizontal(&data[at..at + stride], &mut cache[slot..slot + stride], &mut padded, channels, &kernel);
            next += 1;
        }
        let row = |index: usize| {
            let start = (index % capacity) * stride;
            &cache[start..start + stride]
        };
        for (sum, &sample) in sums.iter_mut().zip(row(y)) {
            *sum = sample * kernel[0];
        }
        for (d, &weight) in kernel.iter().enumerate().skip(1).rev() {
            add_pair(&mut sums, row(y.saturating_sub(d)), row((y + d).min(height - 1)), weight);
        }
        for (byte, &value) in dst.iter_mut().zip(&sums) {
            *byte = value.round() as u8;
        }
    }
    Ok(out)
}
