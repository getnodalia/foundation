// SPDX-License-Identifier: MIT OR Apache-2.0
//! Base64 for embedded images, file data and font manifests.
//!
//! Use [`decode`] for new formats. Existing commands use [`decode_compat`] or, where
//! padding can occur inside the payload, [`decode_legacy_file`]. Ánima documents store
//! independently padded groups. Read these with [`decode_padded_blocks`]. For Celdas
//! use [`decode_workbook`]. Strip data URLs at the caller.
//!
//! ```
//! let mut uri = String::from("data:image/png;base64,");
//! nodalia_base64::append(&mut uri, b"\x89PNG");
//! assert_eq!(uri, "data:image/png;base64,iVBORw==");
//! ```

const SYMBOLS: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

/// Standard RFC 4648 alphabet with padding, on one line.
pub fn encode(data: &[u8]) -> String {
    let mut text = String::new();
    append(&mut text, data);
    text
}

/// Append a complete padded payload without allocating a separate encoded string.
pub fn append(text: &mut String, data: &[u8]) {
    text.reserve(data.len().div_ceil(3) * 4);
    let symbol = |n: u8| char::from(SYMBOLS[usize::from(n & 63)]);
    let (triples, tail) = data.as_chunks::<3>();
    for &[a, b, c] in triples {
        text.push(symbol(a >> 2));
        text.push(symbol((a << 4) | (b >> 4)));
        text.push(symbol((b << 2) | (c >> 6)));
        text.push(symbol(c));
    }
    if let Some((&a, rest)) = tail.split_first() {
        let b = rest.first().copied().unwrap_or_default();
        text.push(symbol(a >> 2));
        text.push(symbol((a << 4) | (b >> 4)));
        text.push(if rest.is_empty() { '=' } else { symbol(b << 2) });
        text.push('=');
    }
}

const INVALID: u8 = 255;

const INDEX: [u8; 256] = {
    let mut index = [INVALID; 256];
    let mut n = 0;
    while n < SYMBOLS.len() {
        index[SYMBOLS[n] as usize] = n as u8;
        n += 1;
    }
    index
};

/// Read a canonical padded payload. Reject whitespace, alternate symbols, misplaced
/// or missing padding, incomplete octets and nonzero unused bits.
pub fn decode(text: &str) -> Option<Vec<u8>> {
    if !text.len().is_multiple_of(4) {
        return None;
    }
    let body = text.trim_end_matches('=');
    if text.len() - body.len() > 2 {
        return None;
    }
    unpack(body, Syntax::Canonical)
}

/// Decode a sequence of independently padded Base64 groups from an Ánima document.
///
/// Skip ASCII whitespace, including tabs and form feeds. Each group contains four
/// standard symbols with up to two trailing padding characters. Unused bits in a
/// padded group are ignored. A malformed group invalidates the entire payload.
///
/// ```
/// assert_eq!(nodalia_base64::decode_padded_blocks("YQ==\nYg=="), Some(b"ab".to_vec()));
/// ```
pub fn decode_padded_blocks(text: &str) -> Option<Vec<u8>> {
    let digit = |symbol: u8| {
        let value = INDEX[usize::from(symbol)];
        (value != INVALID).then_some(value)
    };
    let mut symbols = text.bytes().filter(|ch| !ch.is_ascii_whitespace());
    let mut bytes = Vec::with_capacity((text.len() / 4 * 3).min(64 * 1024));
    while let Some(first) = symbols.next() {
        let a = digit(first)?;
        let b = digit(symbols.next()?)?;
        let third = symbols.next()?;
        let fourth = symbols.next()?;
        bytes.push((a << 2) | (b >> 4));
        if (third, fourth) == (b'=', b'=') {
            continue;
        }
        let c = digit(third)?;
        bytes.push((b << 4) | (c >> 2));
        if fourth != b'=' {
            bytes.push((c << 6) | digit(fourth)?);
        }
    }
    Some(bytes)
}

/// Read the historical command syntax used by Lámina. The two alphabets
/// may mix. Space, CR and LF are ignored, even between trailing padding characters.
/// Padding is optional and unused bits are ignored. Tabs and data after padding fail.
pub fn decode_compat(text: &str) -> Option<Vec<u8>> {
    unpack(text.trim_end_matches(['=', ' ', '\r', '\n']), Syntax::Command)
}

/// Read legacy Forja drawing and script payloads. Both alphabets are accepted.
/// Ignore spaces, CR, LF and `=` anywhere. Discard a lone final sextet, but
/// still validate every character, including the discarded one.
pub fn decode_legacy_file(text: &str) -> Option<Vec<u8>> {
    unpack(text, Syntax::LegacyFile)
}

/// Decode Celdas workbook blobs and command payloads with the standard alphabet.
/// Ignore padding anywhere and ASCII whitespace as defined by Rust. Validate
/// even the last symbol, then discard any bits that do not fill a byte. A
/// padding character never resets the stream, unlike [`decode_padded_blocks`].
///
/// ```
/// assert_eq!(nodalia_base64::decode_workbook("Y=\tWJ\x0cjZ"), Some(b"abc".to_vec()));
/// assert_eq!(nodalia_base64::decode_workbook("-_8="), None);
/// ```
pub fn decode_workbook(text: &str) -> Option<Vec<u8>> {
    unpack(text, Syntax::Workbook)
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Syntax {
    Canonical,
    Command,
    LegacyFile,
    Workbook,
}

fn unpack(body: &str, syntax: Syntax) -> Option<Vec<u8>> {
    let capacity = body.len() / 4 * 3 + 2;
    // A long workbook field can consist almost entirely of ignored characters.
    let mut bytes = Vec::with_capacity(if syntax == Syntax::Workbook { capacity.min(64 * 1024) } else { capacity });
    let mut remaining = 0;
    let mut carry = 0_u8;
    for ch in body.bytes() {
        let mut digit = INDEX[usize::from(ch)];
        if digit == INVALID {
            digit = match (syntax, ch) {
                (Syntax::Workbook, c) if c == b'=' || c.is_ascii_whitespace() => continue,
                (Syntax::LegacyFile, b'=') => continue,
                (Syntax::LegacyFile | Syntax::Command, b'-') => 62,
                (Syntax::LegacyFile | Syntax::Command, b'_') => 63,
                (Syntax::LegacyFile | Syntax::Command, b' ' | b'\r' | b'\n') => continue,
                _ => return None,
            };
        }
        // Keep only the unused low bits of the previous sextet, aligned to the left.
        if remaining == 0 {
            carry = digit << 2;
            remaining = 6;
        } else {
            remaining -= 2;
            bytes.push(carry | (digit >> remaining));
            carry = if remaining == 0 { 0 } else { digit << (8 - remaining) };
        }
    }
    match syntax {
        Syntax::Canonical if carry != 0 => None,
        Syntax::Canonical | Syntax::Command if remaining == 6 => None,
        _ => Some(bytes),
    }
}
