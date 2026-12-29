// SPDX-License-Identifier: MIT OR Apache-2.0
//! Single-byte legacy code pages (Windows, DOS/OEM, Mac Roman, the Symbol convention) and the RTF
//! charset numbers that name them.
//!
//! Every function is total: any byte and any number give an answer. Multibyte pages are only
//! named ([`multibyte_encoding_name`]); decoding them needs another crate.
//!
//! ```
//! use nodalia_codepage::{charset_code_page, code_page_byte, decode};
//!
//! assert_eq!(code_page_byte(1251, 0xCF), 'П');
//! assert_eq!(decode(charset_code_page(204).unwrap_or(1252), b"\xCF\xF0\xE8"), "При");
//! ```

pub mod dos;
pub mod text;
mod windows;

/// The DOS pages with their own upper half in [`oem_byte`].
pub const OEM_CODE_PAGES: [u16; 6] = [437, 737, 850, 852, 857, 866];
/// The DOS pages [`dos_upper`] has a table for.
pub const DOS_CODE_PAGES: [u16; 15] = [437, 720, 737, 775, 850, 852, 855, 857, 860, 861, 863, 864, 865, 866, 869];
/// The single-byte Windows pages.
pub const SINGLE_BYTE_CODE_PAGES: [u16; 10] = [874, 1250, 1251, 1252, 1253, 1254, 1255, 1256, 1257, 1258];
/// The number of the Mac Roman page.
pub const MAC_ROMAN_CODE_PAGE: u16 = 10000;
/// The number of the Symbol convention: bytes from 0x80 are in the private use area at U+F000.
pub const SYMBOL_CODE_PAGE: u16 = 42;
/// The East Asian pages, whose characters take one or two bytes.
pub const MULTIBYTE_CODE_PAGES: [u16; 4] = [932, 936, 949, 950];

/// The glyphs IBM PC character ROMs show for the bytes 0x01..=0x1F.
const CONTROL_GLYPHS: [char; 31] = [
    '☺', '☻', '♥', '♦', '♣', '♠', '•', '◘', '○', '◙', '♂', '♀', '♪', '♫', '☼', '►', '◄', '↕', '‼', '¶', '§', '▬', '↨', '↑', '↓', '→', '←', '∟', '↔',
    '▲', '▼',
];

/// The entry of an upper half for a byte of 0x80 or more.
#[inline]
fn entry(table: &[char; 128], b: u8) -> char {
    table[usize::from(b & 0x7f)]
}

/// The upper half of a Windows page or Mac Roman; 1252's for a number that is neither.
#[inline]
fn windows_upper(code_page: u16) -> &'static [char; 128] {
    match code_page {
        874 => &windows::WINDOWS874,
        1250 => &windows::WINDOWS1250,
        1251 => &windows::WINDOWS1251,
        1253 => &windows::WINDOWS1253,
        1254 => &windows::WINDOWS1254,
        1255 => &windows::WINDOWS1255,
        1256 => &windows::WINDOWS1256,
        1257 => &windows::WINDOWS1257,
        1258 => &windows::WINDOWS1258,
        MAC_ROMAN_CODE_PAGE => &windows::MAC_ROMAN,
        _ => &windows::WINDOWS1252,
    }
}

/// The upper half [`code_page_byte`] reads, for any page but Symbol.
#[inline]
fn upper(code_page: u16) -> &'static [char; 128] {
    match code_page {
        437 => &dos::DOS437,
        737 => &dos::DOS737,
        850 => &dos::DOS850,
        852 => &dos::DOS852,
        857 => &dos::DOS857,
        866 => &dos::DOS866,
        _ => windows_upper(code_page),
    }
}

/// The character of a byte in Windows-1252, as the WHATWG Encoding Standard reads it: the five
/// unassigned bytes are the C1 controls of the same number.
#[inline]
pub fn cp1252(b: u8) -> char {
    if b.is_ascii() { char::from(b) } else { entry(&windows::WINDOWS1252, b) }
}

/// The character of a byte in a Windows page or Mac Roman. An unknown page reads as 1252; a byte
/// another page leaves unassigned is U+FFFD.
#[inline]
pub fn windows_byte(code_page: u16, b: u8) -> char {
    if b.is_ascii() { char::from(b) } else { entry(windows_upper(code_page), b) }
}

/// The character a DOS screen shows for a byte: graphic characters for most control bytes, and the
/// upper half of the page if it is in [`OEM_CODE_PAGES`], otherwise of 437.
#[inline]
pub fn oem_byte(code_page: u16, b: u8) -> char {
    match b {
        0x01..=0x1f => CONTROL_GLYPHS.get(usize::from(b - 1)).copied().unwrap_or(char::from(b)),
        0x7f => '⌂',
        0x00..=0x7e => char::from(b),
        0x80.. => {
            let page = if OEM_CODE_PAGES.contains(&code_page) { code_page } else { 437 };
            entry(upper(page), b)
        }
    }
}

