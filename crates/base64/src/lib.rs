// SPDX-License-Identifier: MIT OR Apache-2.0
//! Base64 for embedded images, file data and font manifests.
//!
//! Use [`decode`] or [`decode_bounded`] for new formats and [`decode_wrapped`] for clipboard data.
//! Existing commands use [`decode_compat`] or, where
//! padding can occur inside the payload, [`decode_legacy_file`]. Ánima documents store
//! independently padded groups. Read these with [`decode_padded_blocks`]. For Celdas
//! use [`decode_workbook`]. Strip data URLs at the caller.
//!
//! ```
//! let mut uri = String::from("data:image/png;base64,");
//! nodalia_base64::append(&mut uri, b"\x89PNG");
//! assert_eq!(uri, "data:image/png;base64,iVBORw==");
//! ```

pub mod inline;

const SYMBOLS: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
const URL_SYMBOLS: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";

// Two adjacent symbols for each possible 12-bit half of a complete triple.
static PAIRS: [[u8; 2]; 4096] = {
    let mut pairs = [[0; 2]; 4096];
    let mut i = 0;
    while i < pairs.len() {
        pairs[i] = [SYMBOLS[i >> 6], SYMBOLS[i & 63]];
        i += 1;
    }
    pairs
};

/// Standard RFC 4648 alphabet with padding, on one line.
pub fn encode(data: &[u8]) -> String {
    if data.len() >= 48 {
        let (triples, tail) = data.as_chunks::<3>();
        let mut blocks = Vec::with_capacity(data.len().div_ceil(3));
        for &[a, b, c] in triples {
            let [x, y] = PAIRS[usize::from(u16::from_be_bytes([a, b]) >> 4)];
            let [z, w] = PAIRS[usize::from(u16::from_be_bytes([b, c]) & 4095)];
            blocks.push([x, y, z, w]);
        }
        // Reuse the allocation, including space for the last padded group.
        if let Ok(mut text) = String::from_utf8(blocks.into_flattened()) {
            append(&mut text, tail);
            return text;
        }
    }
    let mut text = String::new();
    append(&mut text, data);
    text
}

/// URL-safe Base64 without padding, as used in invitation links.
///
/// ```
/// assert_eq!(nodalia_base64::encode_url_no_pad(&[251, 255]), "-_8");
/// ```
pub fn encode_url_no_pad(data: &[u8]) -> String {
    let mut text = String::new();
    encode_into::<true>(&mut text, data);
    text
}

/// Format canonical Base64 in chunks for streaming writers. For example, a
/// Serde adapter can pass this value to `Serializer::collect_str`. The destination
/// may buffer output, but the encoder uses at most 1 KiB of scratch text.
///
/// ```
/// assert_eq!(format!("{}", nodalia_base64::display(b"file")), "ZmlsZQ==");
/// ```
pub fn display(data: &[u8]) -> impl std::fmt::Display + '_ {
    struct Encoded<'a>(&'a [u8]);

    impl std::fmt::Display for Encoded<'_> {
        fn fmt(&self, out: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
            // Complete triples at each boundary. Only the last chunk can add padding.
            const CHUNK: usize = 3 * 256;
            let mut buffer = String::with_capacity(self.0.len().min(CHUNK).div_ceil(3) * 4);
            for block in self.0.chunks(CHUNK) {
                buffer.clear();
                append(&mut buffer, block);
                out.write_str(&buffer)?;
            }
            Ok(())
        }
    }

    Encoded(data)
}

/// Append a complete padded payload without allocating a separate encoded string.
pub fn append(text: &mut String, data: &[u8]) {
    encode_into::<false>(text, data);
}

fn encode_into<const URL: bool>(text: &mut String, data: &[u8]) {
    let alphabet = if URL { URL_SYMBOLS } else { SYMBOLS };
    text.reserve(data.len().div_ceil(3) * 4);
    let symbol = |n: u8| char::from(alphabet[usize::from(n & 63)]);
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
        if !rest.is_empty() {
            text.push(symbol(b << 2));
        } else if !URL {
            text.push('=');
        }
        if !URL {
            text.push('=');
        }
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
    decode_bounded(text, usize::MAX)
}

/// Read canonical, padded Base64 with the same syntax as [`decode`]. Reject payloads
/// over `limit` decoded bytes before allocating the output, accounting for padding.
///
/// ```
/// assert_eq!(nodalia_base64::decode_bounded("YWI=", 2), Some(b"ab".to_vec()));
/// assert_eq!(nodalia_base64::decode_bounded("YWJj", 2), None);
/// assert_eq!(nodalia_base64::decode_bounded("YWI", 2), None);
/// ```
pub fn decode_bounded(text: &str, limit: usize) -> Option<Vec<u8>> {
    decode_groups::<false>(text, limit)
}

/// Read standard Base64 with optional line breaks and padding, up to `limit` bytes.
/// Ignore ASCII whitespace, even inside a group. Padding must be complete or
/// entirely absent. Reject unused bits and alternate alphabets just as [`decode`]
/// does. Check the exact output length before allocating. Never copy the input.
///
/// ```
/// assert_eq!(nodalia_base64::decode_wrapped("Y W\nI", 2), Some(b"ab".to_vec()));
/// assert_eq!(nodalia_base64::decode_wrapped("YWI=", 1), None);
/// ```
pub fn decode_wrapped(text: &str, limit: usize) -> Option<Vec<u8>> {
    decode_groups::<true>(text, limit)
}

