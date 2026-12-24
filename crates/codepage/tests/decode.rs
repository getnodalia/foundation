// SPDX-License-Identifier: MIT OR Apache-2.0
//! The whole-slice decoder gives what the byte functions give.

use nodalia_codepage::{code_page_byte, decode, decode_into};

#[test]
fn decode_matches_the_byte_function_in_every_page() {
    let all: Vec<u8> = (0..=255).collect();
    let mixed = [b"plain ", &all[..], b" tail \x80\x81a\xff", b"", b"\xfe"].concat();
    for page in [0, 42, 437, 720, 737, 850, 852, 857, 866, 874, 932, 1250, 1251, 1252, 1253, 1254, 1255, 1256, 1257, 1258, 10000, u16::MAX] {
        for input in [&mixed[..], &all[..], b"", b"a", b"\x90"] {
            let expected: String = input.iter().map(|&b| code_page_byte(page, b)).collect();
            assert_eq!(decode(page, input), expected, "cp{page}");
        }
    }
    let mut out = String::from("kept: ");
    decode_into(1252, b"caf\xe9", &mut out);
    assert_eq!(out, "kept: café");
}