/// The character of a byte of text in any single-byte page: ASCII below 0x80, controls included.
#[inline]
pub fn code_page_byte(code_page: u16, b: u8) -> char {
    if b.is_ascii() {
        char::from(b)
    } else if code_page == SYMBOL_CODE_PAGE {
        char::from_u32(0xf000 + u32::from(b)).unwrap_or(char::REPLACEMENT_CHARACTER)
    } else {
        entry(upper(code_page), b)
    }
}

/// Decodes a whole slice as [`code_page_byte`] does each byte, copying runs of ASCII at once.
pub fn decode(code_page: u16, bytes: &[u8]) -> String {
    let mut out = String::new();
    decode_into(code_page, bytes, &mut out);
    out
}

/// [`decode`], appending to `out`.
pub fn decode_into(code_page: u16, bytes: &[u8], out: &mut String) {
    append(code_page, bytes, out, false);
}

fn append(code_page: u16, bytes: &[u8], out: &mut String, keep_c1: bool) {
    let table = (code_page != SYMBOL_CODE_PAGE).then(|| upper(code_page));
    out.reserve(bytes.len());
    let push_each = |part: &[u8], out: &mut String| match table {
        Some(table) => {
            for &b in part {
                let c = if b.is_ascii() { char::from(b) } else { entry(table, b) };
                // Web text assigns C1 controls to unused positions below 0xA0.
                // Document pages keep the original mapping for those bytes.
                out.push(if keep_c1 && b < 0xa0 && c == char::REPLACEMENT_CHARACTER { char::from(b) } else { c });
            }
        }
        None => part.iter().for_each(|&b| out.push(code_page_byte(SYMBOL_CODE_PAGE, b))),
    };
    // ASCII is UTF-8, so this never takes the fallback.
    let ascii = |part| std::str::from_utf8(part).unwrap_or_default();

    // Eight bytes at a time: words of pure ASCII are gathered and copied together.
    let (words, tail) = bytes.as_chunks::<8>();
    let mut copied = 0;
    for (i, word) in words.iter().enumerate() {
        if u64::from_ne_bytes(*word) & 0x8080_8080_8080_8080 != 0 {
            out.push_str(ascii(bytes.get(copied..i * 8).unwrap_or_default()));
            push_each(word, out);
            copied = i * 8 + 8;
        }
    }
    out.push_str(ascii(bytes.get(copied..words.len() * 8).unwrap_or_default()));
    push_each(tail, out);
}

/// The upper half of a DOS page: the characters of bytes 0x80..=0xFF.
pub fn dos_upper(code_page: u16) -> Option<&'static [char; 128]> {
    Some(match code_page {
        437 => &dos::DOS437,
        720 => &dos::DOS720,
        737 => &dos::DOS737,
        775 => &dos::DOS775,
        850 => &dos::DOS850,
        852 => &dos::DOS852,
        855 => &dos::DOS855,
        857 => &dos::DOS857,
        860 => &dos::DOS860,
        861 => &dos::DOS861,
        863 => &dos::DOS863,
        864 => &dos::DOS864,
        865 => &dos::DOS865,
        866 => &dos::DOS866,
        869 => &dos::DOS869,
        _ => return None,
    })
}

/// Whether the page is one of the single-byte Windows pages, an OEM page or Mac Roman.
pub fn is_byte_code_page(code_page: u16) -> bool {
    code_page == MAC_ROMAN_CODE_PAGE || SINGLE_BYTE_CODE_PAGES.contains(&code_page) || OEM_CODE_PAGES.contains(&code_page)
}

/// Whether the page is one of [`MULTIBYTE_CODE_PAGES`].
pub fn is_multibyte_code_page(code_page: u16) -> bool {
    MULTIBYTE_CODE_PAGES.contains(&code_page)
}

/// Whether the page is a byte page or a multibyte page.
pub fn is_text_code_page(code_page: u16) -> bool {
    is_byte_code_page(code_page) || is_multibyte_code_page(code_page)
}

/// The WHATWG label of a multibyte page.
pub fn multibyte_encoding_name(code_page: u16) -> Option<&'static str> {
    match code_page {
        932 => Some("shift_jis"),
        936 => Some("gbk"),
        949 => Some("euc-kr"),
        950 => Some("big5"),
        _ => None,
    }
}

/// The code page of a Windows GDI charset number (RTF `\fcharset`). 0 and 1 name none.
pub fn charset_code_page(charset: i32) -> Option<u16> {
    Some(match charset {
        2 => SYMBOL_CODE_PAGE,
        77 => MAC_ROMAN_CODE_PAGE,
        128 => 932,
        129 => 949,
        134 => 936,
        136 => 950,
        161 => 1253,
        162 => 1254,
        163 => 1258,
        177 => 1255,
        178 => 1256,
        186 => 1257,
        204 => 1251,
        222 => 874,
        238 => 1250,
        254 | 255 => 437,
        _ => return None,
    })
}
