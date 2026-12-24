// SPDX-License-Identifier: MIT OR Apache-2.0
//! Escaping looks at eight bytes at a time; every character must still be treated the same at
//! every position.

use nodalia_xml::{esc, esc_attr, is_xml_char};

fn slow(s: &str, attr: bool) -> String {
    let mut out = String::new();
    for c in s.chars().filter(|&c| is_xml_char(c)) {
        match c {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '\r' => out.push_str("&#13;"),
            '"' if attr => out.push_str("&quot;"),
            '\t' if attr => out.push_str("&#9;"),
            '\n' if attr => out.push_str("&#10;"),
            c => out.push(c),
        }
    }
    out
}

#[test]
fn every_character_at_every_position() {
    let chars = (0..0x300).chain([0x20ac, 0xf000, 0xfffd, 0xfffe, 0xffff, 0x10000, 0x1f600]).filter_map(char::from_u32);
    for c in chars {
        for before in 0..10 {
            let s = format!("{}{c}{c}<{}", "a".repeat(before), "\u{ff01}".repeat(3));
            assert_eq!(esc(&s), slow(&s, false), "{c:?} at {before}");
            assert_eq!(esc_attr(&s), slow(&s, true), "{c:?} at {before}");
        }
    }
}
