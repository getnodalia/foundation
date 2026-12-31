//! Check structure without allocating a JSON tree or following nested containers.
use super::{Error, MANIFEST};
use serde::Deserialize;
use serde_json::Value;

/// Normal editor limit for nested groups.
pub const MAX_GROUP_DEPTH: usize = 100;
/// Hard ceiling even if a caller requests a larger budget.
pub const MAX_DEPTH: usize = 400;
/// Default budget for container openings and separators.
pub const MAX_MANIFEST_ITEMS: usize = 4 << 20;

/// The envelope and leaf data need 67 levels. Each group can add three more.
pub const fn manifest_depth(groups: usize) -> usize {
    groups.saturating_mul(3).saturating_add(67)
}

/// Policy shared by the JSON reader and the editor's object loader.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[non_exhaustive]
pub struct Limits {
    /// Maximum uncompressed JSON length.
    pub max_manifest_bytes: usize,
    /// Per-object allowance enforced by the host.
    pub max_blob_bytes: usize,
    /// Bundle-wide allowance enforced by the host.
    pub max_total_bytes: u64,
    /// Allowed JSON nesting, capped at [MAX_DEPTH].
    pub max_depth: usize,
    /// Allowed container openings and commas outside strings.
    pub max_items: usize,
}

impl Default for Limits {
    fn default() -> Self {
        Self {
            max_depth: manifest_depth(MAX_GROUP_DEPTH),
            max_items: MAX_MANIFEST_ITEMS,
            max_manifest_bytes: 256 << 20,
            max_blob_bytes: 1 << 30,
            max_total_bytes: 16 << 30,
        }
    }
}

// Inside a string only quotes and backslashes matter. Skip ordinary spans
// a word at a time, including UTF-8 bytes. A zero byte in either XOR result
// borrows from its high bit on subtraction. Only use this as a yes/no test.
fn ordinary(word: [u8; 8]) -> bool {
    const ONES: u64 = u64::from_ne_bytes([1; 8]);
    const HIGH: u64 = ONES << 7;
    let has_zero = |x: u64| x.wrapping_sub(ONES) & !x & HIGH;
    let data = u64::from_ne_bytes(word);
    (has_zero(data ^ u64::from_ne_bytes([b'"'; 8])) | has_zero(data ^ u64::from_ne_bytes([b'\\'; 8]))) == 0
}

fn after_string(mut rest: &[u8]) -> &[u8] {
    while let Some((&byte, tail)) = rest.split_first() {
        match byte {
            b'"' => return tail,
            b'\\' => rest = tail.get(1..).unwrap_or_default(),
            _ => {
                rest = tail;
                while let Some((word, next)) = rest.split_first_chunk::<8>() {
                    if !ordinary(*word) {
                        break;
                    }
                    rest = next;
                }
            }
        }
    }
    rest
}

/// Preflight size, depth and item budgets. This does not validate JSON syntax.
pub fn check_manifest(bytes: &[u8], limits: &Limits) -> Result<(), Error> {
    let cap = limits.max_depth.min(MAX_DEPTH);
    if bytes.len() > limits.max_manifest_bytes {
        return Err(Error::LimitExceeded(format!("`{MANIFEST}` exceeds {} bytes", limits.max_manifest_bytes)));
    }
    // A byte can add at most one level and one item, even for malformed input.
    if bytes.len() <= cap.min(limits.max_items) {
        return Ok(());
    }
    let mut remaining = limits.max_items;
    let mut depth = 0usize;
    let mut input = bytes;
    while let Some((&byte, tail)) = input.split_first() {
        input = tail;
        match byte {
            b'"' => {
                input = after_string(tail);
                continue;
            }
            b']' | b'}' => {
                depth = depth.saturating_sub(1);
                continue;
            }
            b'[' | b'{' => {
                depth += 1;
                if depth > cap {
                    return Err(Error::LimitExceeded(format!("manifest JSON nested deeper than {cap} levels")));
                }
            }
            b',' => {}
            _ => continue,
        }
        if remaining == 0 {
            return Err(Error::LimitExceeded(format!("manifest JSON holds more than {} values", limits.max_items)));
        }
        remaining -= 1;
    }
    Ok(())
}

/// Parse exactly one JSON value, including editor documents deeper than Serde's default.
pub fn parse_manifest(bytes: &[u8], limits: &Limits) -> Result<Value, Error> {
    check_manifest(bytes, limits)?;
    let mut parser = serde_json::Deserializer::from_slice(bytes);
    // The preflight applies the hard cap before any recursive work.
    parser.disable_recursion_limit();
    let value = Value::deserialize(&mut parser)?;
    parser.end()?;
    Ok(value)
}
