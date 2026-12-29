//! Bytes that don't say what they are: is this text at all, and in which encoding?
//!
//! [`crate::charset::decode`] reads bytes whose character set is named. This module reads the
//! ones that name none: a `.txt` file, a file with an unknown extension, a page with no
//! `charset`. Needs the `detect` feature (the `chardetng` detector).

use encoding_rs::Encoding;

/// Most bytes looked at to guess a legacy encoding.
pub const SNIFF_BYTES: usize = 1 << 20;

pub use nodalia_codepage::text::{IS_TEXT_BYTES, is_text};

/// Read marked Unicode, unmarked UTF-16 or UTF-8 before asking the legacy detector.
pub fn decode(bytes: &[u8]) -> String {
    nodalia_codepage::text::unicode(bytes).unwrap_or_else(|| legacy(bytes))
}

/// Read a named text file. Validate the label even if the bytes start with a BOM.
/// The mark takes priority over a recognized label, exactly once.
pub fn decode_as(bytes: &[u8], label: &str) -> Option<String> {
    let named = Encoding::for_label(label.trim().as_bytes())?;
    let (enc, start) = Encoding::for_bom(bytes).unwrap_or((named, 0));
    Some(text_body(enc, bytes.get(start..)?))
}

fn text_body(enc: &'static Encoding, bytes: &[u8]) -> String {
    nodalia_codepage::text::decode_canonical(enc.name(), bytes).unwrap_or_else(|| enc.decode_without_bom_handling(bytes).0.into_owned())
}

/// The name of the legacy encoding bytes that aren't UTF-8 look like (`chardetng`, the
/// detector Firefox uses for unlabelled pages), as the WHATWG Encoding Standard names it:
/// `GBK` or `gb18030`, `Big5`, `Shift_JIS` or `EUC-JP`, `EUC-KR`, or a single-byte Windows or ISO
/// set; `windows-1252` when nothing fits better. The first [`SNIFF_BYTES`] are looked at.
pub fn legacy_label(b: &[u8]) -> &'static str {
    guess(b).name()
}

fn guess(b: &[u8]) -> &'static Encoding {
    let mut det = chardetng::EncodingDetector::new(chardetng::Iso2022JpDetection::Deny);
    det.feed(b.get(..SNIFF_BYTES).unwrap_or(b), b.len() <= SNIFF_BYTES);
    det.guess(None, chardetng::Utf8Detection::Deny)
}

/// Bytes that aren't UTF-8, read in the legacy encoding they look like ([`legacy_label`]).
/// What the encoding has no character for is U+FFFD.
pub fn legacy(b: &[u8]) -> String {
    text_body(guess(b), b)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn text_is_told_from_binary() {
        assert!(is_text(b""));
        assert!(is_text(b"#EXTM3U\r\n#EXTINF:123,Artist - Title\r\nC:\\Music\\song.mp3\r\n"));
        assert!(is_text("#EXTM3U\n#EXTINF:-1,Мелодия — ünïcødé\nhttp://x/y.mp3\n".as_bytes()));
        assert!(is_text(&[0x23, 0x45, 0x58, 0x54, 0xE9, 0x0D, 0x0A, 0x1A])); // Windows-1252, DOS ^Z
        assert!(is_text(&[0xEF, 0xBB, 0xBF, b'a']));
        let u16le: Vec<u8> = "#EXTM3U\r\n".encode_utf16().flat_map(|u| u.to_le_bytes()).collect();
        assert!(is_text(&u16le));
        assert!(!is_text(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"));
        assert!(!is_text(b"PK\x03\x04\x14\0\x06\0"));
        assert!(!is_text(b"%PDF-1.7\n%\xE2\xE3\xCF\xD3\n"));
        assert!(!is_text(&[0x7F, b'E', b'L', b'F', 2, 1, 1, 3, 4, 5, 6, 7, 8]));
        // Odd-length bytes with zeros mixed in: binary, not UTF-16.
        assert!(!is_text(&[1, 0, 2, 0, 3]));
    }

    #[test]
    fn only_the_head_decides_whether_it_is_text() {
        let mut late = vec![b'a'; IS_TEXT_BYTES];
        late.extend_from_slice(&[0; 4096]);
        assert!(is_text(&late));
        let mut early = vec![0u8; 4096];
        early.extend_from_slice(&vec![b'a'; IS_TEXT_BYTES]);
        assert!(!is_text(&early));
    }

    #[test]
    fn marked_and_unmarked_unicode() {
        assert_eq!(decode(b"\xEF\xBB\xBFh\xC3\xA9"), "hé");
        let mut u16le = vec![0xFF, 0xFE];
        u16le.extend("héllo".encode_utf16().flat_map(|u| u.to_le_bytes()));
        assert_eq!(decode(&u16le), "héllo");
        let mut u16be = vec![0xFE, 0xFF];
        u16be.extend("héllo".encode_utf16().flat_map(|u| u.to_be_bytes()));
        assert_eq!(decode(&u16be), "héllo");
        // No BOM: told by the zero bytes. An odd byte at the end is dropped.
        let raw: Vec<u8> = "hello world".encode_utf16().flat_map(|u| u.to_be_bytes()).collect();
        assert_eq!(decode(&raw), "hello world");
        let raw: Vec<u8> = "hello world".encode_utf16().flat_map(|u| u.to_le_bytes()).collect();
        assert_eq!(decode(&raw), "hello world");
        assert_eq!(decode(b"\xFF\xFEh\0i\0!"), "hi");
        assert_eq!(decode("naïve €".as_bytes()), "naïve €");
        assert_eq!(decode(b""), "");
    }

    #[test]
    fn legacy_bytes_are_read_in_the_encoding_they_look_like() {
        assert_eq!(decode(&[0x63, 0x61, 0x66, 0xE9, 0x80]), "café€");
        assert_eq!(legacy_label(&[0x63, 0x61, 0x66, 0xE9, 0x80]), "windows-1252");
        let (gbk, _, _) = encoding_rs::GBK.encode("这是一个用简体中文写的文本文件，用来测试编码检测。");
        assert_eq!(legacy_label(&gbk), "GBK");
        assert_eq!(decode(&gbk), "这是一个用简体中文写的文本文件，用来测试编码检测。");
        let (sjis, _, _) = encoding_rs::SHIFT_JIS.encode("これは日本語で書かれたテキストファイルです。エンコーディングの検出をテストします。");
        assert_eq!(decode(&sjis), "これは日本語で書かれたテキストファイルです。エンコーディングの検出をテストします。");
        let (cyr, _, _) = encoding_rs::WINDOWS_1251.encode("Это текстовый файл на русском языке для проверки определения кодировки.");
        assert_eq!(decode(&cyr), "Это текстовый файл на русском языке для проверки определения кодировки.");
    }

    #[test]
    fn only_the_head_is_sniffed_and_all_of_it_is_decoded() {
        // Past the sniffed megabyte the bytes are still decoded, whatever they are.
        let mut b = vec![b'a'; SNIFF_BYTES];
        b.extend_from_slice(&[0xE9; 3]);
        let text = legacy(&b);
        assert_eq!(text.chars().count(), SNIFF_BYTES + 3);
        assert!(text.ends_with("ééé"));
    }

    proptest::proptest! {
        #[test]
        fn any_bytes_decode_without_panicking(bytes in proptest::collection::vec(proptest::prelude::any::<u8>(), 0..600)) {
            let _ = (is_text(&bytes), decode(&bytes), legacy(&bytes), legacy_label(&bytes));
        }
    }
}
