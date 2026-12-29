//! Padded inline assets. Ignore ASCII whitespace and the unused low bits of
//! the last digit, but reject independent groups after the first padding.
//! Long scans offer cancellation without allocating a second input buffer.

pub use super::encode;
use super::{INDEX, INVALID, triple};
use std::convert::Infallible;

const STEP: usize = 65536;

/// Decoded size for well-formed data. Does not verify the alphabet.
pub fn decoded_len(text: &str) -> u64 {
    let Ok(size) = decoded_len_with_check(text, || Ok::<_, Infallible>(()));
    size
}

/// Measure the output with checkpoints even for whitespace-only data.
pub fn decoded_len_with_check<E>(text: &str, mut check: impl FnMut() -> Result<(), E>) -> Result<u64, E> {
    measure(text, &mut check).map(|(bytes, _)| bytes)
}

fn measure<E>(text: &str, check: &mut impl FnMut() -> Result<(), E>) -> Result<(u64, bool), E> {
    let mut visible = 0u64;
    let mut padding = 0u64;
    check()?;
    for block in text.as_bytes().chunks(STEP) {
        check()?;
        for &ch in block {
            if ch.is_ascii_whitespace() {
                continue;
            }
            visible += 1;
            padding = if ch == b'=' { 2.min(padding + 1) } else { 0 };
        }
    }
    Ok(((visible / 4 * 3).saturating_sub(padding), visible.is_multiple_of(4)))
}

/// Decode one padded value, accepting line wrapping between any symbols.
pub fn decode(text: &str) -> Option<Vec<u8>> {
    let Ok(bytes) = decode_with_check(text, || Ok::<_, Infallible>(()));
    bytes
}

/// Decode with bounded work between callbacks. Invalid data yields Ok(None).
pub fn decode_with_check<E>(text: &str, check: impl FnMut() -> Result<(), E>) -> Result<Option<Vec<u8>>, E> {
    decode_at_most(text, u64::MAX, check)
}

/// Reject over-budget data before reserving space. Reuse the same alphabet
/// table and three-byte expansion as the canonical codec.
pub fn decode_at_most<E>(text: &str, limit: u64, mut check: impl FnMut() -> Result<(), E>) -> Result<Option<Vec<u8>>, E> {
    let (size, complete) = measure(text, &mut check)?;
    if !complete || size > limit {
        return Ok(None);
    }
    let Ok(size) = usize::try_from(size) else { return Ok(None) };
    let mut output = Vec::new();
    if output.try_reserve_exact(size).is_err() {
        return Ok(None);
    }
    let mut group = [0; 4];
    let mut used = 0;
    let mut pad = 0;
    for block in text.as_bytes().chunks(STEP) {
        check()?;
        for &ch in block {
            if ch.is_ascii_whitespace() {
                continue;
            }
            let value = if ch == b'=' {
                if used < 2 {
                    return Ok(None);
                }
                pad += 1;
                0
            } else {
                let v = INDEX[ch as usize];
                if v == INVALID || pad != 0 {
                    return Ok(None);
                }
                v
            };
            group[used] = value;
            used += 1;
            if used == 4 {
                let [a, b, c, d] = group;
                output.extend_from_slice(&triple(a, b, c, d)[..3 - pad]);
                used = 0;
            }
        }
    }
    Ok((used == 0).then_some(output))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn only_the_last_quartet_may_be_padded() {
        for text in ["Zh =", " Z=g=", "a===", "====", "AA== =", "Zg==YXNk", "AB++-_+="] {
            assert_eq!(decode(text), None, "{text}");
        }
        assert_eq!(decode(" Z h\n=\r= "), Some(vec![102]));
        assert_eq!(decode("Zm9="), Some(b"fo".to_vec()));
        assert_eq!(decode("  \t"), Some(vec![]));
        for n in 0..=512 {
            let input: Vec<u8> = (0..n).map(|i| i as u8).collect();
            let text = encode(&input);
            assert_eq!(decoded_len(&text), n as u64);
            assert_eq!(decode(&text), Some(input));
        }
    }
    #[test]
    fn cancellation_and_padding_across_chunks() {
        let text = " ".repeat(STEP - 3) + "YQ==";
        assert_eq!(decode(&text), Some(vec![97]));
        assert_eq!(decode(&(text.clone() + "    YQ==")), None);
        assert_eq!(decode_at_most(&text, 0, || Ok::<_, ()>(())), Ok(None));
        for stop in 1..=5 {
            let mut k = 0;
            assert_eq!(
                decode_with_check(&text, || {
                    k += 1;
                    if k == stop { Err(k) } else { Ok(()) }
                }),
                Err(stop)
            );
        }
    }
}
