// SPDX-License-Identifier: MIT OR Apache-2.0

use std::borrow::Cow;

/// The document as UTF-8 without a byte order mark. UTF-16 is converted when it has a byte order
/// mark or starts with two ASCII characters; anything else is returned as it is.
pub fn to_utf8(bytes: &[u8]) -> Cow<'_, [u8]> {
    match bytes {
        [0xef, 0xbb, 0xbf, rest @ ..] => Cow::Borrowed(rest),
        [0xff, 0xfe, rest @ ..] => Cow::Owned(utf16(rest, u16::from_le_bytes)),
        [0xfe, 0xff, rest @ ..] => Cow::Owned(utf16(rest, u16::from_be_bytes)),
        [a, 0, b, 0, ..] if *a != 0 && *b != 0 => Cow::Owned(utf16(bytes, u16::from_le_bytes)),
        [0, a, 0, b, ..] if *a != 0 && *b != 0 => Cow::Owned(utf16(bytes, u16::from_be_bytes)),
        _ => Cow::Borrowed(bytes),
    }
}

/// Unpaired surrogates become U+FFFD; a trailing odd byte is dropped.
fn utf16(bytes: &[u8], unit: fn([u8; 2]) -> u16) -> Vec<u8> {
    let (pairs, _) = bytes.as_chunks::<2>();
    let mut out = Vec::with_capacity(pairs.len() + pairs.len() / 2);
    let mut i = 0;
    while let Some(pair) = pairs.get(i) {
        // Runs of ASCII, eight units at a time, are most of any real document.
        if let Some(chunk) = pairs.get(i..i + 8) {
            let mut ascii = [0u8; 8];
            let mut high = 0u16;
            for (slot, pair) in ascii.iter_mut().zip(chunk) {
                let u = unit(*pair);
                high |= u;
                *slot = u as u8;
            }
            if high < 0x80 {
                out.extend_from_slice(&ascii);
                i += 8;
                continue;
            }
        }
        let u = unit(*pair);
        i += 1;
        match u {
            0..0x80 => out.push(u as u8),
            0x80..0x800 => out.extend_from_slice(&[0xc0 | (u >> 6) as u8, 0x80 | (u & 0x3f) as u8]),
            _ => {
                let c = match u {
                    0xd800..0xdc00 => match pairs.get(i).map(|p| unit(*p)) {
                        Some(low @ 0xdc00..0xe000) => {
                            i += 1;
                            char::from_u32(0x1_0000 + ((u32::from(u) - 0xd800) << 10) + (u32::from(low) - 0xdc00))
                        }
                        _ => None,
                    },
                    _ => char::from_u32(u32::from(u)),
                };
                out.extend_from_slice(c.unwrap_or(char::REPLACEMENT_CHARACTER).encode_utf8(&mut [0; 4]).as_bytes());
            }
        }
    }
    out
}
