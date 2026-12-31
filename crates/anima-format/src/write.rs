//! Serialize the model once, including when a small file needs indentation.
use super::{FORMAT_NAME, FORMAT_VERSION, PRETTY_LIMIT};
use serde::Serialize;

#[derive(Serialize)]
struct Project<'a, P, T> {
    format: &'static str,
    version: u32,
    generator: &'a str,
    paths: &'a [P],
    document: &'a T,
}

/// Serialize the project without a trailing newline. The compact UTF-8 byte
/// count determines the layout. The payload is visited only once.
pub fn write<P: Serialize, T: Serialize>(generator: &str, paths: &[P], document: &T) -> serde_json::Result<String> {
    write_version(FORMAT_VERSION, generator, paths, document)
}

/// Use the schema selected by the host, including revision 4 for mixed armatures.
/// The caller supplies a model compatible with that revision.
pub fn write_version<P: Serialize, T: Serialize>(version: u32, generator: &str, paths: &[P], document: &T) -> serde_json::Result<String> {
    let project = Project { format: FORMAT_NAME, version, generator, paths, document };
    let compact = serde_json::to_string(&project)?;
    if compact.len() >= PRETTY_LIMIT {
        return Ok(compact);
    }
    Ok(indent(&compact))
}

// Only for compact JSON just produced by Serde. Copy runs verbatim so
// numbers, duplicate keys, escaping and UTF-8 survive the layout pass.
fn indent(compact: &str) -> String {
    let mut output = String::with_capacity(compact.len() * 2);
    let mut padding = String::new();
    let mut start = 0;
    let mut in_string = false;
    let mut escaped = false;
    let bytes = compact.as_bytes();
    for (at, &byte) in bytes.iter().enumerate() {
        if in_string {
            if escaped {
                escaped = false;
            } else if byte == b'\\' {
                escaped = true;
            } else if byte == b'"' {
                in_string = false;
            }
            continue;
        }
        match byte {
            b'"' => in_string = true,
            b':' => {
                output.push_str(&compact[start..=at]);
                output.push(' ');
                start = at + 1;
            }
            b'{' | b'[' | b',' => {
                if byte != b',' {
                    if matches!(bytes.get(at + 1), Some(b'}' | b']')) {
                        continue;
                    }
                    padding.push_str("  ");
                }
                output.push_str(&compact[start..=at]);
                output.push('\n');
                output.push_str(&padding);
                start = at + 1;
            }
            b'}' | b']' => {
                if matches!(bytes.get(at.wrapping_sub(1)), Some(b'{' | b'[')) {
                    continue;
                }
                padding.truncate(padding.len().saturating_sub(2));
                output.push_str(&compact[start..at]);
                output.push('\n');
                output.push_str(&padding);
                start = at;
            }
            _ => {}
        }
    }
    output.push_str(&compact[start..]);
    output
}
