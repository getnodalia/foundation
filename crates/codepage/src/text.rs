//! Plain-text imports. Keep document code pages distinct from their web equivalents.

/// Maximum prefix examined by [is_text].
pub const IS_TEXT_BYTES: usize = 64 * 1024;

/// Decode canonical, case-sensitive WHATWG names. The caller resolves aliases
/// and strips any byte-order mark first. Other encodings and odd-length named
/// UTF-16 inputs are left to the caller's fallback.
pub fn decode_canonical(name: &str, data: &[u8]) -> Option<String> {
    let page = match name {
        "UTF-8" => return Some(String::from_utf8_lossy(data).into_owned()),
        "UTF-16LE" | "UTF-16BE" if data.len().is_multiple_of(2) => return Some(utf16(data, name == "UTF-16LE")),
        "macintosh" => super::MAC_ROMAN_CODE_PAGE,
        "IBM866" => 866,
        "windows-874" => 874,
        "windows-1250" => 1250,
        "windows-1251" => 1251,
        "windows-1252" => 1252,
        "windows-1253" => 1253,
        "windows-1254" => 1254,
        "windows-1255" => 1255,
        "windows-1256" => 1256,
        "windows-1257" => 1257,
        "windows-1258" => 1258,
        _ => return None,
    };
    let mut result = String::new();
    super::append(page, data, &mut result, true);
    Some(result)
}

fn unit(pair: [u8; 2], little: bool) -> u16 {
    if little { u16::from_le_bytes(pair) } else { u16::from_be_bytes(pair) }
}

// Iterate complete code units directly. Unlabelled imports historically ignore a dangling byte.
fn utf16(data: &[u8], little: bool) -> String {
    let pairs = data.as_chunks::<2>().0;
    let mut text = String::with_capacity(pairs.len());
    for scalar in char::decode_utf16(pairs.iter().map(|&pair| unit(pair, little))) {
        text.push(scalar.unwrap_or(char::REPLACEMENT_CHARACTER));
    }
    text
}

// Infer byte order only from a strong zero-byte bias in the first 256 code units.
fn little_endian(data: &[u8]) -> Option<bool> {
    let (pairs, extra) = data.as_chunks::<2>();
    if !extra.is_empty() || pairs.len() < 2 {
        return None;
    }
    let n = pairs.len().min(256);
    let mut zeros = [0usize; 2];
    for &[a, b] in pairs.iter().take(n) {
        zeros[0] += usize::from(a == 0);
        zeros[1] += usize::from(b == 0);
    }
    let predominant = usize::from(zeros[1] > zeros[0]);
    (zeros[predominant] * 5 >= n * 2 && zeros[1 - predominant] * 10 < n).then_some(predominant == 1)
}

/// Read an unlabelled document as marked Unicode, likely UTF-16 or valid UTF-8.
/// A legacy detector is only needed when this returns `None`.
pub fn unicode(data: &[u8]) -> Option<String> {
    match data {
        [0xff, 0xfe, rest @ ..] => Some(utf16(rest, true)),
        [0xfe, 0xff, rest @ ..] => Some(utf16(rest, false)),
        [0xef, 0xbb, 0xbf, rest @ ..] => Some(String::from_utf8_lossy(rest).into_owned()),
        _ => match little_endian(data) {
            Some(le) => Some(utf16(data, le)),
            None => std::str::from_utf8(data).ok().map(str::to_owned),
        },
    }
}

fn control(value: u16) -> bool {
    matches!(value, 0..=8 | 11 | 14..=25 | 28..=31 | 127)
}

/// Recognize unknown text files with at most one unusual control per hundred units.
/// Accept a Unicode signature, reject a PDF signature and refuse embedded zero
/// bytes in an unmarked byte stream unless the sample looks like UTF-16.
pub fn is_text(data: &[u8]) -> bool {
    match data {
        [0xff, 0xfe, ..] | [0xfe, 0xff, ..] | [0xef, 0xbb, 0xbf, ..] => return true,
        _ if data.starts_with(b"%PDF-") => return false,
        _ => {}
    }
    let sample = &data[..data.len().min(IS_TEXT_BYTES)];
    if let Some(le) = little_endian(sample) {
        let pairs = sample.as_chunks::<2>().0;
        return pairs.iter().filter(|&&p| control(unit(p, le))).count() <= pairs.len() / 100;
    }
    let mut remaining = sample.len() / 100;
    for &byte in sample {
        if byte == 0 {
            return false;
        }
        if control(u16::from(byte)) {
            if remaining == 0 {
                return false;
            }
            remaining -= 1;
        }
    }
    true
}

#[cfg(test)]
mod tests {
    use super::{IS_TEXT_BYTES, decode_canonical, is_text, unicode};

    #[test]
    fn text_keeps_c1_without_changing_office_characters() {
        assert_eq!(super::super::decode(1251, &[0x98]), "�");
        assert_eq!(decode_canonical("windows-1251", &[0x98, 0xcf]).as_deref(), Some("\u{98}П"));
        assert_eq!(decode_canonical("windows-1252", &[0x80]).as_deref(), Some("€"));
        assert_eq!(decode_canonical("IBM866", &[1, 0x80]).as_deref(), Some("\x01А"));
        assert!(decode_canonical("Shift_JIS", b"").is_none());
    }

    #[test]
    fn unicode_signatures_and_surrogates() {
        for little in [true, false] {
            let bytes: Vec<_> = "Text 🚀".encode_utf16().flat_map(|u| if little { u.to_le_bytes() } else { u.to_be_bytes() }).collect();
            assert_eq!(unicode(&bytes).as_deref(), Some("Text 🚀"));
            assert!(is_text(&bytes));
        }
        assert_eq!(unicode(&[0xfe, 0xff, 0xd8, 0, 0, 65, 1]).as_deref(), Some("�A"));
        assert_eq!(unicode(b"\xef\xbb\xbf\xff").as_deref(), Some("�"));
        assert!(unicode(b"caf\xe9").is_none());
        assert!(decode_canonical("UTF-16BE", &[0]).is_none());
    }

    #[test]
    fn text_boundaries() {
        let mut bytes = vec![b'a'; IS_TEXT_BYTES + 1];
        bytes[IS_TEXT_BYTES] = 0;
        assert!(is_text(&bytes));
        bytes[0] = 1;
        assert!(is_text(&bytes[..100]));
        assert!(!is_text(&bytes[..99]));
        assert!(!is_text(b"%PDF-1.6"));
        assert!(is_text(b"\t\n\x0c\r\x1a\x1b"));
        assert!(!is_text(b"hello\0world"));
        assert!(is_text(b""));
    }
}
