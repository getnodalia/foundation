// SPDX-License-Identifier: MIT OR Apache-2.0
//! `file:` URLs, turned into the path text they carry.

use std::borrow::Cow;

use crate::form::{is_separator, split_first};
use crate::{Refused, has_forbidden_character};

/// The path a `file:` URL carries; any other text is returned unchanged.
pub(crate) fn decode(raw: &str) -> Result<Cow<'_, str>, Refused> {
    let Some(body) = raw.get(..5).filter(|s| s.eq_ignore_ascii_case("file:")).and_then(|_| raw.get(5..)) else {
        return Ok(Cow::Borrowed(raw));
    };
    let body = body.find(['?', '#']).and_then(|end| body.get(..end)).unwrap_or(body);
    let text = percent_decode(body);
    if text.is_empty() || has_forbidden_character(&text) {
        return Err(Refused::Invalid);
    }
    strip_authority(&text).map(Cow::Owned)
}

/// Removes `//host` and the separator before a drive letter.
fn strip_authority(text: &str) -> Result<String, Refused> {
    let mut path = text;
    let mut chars = text.chars();
    if chars.next().is_some_and(is_separator) && chars.next().is_some_and(is_separator) {
        let after = text.get(2..).unwrap_or_default();
        let (host, tail) = match after.find(is_separator) {
            Some(end) => after.split_at_checked(end).unwrap_or((after, "")),
            None => (after, ""),
        };
        if let &[letter, b':' | b'|'] = host.as_bytes()
            && letter.is_ascii_alphabetic()
        {
            return Ok(format!("{}:{tail}", char::from(letter)));
        }
        if !(host.is_empty() || host.eq_ignore_ascii_case("localhost")) {
            return Err(Refused::Network);
        }
        if tail.is_empty() {
            return Err(Refused::Invalid);
        }
        path = tail;
    }
    // `/C:` and `/C|`, followed by a separator or nothing, are a drive.
    if let Some((first, rest)) = split_first(path, is_separator)
        && first.is_empty()
        && let &[letter, b':' | b'|', ref after @ ..] = rest.as_bytes()
        && letter.is_ascii_alphabetic()
        && after.first().is_none_or(|&b| is_separator(char::from(b)))
    {
        return Ok(format!("{}:{}", char::from(letter), rest.get(2..).unwrap_or_default()));
    }
    Ok(path.to_owned())
}

fn hex_pair(bytes: &[u8]) -> Option<u8> {
    let digit = |b: u8| char::from(b).to_digit(16);
    match bytes {
        &[b'%', high, low, ..] => u8::try_from(digit(high)? * 16 + digit(low)?).ok(),
        _ => None,
    }
}

/// Decodes `%XX` once. Each run of consecutive escapes is UTF-8, or else wholly Windows-1252.
/// A `%` that does not start an escape stays as it is.
fn percent_decode(text: &str) -> Cow<'_, str> {
    if !text.contains('%') {
        return Cow::Borrowed(text);
    }
    let bytes = text.as_bytes();
    let mut out = String::with_capacity(text.len());
    let mut run = Vec::new();
    let mut copied = 0;
    let mut at = 0;
    while let Some(rest) = bytes.get(at..).filter(|r| !r.is_empty()) {
        let Some(byte) = hex_pair(rest) else {
            at += 1;
            continue;
        };
        out.push_str(text.get(copied..at).unwrap_or_default());
        run.clear();
        run.push(byte);
        at += 3;
        while let Some(byte) = bytes.get(at..).and_then(hex_pair) {
            run.push(byte);
            at += 3;
        }
        match std::str::from_utf8(&run) {
            Ok(decoded) => out.push_str(decoded),
            Err(_) => out.extend(run.iter().map(|&b| windows_1252(b))),
        }
        copied = at;
    }
    out.push_str(text.get(copied..).unwrap_or_default());
    Cow::Owned(out)
}

/// The character of a byte in Windows-1252. The five unassigned bytes give the C1 control of the
/// same number, which the caller then refuses.
fn windows_1252(byte: u8) -> char {
    const HIGH: [char; 32] = [
        '€', '\u{81}', '‚', 'ƒ', '„', '…', '†', '‡', 'ˆ', '‰', 'Š', '‹', 'Œ', '\u{8d}', 'Ž', '\u{8f}', '\u{90}', '‘', '’', '“', '”', '•', '–', '—',
        '˜', '™', 'š', '›', 'œ', '\u{9d}', 'ž', 'Ÿ',
    ];
    byte.checked_sub(0x80).and_then(|i| HIGH.get(usize::from(i))).copied().unwrap_or(char::from(byte))
}
