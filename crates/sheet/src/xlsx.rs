//! SpreadsheetML scalar and ST_Xstring decoding for worksheet and shared-string parts.
use crate::CellError;
use std::fmt::Write;

/// A worksheet value before looking up shared strings or interpreting the date epoch.
/// Inline rich text is handled by the XML adapter before scalar decoding.
#[derive(Clone, Debug, PartialEq)]
pub enum Scalar<'a> {
    /// No cached result.
    Empty,
    /// String table position.
    Index(u32),
    /// Decoded literal text.
    Text(String),
    /// Logical value.
    Boolean(bool),
    /// Error literal.
    Error(CellError),
    /// Finite number.
    Number(f64),
    /// Raw ISO date or time.
    Date(&'a str),
    /// Preserve invalid input for the caller's warning.
    Invalid(&'a str),
}

/// Read the contents of a v element. Keep text whitespace and distinguish
/// missing values from present but malformed indices.
pub fn scalar<'a>(kind: Option<&str>, raw: Option<&'a str>) -> Scalar<'a> {
    use Scalar::*;
    let Some(input) = raw else { return Empty };
    let word = input.trim();
    match kind {
        Some("inlineStr" | "str") => Text(decode_xstring(input)),
        Some("b") => match word {
            "1" | "true" | "TRUE" => Boolean(true),
            "0" | "false" | "FALSE" => Boolean(false),
            _ => Invalid(word),
        },
        Some("s") => word.parse().map(Index).unwrap_or(Invalid(word)),
        Some("e") => Error(CellError::parse(word).unwrap_or(CellError::Value)),
        _ if word.is_empty() => Empty,
        Some("d") => Date(word),
        _ => match word.parse::<f64>() {
            Ok(0.0) => Number(0.0),
            Ok(n) if n.is_finite() => Number(n),
            _ => Invalid(word),
        },
    }
}

// Seven ASCII bytes exactly. A sign is not a hexadecimal digit.
fn code(s: &str) -> Option<u16> {
    let bytes = s.as_bytes().first_chunk::<7>()?;
    let [b'_', b'x', a, b, c, d, b'_'] = *bytes else { return None };
    [a, b, c, d].into_iter().try_fold(0u16, |n, ch| char::from(ch).to_digit(16).map(|v| (n << 4) | v as u16))
}

/// Decode escapes once. Invalid UTF-16 stays literal, including original hex case.
pub fn decode_xstring(mut s: &str) -> String {
    let mut result = String::with_capacity(s.len());
    while let Some((head, tail)) = s.split_once("_x") {
        result.push_str(head);
        let token = &s[head.len()..];
        if let Some(unit) = code(token) {
            let suffix = &tail[5..];
            if let Some(ch) = char::from_u32(u32::from(unit)) {
                result.push(ch);
                s = suffix;
                continue;
            }
            if (0xd800..=0xdbff).contains(&unit)
                && let Some(low) = code(suffix)
                && let Some(Ok(ch)) = char::decode_utf16([unit, low]).next()
            {
                result.push(ch);
                s = &suffix[7..];
                continue;
            }
        }
        result.push_str("_x");
        s = tail;
    }
    result.push_str(s);
    result
}

/// Protect literal escape prefixes and XML-incompatible characters. The
/// receiving XML writer still handles markup such as ampersands.
pub fn encode_xstring(s: &str) -> String {
    let mut result = String::with_capacity(s.len());
    for (i, ch) in s.char_indices() {
        match ch {
            '_' if code(&s[i..]).is_some() => result.push_str("_x005F_"),
            '\t' | '\n' => result.push(ch),
            '\u{fffe}' | '\u{ffff}' | '\u{0}'..='\u{1f}' | '\u{7f}'..='\u{9f}' => {
                let _ = write!(result, "_x{:04X}_", u32::from(ch));
            }
            _ => result.push(ch),
        }
    }
    result
}
