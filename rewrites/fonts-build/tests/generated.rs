// SPDX-License-Identifier: MIT OR Apache-2.0
//! The tables the build script wrote, compiled into this test as an app compiles them.

#[path = "../support/checkout.rs"]
mod checkout;
#[path = "../support/sfnt.rs"]
mod sfnt;

use checkout::*;
use nodalia_fonts_build::{EmbeddedFace, ServedFace};
use sha2::Digest;

static EMBEDDED: &[EmbeddedFace] = include!(concat!(env!("OUT_DIR"), "/embedded.rs"));
static SERVED: &[ServedFace] = include!(concat!(env!("OUT_DIR"), "/served.rs"));

#[test]
fn embedded_faces() {
    assert_eq!(EMBEDDED.len(), 2);
    let [arabic, cjk] = EMBEDDED else { panic!() };
    assert_eq!((arabic.family, arabic.style, arabic.scripts, arabic.index), ("Noto Sans Arabic", "Regular", &["Arab"][..], 0));
    assert_eq!(arabic.bytes, sfnt::cmap_only(&ARABIC_CHARS));
    assert_eq!((cjk.family, cjk.style, cjk.scripts, cjk.index), ("Test CJK", "Bold", &["Hans", "Hant-HK"][..], 1));
    assert_eq!(cjk.bytes, sfnt::collection(&PACK_FIRST, &PACK_SECOND), "the whole collection");
}

fn served(path: &str) -> Vec<u8> {
    std::fs::read(std::path::Path::new(env!("OUT_DIR")).join("served").join(path)).expect(path)
}

#[test]
fn served_faces() {
    assert_eq!(SERVED.len(), 2);
    let [arabic, ui] = SERVED else { panic!() };
    assert_eq!((arabic.family, arabic.url), ("Noto Sans Arabic", "fonts/arabic/Arabic.ttf"));
    assert_eq!((ui.family, ui.url, ui.scripts), ("Test UI", "fonts/ui/UI.ttf", &["Jpan", "Hans"][..]));
    for face in SERVED {
        let bytes = served(&face.url["fonts/".len()..]);
        assert_eq!(face.size, bytes.len() as u64);
        for c in ['A', 'ا', 'D', 'あ', '中'] {
            let expected = if face.family == "Test UI" { UI_CHARS.contains(&c) } else { ARABIC_CHARS.contains(&c) };
            assert_eq!(face.covers(c), expected, "{} {c}", face.family);
        }
    }
    // The integrity value is the manifest's hash (here that of "abc") as Subresource Integrity,
    // and empty when the manifest's field is not a SHA-256.
    let abc = sha2::Sha256::digest(b"abc");
    assert_eq!(abc.len(), 32);
    assert_eq!(arabic.integrity, "sha256-ungWv48Bz+pBQUDeXa4iI7ADYaOWF3qctBD/YfIAFa0=");
    assert_eq!(ui.integrity, "");
    assert_eq!(served("arabic/OFL.txt"), b"licence a");
    assert_eq!(served("ui/OFL.txt"), b"licence c");
}
