// SPDX-License-Identifier: MIT OR Apache-2.0
//! Wire formats shared by image exports and binary commands.

use nodalia_base64::{append, decode, decode_bounded, decode_compat, decode_legacy_file, decode_padded_blocks, decode_workbook, encode};

#[test]
fn all_symbol_pairs_match_streaming_output() {
    let mut payload = Vec::new();
    for pair in 0..4096_u32 {
        let word = (pair << 12) | (4095 - pair);
        payload.extend_from_slice(&word.to_be_bytes()[1..]);
    }
    let mut reference = String::new();
    append(&mut reference, &payload);
    assert_eq!(encode(&payload), reference);
    assert_eq!(decode_bounded(&reference, payload.len()), Some(payload));
}

#[test]
fn bounded_decode_checks_length_and_canonical_form() {
    let bytes: Vec<_> = (0..513).map(|i| (i * 173) as u8).collect();
    for n in 0..=bytes.len() {
        let mut text = String::new();
        append(&mut text, &bytes[..n]);
        assert_eq!(encode(&bytes[..n]), text);
        assert_eq!(decode_bounded(&text, n).as_deref(), Some(&bytes[..n]));
        assert_eq!(decode_bounded(&text, usize::MAX).as_deref(), Some(&bytes[..n]));
        if n > 0 {
            assert_eq!(decode_bounded(&text, n - 1), None);
        }
    }
    for bad in ["YQ", "YQ=", "Zh==", "Zm9=", "AA==AA==", "====", "AA  ", "AA\r\n", "-_8=", "éAA"] {
        assert_eq!(decode_bounded(&format!("Zm9vZm9v{bad}"), 64), None);
    }
    for i in 0..16 {
        let mut text = "Zm9v".repeat(4);
        text.replace_range(i..=i, "!");
        assert_eq!(decode_bounded(&text, 12), None);
    }
}

#[test]
fn standard_text_and_binary() {
    let inputs: &[(&[u8], &str)] = &[
        (b"", ""),
        (b"f", "Zg=="),
        (b"fo", "Zm8="),
        (b"foo", "Zm9v"),
        (b"foob", "Zm9vYg=="),
        (b"fooba", "Zm9vYmE="),
        (b"foobar", "Zm9vYmFy"),
        (&[251, 255, 255], "+///"),
        (&[251, 255], "+/8="),
    ];
    for &(bytes, text) in inputs {
        assert_eq!(encode(bytes), text);
        assert_eq!(decode(text).as_deref(), Some(bytes));
        assert_eq!(decode_compat(text).as_deref(), Some(bytes));
        assert_eq!(decode_legacy_file(text).as_deref(), Some(bytes));
        assert_eq!(decode_padded_blocks(text).as_deref(), Some(bytes));
    }
}

#[test]
fn append_preserves_prefix_and_does_not_wrap() {
    let mut buffer = String::from("src=");
    append(&mut buffer, &[]);
    append(&mut buffer, &[0; 301]);
    assert_eq!(buffer, format!("src={}==", "A".repeat(402)));
}

#[test]
fn all_two_byte_tails_round_trip() {
    for word in 0..=u16::MAX {
        let bytes = word.to_be_bytes();
        let text = encode(&bytes);
        assert_eq!(decode(&text).as_deref(), Some(bytes.as_slice()));
        assert_eq!(decode_workbook(&text).as_deref(), Some(bytes.as_slice()));
        assert_eq!(decode_padded_blocks(&text).as_deref(), Some(bytes.as_slice()));
        assert_eq!(decode_compat(text.trim_end_matches('=')).as_deref(), Some(bytes.as_slice()));
    }
}

#[test]
fn canonical_form_rejects_nonzero_tail_bits_and_command_extensions() {
    for text in ["Zh==", "Zm9=", "Zg", "Zg======", "Zm9v\n", "AA  ", "____", "-///", "====", "=AAA", "Zg==AA=="] {
        assert_eq!(decode(text), None, "{text:?}");
    }
}

#[test]
fn command_compatibility_is_explicit() {
    assert_eq!(decode_compat(" -_8=\n= \r"), Some(vec![251, 255]));
    assert_eq!(decode_compat("+_8"), Some(vec![251, 255]));
    assert_eq!(decode_compat("Z h\r == \n="), Some(vec![102]));
    assert_eq!(decode_compat("==="), Some(vec![]));
    for text in ["A", "A===", "AAAAA", "Zg==A", "Zm=v", "Zm9v\t", "Zm9v!", "é", "data:base64,Zm9v"] {
        assert_eq!(decode_compat(text), None, "{text:?}");
    }
}

