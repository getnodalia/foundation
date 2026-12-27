// SPDX-License-Identifier: MIT OR Apache-2.0
//! Base64 for embedded images, file data and font manifests.
//!
//! Use [`decode`] for new formats. Only the file and command protocols that already
//! accept a wider alphabet should call [`decode_compat`]. Neither parses a data URL.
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
    unpack(body, false)
}

/// Read the historical command syntax used by Forja and Lámina. The two alphabets
/// may mix. Space, CR and LF are ignored, even between trailing padding characters.
/// Padding is optional and unused bits are ignored. Tabs and data after padding fail.
pub fn decode_compat(text: &str) -> Option<Vec<u8>> {
    unpack(text.trim_end_matches(['=', ' ', '\r', '\n']), true)
}

fn unpack(body: &str, compat: bool) -> Option<Vec<u8>> {
    let mut bytes = Vec::with_capacity(body.len() / 4 * 3 + 2);
    let mut remaining = 0;
    let mut carry = 0_u8;
    for ch in body.bytes() {
        let mut digit = INDEX[usize::from(ch)];
        if digit == INVALID {
            if !compat {
                return None;
            }
            digit = match ch {
                b'-' => 62,
                b'_' => 63,
                b' ' | b'\r' | b'\n' => continue,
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
    (remaining != 6 && (compat || carry == 0)).then_some(bytes)
}
