// SPDX-License-Identifier: MIT OR Apache-2.0
//! The compiled-in data: it loads, and covers what the crate says it does.

use nodalia_i18n::{Format, I18n};

#[test]
fn every_numbering_system_writes_its_own_digits() {
    for (tag, one) in [
        ("en-US-u-nu-arab", "١"),
        ("en-US-u-nu-arabext", "۱"),
        ("en-US-u-nu-beng", "১"),
        ("en-US-u-nu-deva", "१"),
        ("en-US-u-nu-mymr", "၁"),
        ("en-US-u-nu-thai", "๑"),
        ("en-US-u-nu-latn", "1"),
        ("en-US-u-nu-nothing", "1"),
    ] {
        assert_eq!(Format::from_tag(tag).integer(1), one, "{tag}");
    }
}

#[test]
fn every_language_of_the_list_has_rules() {
    let (i18n, problems) = I18n::new(
        &[("ar", "", ""), ("cy", "", ""), ("ga", "", ""), ("lt", "", ""), ("pt-pt", "", ""), ("kw", "", ""), ("tlh", "", "")],
        &["ar", "cy", "ga", "lt", "pt-pt", "kw", "tlh"],
    );
    assert_eq!(problems, ["tlh: no plural rules; plurals show in English"]);
    for lang in i18n.languages() {
        assert_eq!(i18n.trn_plain(lang, 1, "{n} a", "{n} b"), "1 a");
        assert_eq!(i18n.trn_plain(lang, 2, "{n} a", "{n} b"), "2 b");
    }
}

#[cfg(feature = "collate")]
#[test]
fn every_listed_collation_sorts() {
    use nodalia_i18n::Collator;
    for locale in [
        "en",
        "ar",
        "bg",
        "cs",
        "da",
        "de",
        "el",
        "es",
        "et",
        "fa",
        "fi",
        "fr",
        "hi",
        "hr",
        "hu",
        "id",
        "it",
        "ja",
        "ka",
        "kk",
        "ko",
        "lt",
        "nl",
        "pl",
        "pt-BR",
        "ru",
        "sl",
        "sr",
        "sr-Latn",
        "sv",
        "te",
        "tr",
        "uk",
        "vi",
        "zh-Hans",
        "zh-Hant",
        "zh-Hans-u-co-stroke",
        "zh-Hant-u-co-pinyin",
        "de-u-co-phonebk",
    ] {
        let collator = Collator::new(locale);
        let mut words: Vec<String> = (0..50).rev().map(|i| format!("item {i}")).collect();
        collator.sort_by_key(&mut words, |w| w);
        let expected: Vec<String> = (0..50).map(|i| format!("item {i}")).collect();
        assert_eq!(words, expected, "{locale}");
    }
    // Sorting a permutation of any shape gives the order of `compare`.
    let collator = Collator::new("sv");
    let mut words: Vec<String> = (0..997u32).map(|i| format!("{}{}", ['å', 'a', 'z', 'ö', 'A'][(i % 5) as usize], i * 7 % 31)).collect();
    let mut expected = words.clone();
    expected.sort_by(|a, b| collator.compare(a, b));
    collator.sort_by_key(&mut words, |w| w);
    assert_eq!(words, expected);
}

#[cfg(feature = "collate")]
#[test]
fn tailorings_are_applied() {
    use nodalia_i18n::Collator;
    for (locale, sorted) in [
        ("da", ["z", "æ", "å"]),
        ("et", ["s", "z", "t"]),
        ("lt", ["i", "y", "j"]),
        ("tr", ["h", "ı", "i"]),
        ("ru", ["а", "б", "я"]),
        ("en", ["a", "y", "z"]),
    ] {
        let mut words = [sorted[2], sorted[0], sorted[1]];
        Collator::new(locale).sort_by_key(&mut words, |w| w);
        assert_eq!(words, sorted, "{locale}");
    }
}
