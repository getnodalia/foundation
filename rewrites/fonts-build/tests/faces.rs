// SPDX-License-Identifier: MIT OR Apache-2.0
//! The face types, the manifest format and `cmap` coverage.

#[path = "../support/sfnt.rs"]
mod sfnt;

use nodalia_fonts_build::{CJK_SCRIPTS, EmbeddedFace, ManifestEntry, ParseError, ServedFace, UI_ROLE, coverage, parse_manifest};

fn face(style: &'static str, scripts: &'static [&'static str]) -> EmbeddedFace {
    EmbeddedFace { family: "Noto Sans", style, scripts, index: 0, bytes: b"abc" }
}

#[test]
fn face_names_scripts_and_weights() {
    let f = face("Bold", &["Hant-HK", "Latn"]);
    assert_eq!(f.name(), "Noto Sans Bold");
    assert!(f.has_script("Hant") && f.has_script("Hant-HK") && f.has_script("Latn"));
    assert!(!f.has_script("Hant-TW") && !f.has_script("Han") && !f.has_script(""));
    assert!(f.is_cjk());
    assert!(!face("Regular", &["Latn", "Arab"]).is_cjk());
    for (style, weight) in [
        ("Thin", 100),
        ("ExtraLight", 200),
        ("Ultra Light", 200),
        ("Light", 300),
        ("Regular", 400),
        ("Book", 400),
        ("Italic", 400),
        ("", 400),
        ("Medium", 500),
        ("SemiBold", 600),
        ("Demi-Bold", 600),
        ("Bold", 700),
        ("BOLD ITALIC", 700),
        ("Extra Bold", 800),
        ("UltraBold", 800),
        ("Black", 900),
        ("Heavy", 900),
    ] {
        assert_eq!(face(style, &[]).weight(), weight, "{style}");
    }
    let debug = format!("{f:?}");
    assert!(debug.contains("Noto Sans") && debug.contains("[3 bytes]"), "{debug}");
    let served = ServedFace { family: "A", style: "B", scripts: &["Jpan"], index: 0, url: "u", size: 1, integrity: "", coverage: &[] };
    assert_eq!(served.name(), "A B");
    assert!(served.has_script("Jpan") && served.is_cjk() && !served.covers('a'));
    assert_eq!(CJK_SCRIPTS, ["Hans", "Hant", "Jpan", "Kore", "Hani"]);
    assert_eq!(UI_ROLE, "ui");
}

fn line(fields: &[&str]) -> String {
    fields.join(" | ")
}

#[test]
fn the_manifest() {
    let full = ["Fam", "Regular", "fonts/a.ttf", "Latn, Cyrl", "OFL-1.1", "fonts/OFL.txt", "abc", "src"];
    let text = format!(
        "# comment\n\n   \n{}\r\n{} | ui\n{} |  | more | fields\n",
        line(&full),
        line(&["T", "Bold", "fonts/p.ttc#3", "Jpan", "L", "l", "h", "s"]),
        line(&full)
    );
    let entries = parse_manifest(&text).expect("parses");
    assert_eq!(entries.len(), 3);
    let first = ManifestEntry {
        family: "Fam".into(),
        style: "Regular".into(),
        file: "fonts/a.ttf".into(),
        index: 0,
        scripts: vec!["Latn".into(), "Cyrl".into()],
        licence: "OFL-1.1".into(),
        licence_file: "fonts/OFL.txt".into(),
        sha256: "abc".into(),
        source: "src".into(),
        role: None,
    };
    assert_eq!(entries.first(), Some(&first));
    let second = entries.get(1).expect("second");
    assert_eq!((second.file.as_str(), second.index, second.role.as_deref()), ("fonts/p.ttc", 3, Some("ui")));
    assert!(second.is_ui() && second.is_cjk() && second.has_script("Jpan"));
    assert!(!first.is_ui() && !first.is_cjk() && first.has_script("Cyrl"));
    assert_eq!(entries.get(2).map(|e| e.role.is_none()), Some(true), "an empty role is none");
    assert_eq!(parse_manifest(""), Ok(vec![]));
}

#[test]
fn manifest_errors_name_the_line() {
    let good = ["F", "S", "f.ttf", "Latn", "L", "l", "h", "s"];
    let err = |text: String| parse_manifest(&text).expect_err("refused");
    let e = err("# x\nF | S | f".to_string());
    assert_eq!(e, ParseError { line: 2, reason: "expected 8 fields separated by \" | \", found 3".into() });
    assert_eq!(e.to_string(), "manifest line 2: expected 8 fields separated by \" | \", found 3");
    let _: &dyn std::error::Error = &e;
    for (at, name) in [(1, "style"), (2, "file"), (3, "scripts")] {
        let mut fields = good;
        fields[at] = " ";
        let e = err(line(&fields));
        assert!(e.line == 1 && e.reason.ends_with("field is empty") && e.reason.contains(name), "{e}");
    }
    // The line is trimmed before it is split, so an empty first field reads as a missing one.
    let mut fields = good;
    fields[0] = " ";
    assert!(err(line(&fields)).reason.contains("found 7"));
    for file in ["f.ttc#", "f.ttc#x", "f.ttc#-1", "f.ttc#99999999999"] {
        let mut fields = good;
        fields[2] = file;
        let e = err(line(&fields));
        assert!(e.reason.contains("face index"), "{file}: {e}");
    }
    for hostile in ["|", " | | | | | | | ", "\0", &" | ".repeat(100_000)] {
        let _ = parse_manifest(hostile);
    }
}

#[test]
fn coverage_round_trips() {
    let sets: [&[(u32, u32)]; 5] =
        [&[], &[(0, 0)], &[(65, 90), (97, 122)], &[(32, 126), (0x4e00, 0x9fff), (0x20000, 0x2a6df), (0x10fffd, 0x10ffff)], &[(5, 5), (7, 7)]];
    for set in sets {
        let encoded = coverage::encode(set);
        for &(a, b) in set {
            for c in [a, b, (a + b) / 2].into_iter().filter_map(char::from_u32) {
                assert!(coverage::contains(&encoded, c), "{set:?} {c:?}");
            }
            for c in [a.wrapping_sub(1), b + 1].into_iter().filter_map(char::from_u32) {
                let inside = set.iter().any(|&(x, y)| (x..=y).contains(&u32::from(c)));
                assert_eq!(coverage::contains(&encoded, c), inside, "{set:?} {c:?}");
            }
        }
    }
    assert!(coverage::encode(&[]).is_empty());
    assert!(coverage::encode(&[(0, 0x10ffff)]).len() <= 4, "compact");
}

#[test]
fn damaged_coverage_and_fonts_do_not_panic() {
    for bytes in [&[0x80u8][..], &[0xff; 64], &[0xff, 0xff, 0xff, 0xff, 0x0f, 0xff, 0xff, 0xff, 0xff, 0x0f], &[1]] {
        let _ = (coverage::contains(bytes, 'a'), coverage::contains(bytes, '\u{10ffff}'));
    }
    let fonts = [sfnt::cmap_only(&['a', 'b']), sfnt::cmap_only(&['a', '𠀀']), sfnt::collection(&['a'], &['b'])];
    for font in &fonts {
        for cut in 0..font.len() {
            let _ = coverage::of_face(&font[..cut], 0);
        }
        for at in 0..font.len() {
            for value in [0u8, 0x7f, 0xff] {
                let mut damaged = font.clone();
                damaged[at] = value;
                for index in [0, 1] {
                    if let Some(c) = coverage::of_face(&damaged, index) {
                        let _ = coverage::contains(&c, 'a');
                    }
                }
            }
        }
    }
}

#[test]
fn coverage_of_fonts() {
    let chars = |font: &[u8], index| {
        let c = coverage::of_face(font, index)?;
        Some(('\0'..='\u{2ffff}').filter(|&ch| coverage::contains(&c, ch)).collect::<String>())
    };
    assert_eq!(chars(&sfnt::cmap_only(&['A', 'B', 'C', 'é']), 0).as_deref(), Some("ABCé"), "format 4");
    assert_eq!(chars(&sfnt::cmap_only(&['A', '中', '𠀀']), 0).as_deref(), Some("A中𠀀"), "format 12");
    assert_eq!(chars(&sfnt::truetype(&['x', 'y']), 0).as_deref(), Some("xy"));
    let two = sfnt::collection(&['A'], &['B']);
    assert_eq!(chars(&two, 0).as_deref(), Some("A"));
    assert_eq!(chars(&two, 1).as_deref(), Some("B"));
    assert_eq!(chars(&two, 2), None);
    assert_eq!(coverage::of_face(b"", 0), None);
    assert_eq!(coverage::of_face(b"not a font at all", 0), None);
    assert_eq!(chars(&sfnt::cmap_only(&['A']), 7).as_deref(), Some("A"), "the index is for collections only");
}