#[test]
fn legacy_files_ignore_inner_padding_and_incomplete_final_symbols() {
    for text in ["Z=m 9\nv\r", "Zm9vZ", "=Z=m=9=v=", "Zm9v=Z"] {
        assert_eq!(decode_legacy_file(text).as_deref(), Some(&b"foo"[..]));
        assert_eq!(decode_compat(text), None);
        assert_eq!(decode(text), None);
    }
    assert_eq!(decode_legacy_file("A"), Some(vec![]));
    assert_eq!(decode_legacy_file("+_=8"), Some(vec![251, 255]));
    for text in ["Zm9v\t", "Zm9v!", "Zm9v=!", "Aé", "Zg=!"] {
        assert_eq!(decode_legacy_file(text), None);
    }
}

#[test]
fn padded_blocks_restart_after_each_group() {
    assert_eq!(decode_padded_blocks(" \r\n\t\x0c"), Some(vec![]));
    assert_eq!(decode_padded_blocks("Z\th= =Zm9=\r\nZm9v\x0c"), Some(b"ffofoo".to_vec()));
    assert_eq!(decode_padded_blocks("Zg==AA=="), Some(vec![102, 0]));
    assert_eq!(decode_padded_blocks("+/8=//=="), Some(vec![251, 255, 255]));
}

#[test]
fn malformed_block_discards_even_a_valid_prefix() {
    for bad in ["=", "A", "A=", "Zg", "Zg=", "=AAA", "A===", "A=AA", "AA=A", "====", "____", "-///", "Zm9v!", "é", "Zg==\x0b"] {
        assert_eq!(decode_padded_blocks(&format!("Zm9v{bad}")), None, "{bad:?}");
    }
}

#[test]
fn workbook_blobs_keep_one_stream_across_padding() {
    for s in ["YWJj", " Y\tW\rJ\nj\x0c", "==Y=W==J=j=Z", "YW==Jj", "YWJjA"] {
        assert_eq!(decode_workbook(s).as_deref(), Some(b"abc".as_slice()), "{s:?}");
    }
    assert_eq!(decode_workbook("+/8"), Some(vec![251, 255]));
    assert_eq!(decode_workbook("Zh=="), Some(vec![102]));
    assert_eq!(decode_workbook("=A="), Some(vec![]));
    for s in ["-w==", "__8=", "YWJj_", "YWJj\x0b", "YWJj\u{a0}", "data:,YWJj", "YWJj!"] {
        assert_eq!(decode_workbook(s), None, "{s:?}");
    }
}

#[test]
fn wrapped_input_is_bounded_before_decoding() {
    use nodalia_base64::decode_wrapped;
    for n in 0..=128 {
        let bytes: Vec<_> = (0..n).map(|i| (i * 173) as u8).collect();
        let text = encode(&bytes);
        for input in [&text[..], text.trim_end_matches('=')] {
            for width in 1..=9 {
                let mut wrapped = String::new();
                for (i, ch) in input.chars().enumerate() {
                    if i % width == 0 {
                        wrapped.push_str(" \t\r\n\x0c");
                    }
                    wrapped.push(ch);
                }
                wrapped.push(' ');
                assert_eq!(decode_wrapped(&wrapped, n).as_deref(), Some(bytes.as_slice()));
                if n != 0 {
                    assert_eq!(decode_wrapped(&wrapped, n - 1), None);
                }
                assert_eq!(decode_wrapped(input, usize::MAX).as_deref(), Some(bytes.as_slice()));
            }
        }
    }
}

#[test]
fn wrapped_input_does_not_repair_malformed_groups() {
    use nodalia_base64::decode_wrapped;
    for s in ["A", "A===", "A\tA=", "AA=A", "AA= = =", "Zg==AA==", "AA===", "Zh", "Zm9", "Zh==", "Zm9=", "-_8", "AA\x0bA", "AA\u{a0}A", "A!AA"] {
        assert_eq!(decode_wrapped(s, 8), None, "{s:?}");
        assert_eq!(decode_wrapped(&format!("Zm9v{s}"), 8), None, "{s:?}");
    }
    assert_eq!(decode_wrapped("\t  \n", 0), Some(vec![]));
    assert_eq!(decode_wrapped("YQ = =", 1), Some(vec![97]));
    assert_eq!(decode_wrapped("YWJjZA==", 3), None);
    assert_eq!(decode_wrapped("Zm9v", 1), None);
}
