// SPDX-License-Identifier: MIT OR Apache-2.0
//! Byte tables, checked against independent implementations: `encoding_rs` (the WHATWG Encoding
//! Standard's single-byte indexes) and `oem_cp` (the DOS code pages).

use nodalia_codepage::*;
use oem_cp::code_table::DECODING_TABLE_CP_MAP;

const DOS: [u16; 15] = [437, 720, 737, 775, 850, 852, 855, 857, 860, 861, 863, 864, 865, 866, 869];
const WINDOWS: [u16; 10] = [874, 1250, 1251, 1252, 1253, 1254, 1255, 1256, 1257, 1258];
const OEM: [u16; 6] = [437, 737, 850, 852, 857, 866];

fn standard(label: &str, byte: u8) -> char {
    let encoding = encoding_rs::Encoding::for_label(label.as_bytes()).expect("a WHATWG label");
    encoding.decode_without_bom_handling(&[byte]).0.chars().next().expect("one char")
}

/// The Windows page's character, or U+FFFD where the page leaves the byte unassigned (the
/// Encoding Standard maps those, in 0x80..0x9F, to the C1 control of the same number).
fn expected_windows(page: u16, byte: u8) -> char {
    let c = standard(&format!("windows-{page}"), byte);
    if page != 1252 && (0x80..0xA0).contains(&byte) && c == char::from(byte) { '\u{FFFD}' } else { c }
}

#[test]
fn constants_name_the_pages() {
    assert_eq!(DOS_CODE_PAGES, DOS);
    assert_eq!(SINGLE_BYTE_CODE_PAGES, WINDOWS);
    assert_eq!(OEM_CODE_PAGES, OEM);
    assert_eq!(MULTIBYTE_CODE_PAGES, [932, 936, 949, 950]);
    assert_eq!(MAC_ROMAN_CODE_PAGE, 10000);
    assert_eq!(SYMBOL_CODE_PAGE, 42);
}

#[test]
fn windows_pages_match_the_encoding_standard() {
    for page in WINDOWS {
        for byte in 0..=255u8 {
            assert_eq!(windows_byte(page, byte), expected_windows(page, byte), "cp{page} {byte:#04x}");
        }
    }
    for byte in 0..=255u8 {
        assert_eq!(cp1252(byte), standard("windows-1252", byte), "cp1252 {byte:#04x}");
        assert_eq!(windows_byte(10000, byte), standard("macintosh", byte), "mac {byte:#04x}");
    }
}

#[test]
fn an_unknown_page_reads_as_windows_1252() {
    for page in [0, 1, 42, 437, 932, 1249, 1259, 28591, 65001, u16::MAX] {
        for byte in 0..=255u8 {
            assert_eq!(windows_byte(page, byte), cp1252(byte), "cp{page} {byte:#04x}");
        }
    }
}

#[test]
fn dos_upper_halves_leave_these_bytes_unassigned() {
    let holes = |page: u16| -> Vec<u8> {
        let table = dos_upper(page).expect("a table");
        (0x80..=255u8).filter(|&b| table[usize::from(b - 0x80)] == '\u{FFFD}').collect()
    };
    for page in DOS {
        let expected: &[u8] = match page {
            720 => &[0x80, 0x81, 0x84, 0x86, 0x8D, 0x8E, 0x8F, 0x90],
            857 => &[0xD5, 0xE7, 0xF2],
            864 => &[0x9B, 0x9C, 0x9F, 0xA6, 0xA7, 0xFF],
            869 => &[0x80, 0x81, 0x82, 0x83, 0x84, 0x85, 0x87, 0x93, 0x94],
            _ => &[],
        };
        assert_eq!(holes(page), expected, "cp{page}");
    }
}

#[test]
fn dos_upper_halves_match_oem_cp() {
    for page in DOS {
        let table = dos_upper(page).expect("a table");
        let oracle = DECODING_TABLE_CP_MAP.get(&page).expect("oem_cp has the page");
        for (i, &ours) in table.iter().enumerate() {
            let byte = 0x80 + i as u8;
            // Where a page leaves a byte unassigned, oem_cp gives nothing or the C1 control of the
            // same number; this crate gives U+FFFD.
            let theirs = oracle.decode_char_checked(byte).filter(|&c| c != char::from(byte) || !(0x80..0xA0).contains(&byte));
            assert_eq!(ours, theirs.unwrap_or('\u{FFFD}'), "cp{page} {byte:#04x}");
        }
    }
    for page in [0, 1252, 862, 874, 10000, u16::MAX] {
        assert!(dos_upper(page).is_none(), "cp{page}");
    }
}

/// The glyphs IBM PC character ROMs show for 0x01..=0x1F, then 0x7F.
const CONTROL_GLYPHS: &str = "☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼";