fn decode_groups<const WRAPPED: bool>(text: &str, limit: usize) -> Option<Vec<u8>> {
    let max = limit.div_ceil(3).saturating_mul(4);
    let (symbols, padding) = if WRAPPED {
        let visible = text.bytes().filter(|b| !b.is_ascii_whitespace());
        let count = if text.len() <= max { visible.clone().count() } else { visible.clone().take(max.saturating_add(1)).count() };
        if count > max {
            return None;
        }
        let padding = visible.rev().take(3).take_while(|b| *b == b'=').count();
        (count, padding)
    } else {
        if text.len() > max {
            return None;
        }
        (text.len(), text.bytes().rev().take(3).take_while(|b| *b == b'=').count())
    };
    if padding > 2 || (!WRAPPED || padding != 0) && !symbols.is_multiple_of(4) {
        return None;
    }
    let digits = symbols - padding;
    let tail = digits % 4;
    let length = digits / 4 * 3 + tail.saturating_sub(1);
    if tail == 1 || length > limit {
        return None;
    }
    let mut out = Vec::new();
    out.try_reserve_exact(length).ok()?;
    let mut input = text.as_bytes();
    let mut groups = digits / 4;
    if !WRAPPED {
        // Decode adjacent groups together. Keep the final padded group for the
        // unused-bit checks below, even when the input ends on an 8-byte boundary.
        for _ in 0..groups / 2 {
            let (pair, rest) = input.split_first_chunk::<8>()?;
            let [a, b, c, d, e, f, g, h] = pair.map(|ch| INDEX[usize::from(ch)]);
            if a | b | c | d | e | f | g | h == INVALID {
                return None;
            }
            let [p, q, r] = triple(a, b, c, d);
            let [s, t, u] = triple(e, f, g, h);
            out.extend_from_slice(&[p, q, r, s, t, u]);
            input = rest;
        }
        groups %= 2;
    }
    for _ in 0..groups {
        let (&[a, b, c, d], rest) = input.split_first_chunk::<4>()?;
        let [a, b, c, d] = [a, b, c, d].map(|ch| INDEX[usize::from(ch)]);
        if a | b | c | d == INVALID {
            if !WRAPPED {
                return None;
            }
            // Only a group split by whitespace needs a byte-by-byte read.
            let [a, b, c, d] = [digit::<true>(&mut input)?, digit::<true>(&mut input)?, digit::<true>(&mut input)?, digit::<true>(&mut input)?];
            out.extend_from_slice(&triple(a, b, c, d));
        } else {
            input = rest;
            out.extend_from_slice(&triple(a, b, c, d));
        }
    }
    if tail != 0 {
        let a = digit::<WRAPPED>(&mut input)?;
        let b = digit::<WRAPPED>(&mut input)?;
        out.push((a << 2) | (b >> 4));
        if tail == 3 {
            let c = digit::<WRAPPED>(&mut input)?;
            if c & 3 != 0 {
                return None;
            }
            out.push((b << 4) | (c >> 2));
        } else if b & 15 != 0 {
            return None;
        }
    }
    Some(out)
}

fn triple(a: u8, b: u8, c: u8, d: u8) -> [u8; 3] {
    [(a << 2) | (b >> 4), (b << 4) | (c >> 2), (c << 6) | d]
}

fn digit<const WRAPPED: bool>(input: &mut &[u8]) -> Option<u8> {
    loop {
        let (&ch, rest) = input.split_first()?;
        *input = rest;
        if !WRAPPED || !ch.is_ascii_whitespace() {
            let value = INDEX[usize::from(ch)];
            return (value != INVALID).then_some(value);
        }
    }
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

/// Read embedded Lottie images. Accept both alphabets and ignore ASCII
/// whitespace and padding anywhere, but reject a dangling six-bit group.
///
/// ```
/// assert_eq!(nodalia_base64::decode_lottie("-=\t/8_"), Some(vec![251, 255, 63]));
/// assert_eq!(nodalia_base64::decode_lottie("a=b==\n"), Some(vec![105]));
/// assert_eq!(nodalia_base64::decode_lottie("YQ==!"), None);
/// assert_eq!(nodalia_base64::decode_lottie("YWJjZ"), None);
/// ```
pub fn decode_lottie(text: &str) -> Option<Vec<u8>> {
    unpack(text, Syntax::Lottie)
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Syntax {
    Lottie,
    Command,
    LegacyFile,
    Workbook,
}

fn unpack(body: &str, syntax: Syntax) -> Option<Vec<u8>> {
    let capacity = body.len() / 4 * 3 + 2;
    // A long workbook field can consist almost entirely of ignored characters.
    let mut bytes = Vec::with_capacity(if matches!(syntax, Syntax::Workbook | Syntax::Lottie) { capacity.min(64 * 1024) } else { capacity });
    let mut remaining = 0;
    let mut carry = 0_u8;
    for ch in body.bytes() {
        let mut digit = INDEX[usize::from(ch)];
        if digit == INVALID {
            digit = match (syntax, ch) {
                (Syntax::Workbook | Syntax::Lottie, c) if c == b'=' || c.is_ascii_whitespace() => continue,
                (Syntax::LegacyFile, b'=') => continue,
                (Syntax::LegacyFile | Syntax::Command | Syntax::Lottie, b'-') => 62,
                (Syntax::LegacyFile | Syntax::Command | Syntax::Lottie, b'_') => 63,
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
        Syntax::Command | Syntax::Lottie if remaining == 6 => None,
        _ => Some(bytes),
    }
}
