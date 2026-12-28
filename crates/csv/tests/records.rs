//! Delimited text ownership, parser bounds and export compatibility.

use nodalia_csv::{decode, decode_text, field_len, parse_records, push_field, records, sniff_delimiter, visit_rows};
use std::borrow::Cow;

#[test]
fn borrow_plain_and_quoted_cells_and_stop_before_the_tail() {
    let source = "café,\"β,γ\",\"he\"\"llo\",,\r\nignored";
    let mut calls = 0;
    visit_rows(source, ',', '"', 20, |row| {
        calls += 1;
        assert!(matches!(row[0], Cow::Borrowed("café")));
        assert!(matches!(row[1], Cow::Borrowed("β,γ")));
        assert!(matches!(row[2], Cow::Owned(_)));
        assert_eq!(row[2], "he\"llo");
        assert_eq!(row.len(), 5);
        assert!(row[3].is_empty() && row[4].is_empty());
        false
    });
    assert_eq!(calls, 1);
    let mut bytes = vec![239, 187, 191];
    bytes.extend_from_slice(source.as_bytes());
    assert!(matches!(decode(&bytes), Cow::Borrowed(t) if t == source));
}

#[test]
fn logical_records_ignore_discarded_multiline_fields() {
    let source = "x;\"a\"\"b\r\nc\";z\r\ny;\n\rend";
    assert_eq!(records(source, ';', '"', 4, 1), [["x"], ["y"], [""], ["end"]]);
    let mut lengths = Vec::new();
    parse_records(source, ';', '"', 0, |row| {
        lengths.push(row.len());
        true
    });
    assert_eq!(lengths, [0; 4]);
    assert!(records(source, ';', '"', 0, 5).is_empty());
    assert!(records("", ';', '"', 1, 5).is_empty());
    let mut wide = ",".repeat(100_000);
    wide.push_str("drop\nnext,\"no end");
    assert_eq!(records(&wide, ',', '"', 4, 2), [["", ""], ["next", "no end"]]);
    assert_eq!(records("a§'ł§z'§a'b", '§', '\'', 1, 3), [["a", "ł§z", "a'b"]]);
}

#[test]
fn export_lengths_and_round_trips() {
    let words = ["", "Æ", "\"", "a\nb", "\r\n", "a,b", "a;b", "\t", "§", "💡", " a ", "a\"\"b", "\"end"];
    for delimiter in [',', ';', '\t', '§'] {
        for a in words {
            for b in words {
                let mut out = String::new();
                push_field(&mut out, a, delimiter);
                out.push(delimiter);
                push_field(&mut out, b, delimiter);
                assert_eq!(out.len(), field_len(a, delimiter) + delimiter.len_utf8() + field_len(b, delimiter));
                let row = records(&out, delimiter, '"', 2, 2);
                assert_eq!(row, [[a, b]]);
            }
        }
    }
}

#[test]
fn sniff_only_nonblank_records_and_respect_quoted_content() {
    assert_eq!(sniff_delimiter("a;b\r\n\r\n\"x,\ny,z\";2,1", '"'), b';');
    assert_eq!(sniff_delimiter("a\tb\r\nsolo", '"'), b',');
    assert_eq!(sniff_delimiter("'a;b'\tb\n'c;d'\td", '\''), b'\t');
    assert_eq!(sniff_delimiter(&("a;b\n".repeat(20) + "other"), '"'), b';');
    assert_eq!(sniff_delimiter("a;b;x\r1,5;2;3", '"'), b';');
}

#[test]
fn marked_unicode_and_legacy_samples() {
    let text = "León,Łódź,🚀";
    for little in [true, false] {
        let units = "\u{feff}".encode_utf16().chain(text.encode_utf16());
        let bytes: Vec<_> = units.flat_map(|u| if little { u.to_le_bytes() } else { u.to_be_bytes() }).collect();
        assert_eq!(decode_text(&bytes), text);
    }
    assert_eq!(decode_text(&[0xfe, 0xff, 0x00]), "\u{fffd}");
    assert_eq!(decode_text(b"Le\xf3n,10\x80"), "León,10€");
    assert_eq!(decode_text(b"\xdd\xed,\xe3\xe4,\xda\xe4"), "في,من,عن");
    assert_eq!(decode_text(b"\x98\xca\xc7\xc8 \x81\xc7\xd1\xd3\xed"), "کتاب پارسي");
}