#[test]
fn oem_byte_shows_glyphs_for_control_bytes() {
    for page in [437, 737, 850, 852, 857, 866, 0, 720, 1252, u16::MAX] {
        assert_eq!(oem_byte(page, 0), '\0');
        for (byte, glyph) in (1u8..).zip(CONTROL_GLYPHS.chars()) {
            assert_eq!(oem_byte(page, byte), glyph, "cp{page} {byte:#04x}");
        }
        for byte in 0x20..0x7F {
            assert_eq!(oem_byte(page, byte), char::from(byte), "cp{page} {byte:#04x}");
        }
        assert_eq!(oem_byte(page, 0x7F), '⌂');
        // Only the six OEM pages have their own upper half; every other number reads as 437.
        let table = dos_upper(if OEM.contains(&page) { page } else { 437 }).expect("a table");
        for byte in 0x80..=255u8 {
            assert_eq!(oem_byte(page, byte), table[usize::from(byte - 0x80)], "cp{page} {byte:#04x}");
        }
    }
}

#[test]
fn code_page_byte_is_ascii_below_0x80_in_every_page() {
    for page in (0..=1300).chain([10000, u16::MAX]) {
        for byte in 0..0x80u8 {
            assert_eq!(code_page_byte(page, byte), char::from(byte), "cp{page} {byte:#04x}");
        }
    }
}

#[test]
fn code_page_byte_picks_the_family_from_0x80() {
    for byte in 0x80..=255u8 {
        for page in OEM {
            assert_eq!(code_page_byte(page, byte), oem_byte(page, byte), "cp{page} {byte:#04x}");
        }
        for page in WINDOWS.into_iter().chain([10000, 0, 720, 855, 9999]) {
            assert_eq!(code_page_byte(page, byte), windows_byte(page, byte), "cp{page} {byte:#04x}");
        }
        let private_use = char::from_u32(0xF000 + u32::from(byte)).expect("private use");
        assert_eq!(code_page_byte(SYMBOL_CODE_PAGE, byte), private_use);
    }
}

#[test]
fn predicates_follow_the_constant_lists() {
    for page in 0..=u16::MAX {
        let single = WINDOWS.contains(&page) || OEM.contains(&page) || page == 10000;
        let multi = [932, 936, 949, 950].contains(&page);
        assert_eq!(is_byte_code_page(page), single, "{page}");
        assert_eq!(is_multibyte_code_page(page), multi, "{page}");
        assert_eq!(is_text_code_page(page), single || multi, "{page}");
        assert_eq!(multibyte_encoding_name(page).is_some(), multi, "{page}");
    }
}

#[test]
fn multibyte_names_resolve_in_encoding_rs() {
    let cases: [(u16, &str, &[u8], &str); 4] = [
        (932, "Shift_JIS", &[0x93, 0xFA, 0x96, 0x7B], "日本"),
        (936, "GBK", &[0xD6, 0xD0, 0xCE, 0xC4], "中文"),
        (949, "EUC-KR", &[0xC7, 0xD1, 0xB1, 0xDB], "한글"),
        (950, "Big5", &[0xA4, 0xA4, 0xA4, 0xE5], "中文"),
    ];
    for (page, name, bytes, text) in cases {
        let label = multibyte_encoding_name(page).expect("multibyte");
        let encoding = encoding_rs::Encoding::for_label(label.as_bytes()).expect("a label");
        assert_eq!(encoding.name(), name);
        assert_eq!(encoding.decode_without_bom_handling(bytes).0, text);
    }
}

/// `\fcharset` values from the RTF specification (the Windows GDI charset numbers).
#[test]
fn font_charsets_map_to_code_pages() {
    let known = [
        (2, 42),
        (77, 10000),
        (128, 932),
        (129, 949),
        (134, 936),
        (136, 950),
        (161, 1253),
        (162, 1254),
        (163, 1258),
        (177, 1255),
        (178, 1256),
        (186, 1257),
        (204, 1251),
        (222, 874),
        (238, 1250),
        (254, 437),
        (255, 437),
    ];
    for charset in (-1000..=1000).chain([i32::MIN, i32::MAX]) {
        let expected = known.iter().find(|(c, _)| *c == charset).map(|(_, page)| *page);
        assert_eq!(charset_code_page(charset), expected, "{charset}");
    }
}

#[test]
fn well_known_bytes() {
    let text = |page: u16, bytes: &[u8]| bytes.iter().map(|&b| code_page_byte(page, b)).collect::<String>();
    assert_eq!(text(1251, &[0xCF, 0xF0, 0xE8, 0xE2, 0xE5, 0xF2]), "Привет");
    assert_eq!(text(1252, &[0x93, 0x80, 0x94]), "\u{201C}€\u{201D}");
    assert_eq!(text(850, &[0x9B, 0x9D]), "øØ");
    assert_eq!(text(866, &[0x8F, 0xE0, 0xA8, 0xA2, 0xA5, 0xE2]), "Привет");
    assert_eq!(text(10000, &[0x8E, 0xDB]), "é€");
}
