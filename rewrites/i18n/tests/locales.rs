// SPDX-License-Identifier: MIT OR Apache-2.0
//! System locale tags to languages, scripts, direction and Han forms.

mod fixture;
use fixture::*;
use nodalia_i18n::{Direction, Han, Lang, Script, base_direction, direction, han, scripts};

#[test]
fn tags_to_languages() {
    let t = i18n();
    let m = |tag: &str| t.match_tag(tag).map(|l| t.code(l).to_string());
    for (tag, code) in [
        ("es", "es"),
        ("es_ES.UTF-8", "es"),
        ("ES-mx", "es"),
        (" es-419 ", "es"),
        ("fr_CA.UTF-8@euro", "fr"),
        ("pt_BR", "pt-br"),
        ("pt_PT", "pt"),
        ("zh_CN.UTF-8", "zh-hans"),
        ("zh-SG", "zh-hans"),
        ("zh", "zh-hans"),
        ("zh_TW", "zh-hant"),
        ("zh-MO", "zh-hant"),
        ("zh-HK", "zh-hant"),
        ("zh-Hant-HK", "zh-hant-hk"),
        ("zh-Hans-TW", "zh-hans"),
        ("sr_RS", "sr"),
        ("sr-Cyrl-RS", "sr"),
        ("sr_RS@latin", "sr-latn"),
        ("sr-Latn-RS", "sr-latn"),
        ("he_IL", "he"),
        ("C", "en"),
        ("C.UTF-8", "en"),
        ("POSIX", "en"),
        ("en_GB.UTF-8", "en"),
    ] {
        assert_eq!(m(tag).as_deref(), Some(code), "{tag}");
    }
    for tag in ["", "-", "_", "de_DE", "xx", "pseudo", "it-IT", ".UTF-8", "@latin"] {
        assert_eq!(m(tag), None, "{tag:?}");
    }
    let long = "es-".repeat(100);
    assert_eq!(m(&long), None, "over 128 bytes is no locale");
    assert_eq!(t.code(t.match_tags(["de", "it", "fr_FR", "es"])), "fr");
    assert_eq!(t.match_tags(["de", "it"]), Lang::EN);
    assert_eq!(t.match_tags(std::iter::empty()), Lang::EN);
}

#[test]
fn script_codes_and_direction() {
    assert_eq!((Script::Latn.code(), Script::Hani.code(), Script::Tibt.code()), ("Latn", "Hani", "Tibt"));
    for s in [Script::Arab, Script::Hebr, Script::Syrc, Script::Thaa] {
        assert!(s.rtl(), "{}", s.code());
    }
    assert!(!Script::Latn.rtl() && !Script::Cyrl.rtl() && !Script::Mong.rtl());
    let of = |tag| scripts(tag).iter().map(|s| s.code()).collect::<Vec<_>>().join(" ");
    for (tag, expected) in [
        ("ja", "Hani Hira Kana"),
        ("ja_JP.UTF-8", "Hani Hira Kana"),
        ("ko", "Hang Hani"),
        ("zh-TW", "Hani"),
        ("sr", "Cyrl"),
        ("sr-Latn", "Latn"),
        ("sr_RS.UTF-8@latin", "Latn"),
        ("pa", "Guru"),
        ("pa-PK", "Arab"),
        ("uz", "Latn"),
        ("uz-Cyrl", "Cyrl"),
        ("uz-AF", "Arab"),
        ("ar-EG", "Arab"),
        ("fa", "Arab"),
        ("he", "Hebr"),
        ("yi", "Hebr"),
        ("dv", "Thaa"),
        ("hi", "Deva"),
        ("bn", "Beng"),
        ("th", "Thai"),
        ("am", "Ethi"),
        ("el", "Grek"),
        ("ru", "Cyrl"),
        ("hy", "Armn"),
        ("ka", "Geor"),
        ("en", "Latn"),
        ("es-ES", "Latn"),
        ("vi", "Latn"),
        ("xx", "Latn"),
        ("", "Latn"),
    ] {
        assert_eq!(of(tag), expected, "{tag}");
    }
    assert_eq!(direction("ar"), Direction::Rtl);
    assert_eq!(direction("ur-PK"), Direction::Rtl);
    assert_eq!(direction("az-IR"), Direction::Rtl);
    assert_eq!(direction("az"), Direction::Ltr);
    assert_eq!(direction("ar-Latn"), Direction::Ltr);
    assert_eq!(direction(""), Direction::Ltr);
}

#[test]
fn direction_of_text() {
    assert_eq!(base_direction("abc שלום"), Some(Direction::Ltr));
    assert_eq!(base_direction("12 ,;! שלום abc"), Some(Direction::Rtl));
    assert_eq!(base_direction("\u{627}"), Some(Direction::Rtl));
    assert_eq!(base_direction(""), None);
    assert_eq!(base_direction("123 … ()"), None);
    assert_eq!(base_direction("\u{2067}שלום\u{2069} abc"), Some(Direction::Ltr), "isolates are skipped");
    assert_eq!(base_direction("123\nabc"), None, "the first paragraph only");
}

#[test]
fn han_forms() {
    for (tag, expected) in [
        ("zh", Some(Han::Simplified)),
        ("zh_CN.UTF-8", Some(Han::Simplified)),
        ("zh-SG", Some(Han::Simplified)),
        ("zh-Hans-HK", Some(Han::Simplified)),
        ("zh-TW", Some(Han::Traditional)),
        ("zh-Hant", Some(Han::Traditional)),
        ("zh-US", Some(Han::Traditional)),
        ("zh-AU", Some(Han::Traditional)),
        ("zh-HK", Some(Han::HongKong)),
        ("zh-MO", Some(Han::HongKong)),
        ("zh-Hant-HK", Some(Han::HongKong)),
        ("zh-Hani-TW", Some(Han::Traditional)),
        ("yue", Some(Han::HongKong)),
        ("yue-CN", Some(Han::Simplified)),
        ("ja", Some(Han::Japanese)),
        ("ja-US", Some(Han::Japanese)),
        ("ko-KR", Some(Han::Korean)),
        ("en", None),
        ("vi", None),
        ("", None),
    ] {
        assert_eq!(han(tag), expected, "{tag}");
    }
}

#[test]
fn hostile_tags() {
    for tag in ["\0", "é_É.@", "--------", "zh-", "-zh", "a@@@@", &"x-".repeat(100_000), &"😀".repeat(1000)] {
        let t = i18n();
        let _ = (t.match_tag(tag), scripts(tag), direction(tag), han(tag), t.from_code(tag));
    }
}
