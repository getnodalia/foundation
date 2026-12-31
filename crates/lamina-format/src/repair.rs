use std::collections::VecDeque;

use serde::de::DeserializeOwned;
use serde_json::Error;

use crate::{FormatError, Manifest, Result};

const MAX_FIXES: usize = 256;
const MAX_TRIALS: usize = 32;
const MAX_REPLAY: usize = 256 << 20;

/// Decode a manifest directly into the requested model. This function
/// accepts any format or version. [crate::Package::open_manifest] additionally
/// checks the format.
///
/// Some older writers emitted JSON null for non-finite floats. Only a null
/// rejected as a required float or number triggers bounded recovery. Other
/// malformed input and exhausted recovery limits return [FormatError::Damaged].
pub fn parse_manifest<T: DeserializeOwned>(json: &[u8]) -> Result<Manifest<T>> {
    match serde_json::from_slice(json) {
        Ok(manifest) => Ok(manifest),
        Err(error) => repair(json, error, MAX_REPLAY).map_err(|error| FormatError::Damaged(error.to_string())),
    }
}

// Serde provides the expected type as part of the diagnostic, not as a
// structured field. Fail closed if its wording changes.
fn numeric_null(error: &Error) -> bool {
    if !error.is_data() {
        return false;
    }
    let message = error.to_string();
    let reason = message.split_once(" at line ").map_or(message.as_str(), |(text, _)| text);
    let expected = reason.strip_prefix("invalid type: null, expected ").or_else(|| reason.strip_prefix("invalid type: unit value, expected "));
    matches!(expected, Some("f32" | "f64" | "a JSON number" | "a number" | "number"))
}

// serde_json reports one-based lines and byte columns. Include the byte
// at the reported column so a directly rejected null is the first trial.
fn reported_end(json: &[u8], error: &Error) -> usize {
    let line_start = if error.line() < 2 {
        0
    } else {
        let Some((index, _)) = json.iter().enumerate().filter(|(_, b)| **b == b'\n').nth(error.line() - 2) else { return 0 };
        index + 1
    };
    line_start.saturating_add(error.column()).min(json.len())
}

fn value_end(next: Option<&u8>) -> bool {
    next.is_none_or(|b| b.is_ascii_whitespace() || matches!(b, b',' | b']' | b'}'))
}

// A direct type error points just past a parsed JSON token. Quoted values
// end in a quote, so they cannot take this path. Check both separators to
// reject partial tokens, and keep the original byte offsets on replay.
fn direct(json: &[u8], end: usize) -> Option<usize> {
    let before = json[..end].strip_suffix(b"null")?;
    let previous = before.iter().rev().find(|b| !b.is_ascii_whitespace())?;
    (matches!(previous, b':' | b',' | b'[') && value_end(json.get(end))).then_some(before.len())
}

// Internal tagging can postpone type checking until the closing brace.
// Scan forward to track escapes correctly, retaining only the nearest nulls.
fn candidates(json: &[u8], end: usize) -> VecDeque<usize> {
    let mut found = VecDeque::with_capacity(MAX_TRIALS);
    let mut quoted = false;
    let mut escaped = false;
    let mut value_start = false;
    for (i, &byte) in json[..end].iter().enumerate() {
        if quoted {
            if escaped {
                escaped = false;
            } else if byte == b'\\' {
                escaped = true;
            } else if byte == b'"' {
                quoted = false;
            }
        } else if !byte.is_ascii_whitespace() {
            if value_start && byte == b'n' && json[i..end].starts_with(b"null") && value_end(json.get(i + 4)) {
                if found.len() == MAX_TRIALS {
                    found.pop_front();
                }
                found.push_back(i);
            }
            quoted = byte == b'"';
            value_start = matches!(byte, b':' | b',' | b'[');
        }
    }
    found
}

fn repair<T: DeserializeOwned>(json: &[u8], mut error: Error, mut replay: usize) -> serde_json::Result<Manifest<T>> {
    if !numeric_null(&error) || json.len() > replay {
        return Err(error);
    }
    let mut scratch = json.to_vec();
    'fix: for _ in 0..MAX_FIXES {
        let position = (error.line(), error.column());
        let end = reported_end(&scratch, &error);
        let exact = direct(&scratch, end);
        let nearby = if exact.is_some() { VecDeque::new() } else { candidates(&scratch, end) };
        for offset in exact.into_iter().chain(nearby.into_iter().rev()) {
            let Some(left) = replay.checked_sub(scratch.len()) else { return Err(error) };
            replay = left;
            // Keep the remaining byte offsets stable for subsequent errors.
            // A literal tab is JSON whitespace, but illegal in a string. A
            // misleading diagnostic pointing inside text cannot repair it.
            scratch[offset..offset + 4].copy_from_slice(b"0\t  ");
            match serde_json::from_slice(&scratch) {
                Ok(manifest) => return Ok(manifest),
                Err(next) if (next.line(), next.column()) > position && numeric_null(&next) => {
                    error = next;
                    continue 'fix;
                }
                Err(_) => scratch[offset..offset + 4].copy_from_slice(b"null"),
            }
        }
        break;
    }
    Err(error)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_misleading_error_inside_a_string_cannot_change_it() {
        let json = br#"{"format":"deckcraft","version":1,"generator":"test","presentation":":null,"}"#;
        let end = json.windows(4).position(|v| v == b"null").unwrap() + 4;
        let error: Error = serde::de::Error::custom(format!("invalid type: null, expected f64 at line 1 column {end}"));
        assert_eq!(reported_end(json, &error), end);
        assert!(repair::<String>(json, error, MAX_REPLAY).is_err());
    }

    #[test]
    fn replay_charges_the_full_document_for_every_trial() {
        type Pair = [f64; 2];
        let json = br#"{"format":"deckcraft","version":1,"generator":"test","presentation":[null,null]}"#;
        for (limit, success) in [(0, false), (2 * json.len() - 1, false), (2 * json.len(), true)] {
            let initial = serde_json::from_slice::<Manifest<Pair>>(json).unwrap_err();
            assert_eq!(repair::<Pair>(json, initial, limit).is_ok(), success);
        }
    }
}
