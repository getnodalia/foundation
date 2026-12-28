use std::borrow::Cow;

/// UTF-8 input can be parsed in place. A byte order mark takes priority
/// over guessing. Keep a replacement for an incomplete final UTF-16 unit.
pub fn decode(bytes: &[u8]) -> Cow<'_, str> {
    match bytes {
        [0xef, 0xbb, 0xbf, rest @ ..] => String::from_utf8_lossy(rest),
        [0xfe, 0xff, rest @ ..] => Cow::Owned(utf16(rest, u16::from_be_bytes)),
        [0xff, 0xfe, rest @ ..] => Cow::Owned(utf16(rest, u16::from_le_bytes)),
        _ => match str::from_utf8(bytes) {
            Ok(text) => Cow::Borrowed(text),
            Err(_) => Cow::Owned(nodalia_codepage::decode(legacy_page(bytes), bytes)),
        },
    }
}

/// Owned text for callers that keep the decoded file.
pub fn decode_text(bytes: &[u8]) -> String {
    decode(bytes).into_owned()
}

fn utf16(bytes: &[u8], unit: fn([u8; 2]) -> u16) -> String {
    let (pairs, rest) = bytes.as_chunks::<2>();
    let units = pairs.iter().copied().map(unit);
    let mut out: String = char::decode_utf16(units).map(|r| r.unwrap_or(char::REPLACEMENT_CHARACTER)).collect();
    if !rest.is_empty() {
        out.push(char::REPLACEMENT_CHARACTER);
    }
    out
}

// Score whole words, not individual accented letters. One long word or
// multiple short words provide evidence. A Latin letter inside a candidate
// (or a leading combining mark) rules it out. The fallback stays Western.
fn legacy_page(bytes: &[u8]) -> u16 {
    let mut letters = 0;
    for word in bytes.split(|&b| b.is_ascii() && !b.is_ascii_alphabetic()) {
        if word.len() < 2 || word.is_ascii() {
            continue;
        }
        let mut count = 0;
        for &b in word {
            match nodalia_codepage::windows_byte(1256, b) {
                '\u{0621}'..='\u{063a}' | '\u{0641}'..='\u{064a}' | '\u{0671}'..='\u{06d3}' => count += 1,
                '\u{0640}' | '\u{064b}'..='\u{0652}' | '\u{200c}'..='\u{200f}' if count > 0 => {}
                '\u{060c}' | '\u{061b}' | '\u{061f}' => {}
                _ => {
                    count = 0;
                    break;
                }
            }
        }
        if count >= 2 {
            letters += count;
            if letters >= 4 {
                return 1256;
            }
        }
    }
    1252
}
