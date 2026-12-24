// SPDX-License-Identifier: MIT OR Apache-2.0
//! Attribute and text values as numbers and booleans. White space around them is ignored.

/// An unsigned integer.
pub fn to_u32(s: &str) -> Option<u32> {
    s.trim().parse().ok()
}

/// A signed integer.
pub fn to_i32(s: &str) -> Option<i32> {
    s.trim().parse().ok()
}

/// A signed integer.
pub fn to_i64(s: &str) -> Option<i64> {
    s.trim().parse().ok()
}

/// A finite number.
pub fn to_f64(s: &str) -> Option<f64> {
    s.trim().parse().ok().filter(|v: &f64| v.is_finite())
}

/// `1 true on t` or `0 false off f`.
pub fn to_bool(s: &str) -> Option<bool> {
    match s.trim() {
        "1" | "true" | "on" | "t" => Some(true),
        "0" | "false" | "off" | "f" => Some(false),
        _ => None,
    }
}

/// How far [`to_i64_lossy`] goes each way.
const BOUND: i64 = 9_000_000_000_000_000_000;

/// Any number, truncated towards zero and clamped to plus or minus 9.0e18.
pub fn to_i64_lossy(s: &str) -> Option<i64> {
    // Integers are read as such, so large ones keep every digit.
    let value = to_i64(s).or_else(|| to_f64(s).map(|v| v as i64))?;
    Some(value.clamp(-BOUND, BOUND))
}

/// Any number, truncated towards zero and clamped to the range.
pub fn to_i32_lossy(s: &str) -> Option<i32> {
    to_i64_lossy(s).map(|v| v.clamp(i64::from(i32::MIN), i64::from(i32::MAX)) as i32)
}

/// Any number, truncated towards zero and clamped to the range; negatives give 0.
pub fn to_u32_lossy(s: &str) -> Option<u32> {
    to_i64_lossy(s).map(|v| v.clamp(0, i64::from(u32::MAX)) as u32)
}
