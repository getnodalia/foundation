// SPDX-License-Identifier: MIT OR Apache-2.0
//! Search folding (with the map back to the source) and locale collation.

use std::cmp::Ordering;

use nodalia_i18n::{Collator, Folder};

#[test]
fn folding() {
    let f = Folder::new("en");
    for (text, key) in [
        ("Hello WORLD", "hello world"),
        ("Éléphant Ñandú", "elephant nandu"),
        ("Straße", "strasse"),
        ("ΣΟΦΟΣ σοφός", "σοφοσ σοφοσ"),
        ("ﬁle ＡＢＣ ㎏", "file abc kg"),
        ("Øster Łódź đ æ", "oster lodz d ae"),
        ("١٢٣ ۴۵ １２", "123 45 12"),
        ("co\u{ad}op\u{200d}er\u{2068}ate", "cooperate"),
        ("İstanbul IRMAK ırmak", "istanbul irmak irmak"),
        ("کتاب ی", "كتاب ي"),
    ] {
        assert_eq!(f.key(text), key, "{text:?}");
        assert_eq!(f.fold(text).as_str(), key);
    }
}

#[test]
fn accents_and_turkic_i() {
    let keep = Folder::new("en").keep_accents();
    assert_ne!(keep.key("é"), keep.key("e"));
    assert_eq!(keep.key("É"), keep.key("e\u{301}"));
    assert!(!keep.contains("résumé", "resume"));
    assert!(!keep.contains("ré", "re"), "a match cannot leave out an accent");
    assert!(keep.contains("Résumé", "RÉS"));
    for locale in ["tr", "TR_tr.UTF-8", "az-Latn"] {
        let tr = Folder::new(locale).keep_accents();
        assert_eq!(tr.key("I"), "ı", "{locale}");
        assert_eq!(tr.key("İ"), "i", "{locale}");
    }
    assert_eq!(keep.key("I"), "i");
    assert_ne!(keep.key("ı"), keep.key("i"));
    assert!(Folder::new("tr").contains("İSTANBUL", "istanbul"));
    assert_eq!(Folder::new("en"), Folder::new("de"));
}

#[test]
fn matches_map_back_to_the_source() {
    let f = Folder::new("de");
    let text = "Große Straße, grosse";
    let folded = f.fold(text);
    let found: Vec<&str> = folded.matches(&f.fold("SS")).map(|r| &text[r]).collect();
    assert_eq!(found, ["ß", "ß", "ss"]);
    assert_eq!(folded.find(&f.fold("osse")).map(|r| &text[r]), Some("oße"));
    assert_eq!(folded.find(&f.fold("s")).map(|r| &text[r]), Some("ß"), "inside an expansion");
    assert_eq!(folded.find(&f.fold("zz")), None);
    assert_eq!(folded.find(&f.fold("")), Some(0..0));
    let accented = "cafe\u{301} ok";
    assert_eq!(f.fold(accented).find(&f.fold("cafe")).map(|r| &accented[r]), Some("cafe\u{301}"));
    // Non-overlapping.
    let aaaa = f.fold("aaaaa");
    assert_eq!(aaaa.matches(&f.fold("aa")).collect::<Vec<_>>(), [0..2, 2..4]);
    // Korean: a syllable is found whole or by its leading part.
    let ko = "한글";
    assert_eq!(f.fold(ko).find(&f.fold("글")).map(|r| &ko[r]), Some("글"));
}

#[test]
fn source_ranges_are_on_character_boundaries() {
    let f = Folder::new("en");
    let samples = ["", "a", "ß", "é\u{301}\u{302}", "한국어", "\u{ad}\u{ad}x", "x\u{ad}", "İı", "ﬁﬂ㎏", "ǅ ½ …", "a\u{300}".repeat(3).leak() as &str];
    for text in samples {
        let folded = f.fold(text);
        let len = folded.as_str().len();
        for a in (0..=len).filter(|&i| folded.as_str().is_char_boundary(i)) {
            for b in (a..=len).filter(|&i| folded.as_str().is_char_boundary(i)) {
                let r = folded.source_range(a..b);
                assert!(r.start <= r.end && text.get(r.clone()).is_some(), "{text:?} {a}..{b} -> {r:?}");
            }
        }
        // Out of range is clamped, not a panic.
        let r = folded.source_range(len..len + 10);
        assert!(r.end <= text.len(), "{text:?} {r:?}");
    }
}

#[test]
fn long_texts_fold_and_search_in_linear_time() {
    let f = Folder::new("en");
    let hay = "a".repeat(400_000);
    let needle = "a".repeat(20_000) + "b";
    assert!(!f.contains(&hay, &needle));
    let marks = "e".to_string() + &"\u{301}".repeat(100_000);
    assert_eq!(f.key(&marks), "e");
}

fn sorted(locale: &str, mut words: Vec<&'static str>) -> Vec<&'static str> {
    Collator::new(locale).sort_by_key(&mut words, |w| w);
    words
}

#[test]
fn collation() {
    assert_eq!(sorted("en", vec!["Layer 10", "layer 2", "Layer 1"]), ["Layer 1", "layer 2", "Layer 10"]);
    assert_eq!(sorted("en", vec!["zebra", "Éclair", "apple", "eclair"]), ["apple", "eclair", "Éclair", "zebra"]);
    assert_eq!(sorted("sv", vec!["ö", "z", "a", "å"]), ["a", "z", "å", "ö"]);
    assert_eq!(sorted("de", vec!["ö", "z", "a", "o"]), ["a", "o", "ö", "z"]);
    assert_eq!(sorted("es_ES.UTF-8", vec!["ñu", "nz", "oso"]), ["nz", "ñu", "oso"]);
    assert_eq!(sorted("", vec!["b", "a"]), ["a", "b"]);
    assert_eq!(sorted("not a locale", vec!["b", "a"]), ["a", "b"]);
    let c = Collator::new("en");
    assert_eq!(c.compare("a", "a"), Ordering::Equal);
    // Equal to the collation, ordered by code point so sorts are stable.
    assert_ne!(c.compare("Layer 2", "Layer 02"), Ordering::Equal);
    assert_eq!(c.compare("Layer 02", "Layer 2"), c.compare("Layer 2", "Layer 02").reverse());
    // Chinese orders: pinyin by default, stroke on request.
    let pinyin = sorted("zh-hans", vec!["中", "啊", "一"]);
    assert_eq!(pinyin, ["啊", "一", "中"]);
    assert_eq!(sorted("zh-hans-u-co-stroke", vec!["中", "啊", "一"]), ["一", "中", "啊"]);
}

#[test]
fn sort_by_a_field() {
    let mut items = vec![("b", 1), ("a", 2), ("c", 3)];
    Collator::new("en").sort_by_key(&mut items, |i| i.0);
    assert_eq!(items.iter().map(|i| i.1).collect::<Vec<_>>(), [2, 1, 3]);
}
