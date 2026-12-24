// SPDX-License-Identifier: MIT OR Apache-2.0
//! Counts in each language, by CLDR's cardinal plural categories (Unicode LDML, "Language
//! Plural Rules").

mod fixture;
use fixture::*;
use nodalia_i18n::{Digits, Format, I18n, Lang, Region, strip_isolates};

fn files(t: &I18n, code: &str, n: u64) -> String {
    let l = if code == "en" { Lang::EN } else { lang(t, code) };
    strip_isolates(&t.trn_plain(l, n, "{n} file", "{n} files"))
}

#[test]
fn by_language() {
    let t = i18n();
    let cases: &[(&str, &[(u64, &str)])] = &[
        ("en", &[(0, "0 files"), (1, "1 file"), (2, "2 files"), (101, "101 files")]),
        ("es", &[(0, "0 archivos"), (1, "1 archivo"), (2, "2 archivos")]),
        ("fr", &[(0, "0 fichier"), (1, "1 fichier"), (2, "2 fichiers"), (1_000_000, "1000000 fichiers")]),
        (
            "ru",
            &[
                (1, "1 файл"),
                (2, "2 файла"),
                (5, "5 файлов"),
                (11, "11 файлов"),
                (21, "21 файл"),
                (22, "22 файла"),
                (111, "111 файлов"),
                (0, "0 файлов"),
            ],
        ),
        ("pl", &[(1, "1 plik"), (2, "2 pliki"), (5, "5 plików"), (21, "21 plików"), (22, "22 pliki"), (0, "0 plików")]),
        ("ar", &[(0, "z 0"), (1, "o 1"), (2, "t 2"), (3, "f 3"), (11, "m 11"), (100, "x 100"), (103, "f 103")]),
        ("ja", &[(1, "1 ファイル"), (2, "2 ファイル")]),
    ];
    for (code, rows) in cases {
        for (n, expected) in *rows {
            assert_eq!(files(&t, code, *n), *expected, "{code} {n}");
        }
    }
}

#[test]
fn a_missing_plural_shows_english() {
    let t = i18n();
    let es = lang(&t, "es");
    assert_eq!(t.trn_plain(es, 1, "{n} page", "{n} pages"), "1 page");
    assert_eq!(t.trn_plain(es, 3, "{n} page", "{n} pages"), "3 pages");
    // Both English forms are the key.
    assert_eq!(t.trn_plain(es, 3, "{n} file", "{n} documents"), "3 documents");
}

#[test]
fn numbers_follow_the_format_region() {
    let t = i18n();
    let es = lang(&t, "es");
    t.set_format(Format::from_tag("de-DE"));
    assert_eq!(t.trn(es, 1_234_567, "{n} file", "{n} files"), "1.234.567 archivos");
    assert_eq!(t.trn(Lang::EN, 1_234_567, "{n} file", "{n} files"), "1.234.567 files");
    assert_eq!(t.trn_plain(es, 1_234_567, "{n} file", "{n} files"), "1234567 archivos");
    t.set_format(Format::from_tag("ar-EG"));
    assert_eq!(strip_isolates(&t.trn(lang(&t, "ar"), 1234, "{n} file", "{n} files")), "m ١٬٢٣٤");
    t.set_format(Format::new(&Region::from_tag("ar-EG"), Digits::Latin));
    assert_eq!(t.format().integer(1234), "1,234");
    t.reset_format();
    let system = t.format();
    assert_eq!(system.integer(7).chars().count(), 1);
}

#[test]
fn isolation_in_right_to_left_text() {
    let t = i18n();
    t.set_format(Format::from_tag("en"));
    // A count in a right-to-left sentence is kept together.
    let ar = t.trn(lang(&t, "ar"), 3, "{n} file", "{n} files");
    assert_eq!(ar, "f 3", "no right-to-left letter in this template");
}

#[test]
fn decimal_counts() {
    let t = i18n();
    t.set_format(Format::from_tag("en"));
    let say = |code: &str, n: f64, d: usize| {
        let l = if code == "en" { Lang::EN } else { lang(&t, code) };
        strip_isolates(&t.trn_decimal(l, n, d, "{n} file", "{n} files"))
    };
    assert_eq!(say("en", 1.0, 0), "1 file");
    assert_eq!(say("en", 1.0, 1), "1.0 files");
    assert_eq!(say("en", 1.04, 0), "1 file", "after rounding");
    assert_eq!(say("en", 1.5, 1), "1.5 files");
    assert_eq!(say("en", -1.0, 0), "-1 files");
    assert_eq!(say("en", f64::NAN, 0), "NaN files");
    assert_eq!(say("en", f64::INFINITY, 2), "∞ files");
    assert_eq!(say("fr", 1.5, 1), "1.5 fichier");
    assert_eq!(say("fr", 2.0, 0), "2 fichiers");
    // Russian decimals take the `few` form.
    assert_eq!(say("ru", 1.5, 1), "1.5 файла");
    assert_eq!(say("ru", 5.0, 0), "5 файлов");
}
