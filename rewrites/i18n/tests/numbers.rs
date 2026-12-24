// SPDX-License-Identifier: MIT OR Apache-2.0
//! Writing and reading numbers with CLDR's symbols, and file sizes.

mod fixture;
use fixture::*;
use nodalia_i18n::{Digits, FileSize, Format, Lang, NumberError, Region, SizeUnit, parse_number, strip_isolates};

#[test]
fn integers() {
    let at = |tag: &str, n: i64| Format::from_tag(tag).integer(n);
    assert_eq!(at("en-US", 1_234_567), "1,234,567");
    assert_eq!(at("de-DE", -1_234_567), "-1.234.567");
    assert_eq!(at("fr-FR", 1_234_567), "1\u{202f}234\u{202f}567");
    assert_eq!(at("en-IN", 123_456_789), "12,34,56,789");
    assert_eq!(at("es-ES", 1234), "1234", "Spanish groups from five digits");
    assert_eq!(at("es-ES", 12345), "12.345");
    assert_eq!(at("de-CH", 12345), "12'345");
    assert_eq!(at("ar-EG", 1234), "١٬٢٣٤");
    assert_eq!(at("fa-IR", 12), "۱۲");
    assert_eq!(at("xx", 1234), "1,234");
    assert_eq!(Format::from_tag("en").integer(u64::MAX), "18,446,744,073,709,551,615");
    assert_eq!(Format::from_tag("en").integer(i128::MIN).len(), "-170,141,183,460,469,231,731,687,303,715,884,105,728".len());
}

#[test]
fn decimals() {
    let en = Format::from_tag("en-US");
    let de = Format::from_tag("de-DE");
    assert_eq!(en.number(1234.5678, 2), "1,234.57");
    assert_eq!(de.number(1234.5678, 2), "1.234,57");
    assert_eq!(en.number(1.0, 3), "1.000");
    assert_eq!(en.number(0.125, 2), "0.12", "ties go to the even digit of the binary value");
    assert_eq!(en.number(-0.0, 1), "0.0");
    assert_eq!(en.number(-0.04, 1), "0.0");
    assert_eq!(en.number(-1.5, 0), "-2");
    assert_eq!(en.number(f64::INFINITY, 2), "∞");
    assert_eq!(en.number(f64::NEG_INFINITY, 2), "-∞");
    assert_eq!(en.number(f64::NAN, 2), "NaN");
    assert_eq!(en.number_ungrouped(1920.0, 0), "1920");
    assert_eq!(de.number_ungrouped(1234.5, 1), "1234,5");
    assert_eq!(Format::from_tag("ar-EG").number_ungrouped(1920.0, 0), "١٩٢٠");
    assert!(en.number(1e300, 0).len() > 300);
}

#[test]
fn percentages() {
    let at = |tag: &str| Format::from_tag(tag).percent(0.5, 0);
    assert_eq!(at("en-US"), "50%");
    assert_eq!(at("de-DE"), "50\u{a0}%");
    assert_eq!(at("fr-FR"), "50\u{a0}%");
    assert_eq!(at("tr-TR"), "%50");
    assert_eq!(at("es-ES"), "50\u{a0}%");
    assert!(at("ar-EG").starts_with("٥٠"));
    assert_eq!(Format::from_tag("en").percent(-0.125, 1), "-12.5%");
    assert_eq!(Format::from_tag("en").percent(f64::NAN, 0), "NaN%");
}

#[test]
fn system_separators_replace_the_locales() {
    let mut r = Region::from_tag("en-US");
    r.decimal = Some(';');
    r.grouping = Some(Some('_'));
    assert_eq!(Format::new(&r, Digits::Locale).number(1234.5, 1), "1_234;5");
    r.grouping = Some(None);
    assert_eq!(Format::new(&r, Digits::Locale).number(1234.5, 1), "1234;5");
    let latin = Format::new(&Region::from_tag("ar-EG"), Digits::Latin);
    assert_eq!(latin.number(1234.5, 1), "1,234.5");
    assert_eq!(Digits::default(), Digits::Locale);
}

#[test]
fn reading_numbers() {
    for (tag, text, value) in [
        ("en-US", "1,234.5", 1234.5),
        ("en-US", " -1,234 ", -1234.0),
        ("en-US", "−2.5", -2.5),
        ("en-US", "+3", 3.0),
        ("en-US", ".5", 0.5),
        ("en-US", "5.", 5.0),
        ("en-US", "1234567.25", 1234567.25),
        ("de-DE", "1.234,5", 1234.5),
        ("de-DE", "1,5", 1.5),
        ("fr-FR", "1 234,5", 1234.5),
        ("fr-FR", "1\u{202f}234,5", 1234.5),
        ("de-CH", "1’234.5", 1234.5),
        ("de-CH", "1'234.5", 1234.5),
        ("en-IN", "12,34,567", 1234567.0),
        ("ar-EG", "١٬٢٣٤٫٥", 1234.5),
        ("en-US", "١٢٣", 123.0),
        ("en-US", "１２３", 123.0),
        ("fa-IR", "۱۲٫۵", 12.5),
        ("en-US", "\u{200e}-5\u{200f}", -5.0),
        // A single mark that cannot be grouping is the decimal mark, whichever it is.
        ("en-US", "3,5", 3.5),
        ("de-DE", "3.5", 3.5),
        ("en-US", "1,234", 1234.0),
        ("de-DE", "1.234", 1234.0),
    ] {
        assert_eq!(parse_number(text, tag), Ok(value), "{tag} {text:?}");
        assert_eq!(Format::from_tag(tag).parse(text), Ok(value), "{tag} {text:?}");
    }
    for (tag, text, error) in [
        ("en", "", NumberError::Empty),
        ("en", "  - ", NumberError::Empty),
        ("en", "12a", NumberError::Unexpected('a')),
        ("en", "1e5", NumberError::Unexpected('e')),
        ("en", "--1", NumberError::Unexpected('-')),
        ("en", "1 + 1", NumberError::Unexpected('+')),
        ("en", "1١", NumberError::MixedDigits),
        ("en", "1.234,5", NumberError::Separator),
        ("de", "1,2.5", NumberError::Separator),
        ("en", "1,23,4", NumberError::Separator),
        ("en", "0,123.5", NumberError::Separator),
        ("en", "1.2.3", NumberError::Separator),
        ("en", ",", NumberError::Separator),
        ("en", "..", NumberError::Separator),
    ] {
        assert_eq!(parse_number(text, tag), Err(error), "{tag} {text:?}");
    }
    assert_eq!(parse_number(&"9".repeat(400), "en"), Err(NumberError::TooLarge));
    assert!(parse_number(&"9".repeat(1_000_000), "en").is_err());
}

#[test]
fn error_messages() {
    for (e, text) in [
        (NumberError::Empty, "no digits"),
        (NumberError::Unexpected('x'), "unexpected character 'x'"),
        (NumberError::MixedDigits, "digits from more than one script"),
        (NumberError::Separator, "misplaced or ambiguous decimal or grouping mark"),
        (NumberError::TooLarge, "number too large"),
    ] {
        assert_eq!(e.to_string(), text);
        let _: &dyn std::error::Error = &e;
    }
}

#[test]
fn written_numbers_read_back() {
    for tag in ["en-US", "de-DE", "fr-FR", "es-ES", "en-IN", "de-CH", "ar-EG", "fa-IR", "bn-BD", "my-MM", "ja-JP", "pt-BR", "ru-RU", "it-IT", "C"] {
        let f = Format::from_tag(tag);
        for value in [0.0, 1.0, -1.0, 12.5, 999.99, 1000.0, -1234567.25, 1e12] {
            let text = f.number(value, 2);
            assert_eq!(f.parse(&text), Ok(value), "{tag} {text:?}");
        }
    }
}

#[test]
fn file_sizes() {
    let t = i18n();
    t.set_format(Format::from_tag("en"));
    let en = |bytes, style| strip_isolates(&t.file_size(Lang::EN, bytes, style));
    for (bytes, text) in [
        (0, "0 bytes"),
        (1, "1 byte"),
        (1023, "1,023 bytes"),
        (1024, "1.0 KB"),
        (1536, "1.5 KB"),
        (1_048_575, "1.0 MB"),
        (1_048_576, "1.0 MB"),
        (5 << 30, "5.0 GB"),
        (3 << 40, "3.0 TB"),
        (u64::MAX, "16,777,216.0 TB"),
    ] {
        assert_eq!(en(bytes, FileSize::BINARY), text, "{bytes}");
    }
    assert_eq!(en(1536, FileSize::IEC), "1.5 KiB");
    assert_eq!(en(1500, FileSize::DECIMAL), "1.5 KB");
    assert_eq!(en(999_999, FileSize::DECIMAL), "1.0 MB");
    assert_eq!(en(1500, FileSize::BINARY.decimals(2)), "1.46 KB");
    assert_eq!(en(1500, FileSize::BINARY.unit_decimals(SizeUnit::Kilo, 0)), "1 KB");
    assert_eq!(en(512, FileSize::BINARY.byte_symbol()), "512 B");
    assert_eq!(en(1, FileSize::BINARY.smallest(SizeUnit::Kilo)), "0.1 KB");
    assert_eq!(en(0, FileSize::BINARY.smallest(SizeUnit::Kilo)), "0.0 KB");
    assert_eq!(en(1, FileSize::BINARY.smallest(SizeUnit::Mega).decimals(0)), "1 MB");
    assert_eq!(en(3 << 30, FileSize::BINARY.largest(SizeUnit::Mega)), "3,072.0 MB");
    let whole = FileSize::DECIMAL.whole_from(10);
    assert_eq!(en(9_500_000, whole), "9.5 MB");
    assert_eq!(en(9_960_000, whole), "10 MB");
    assert_eq!(en(12_300_000, whole), "12 MB");
    // Bounds that cross: the largest wins nothing odd, no panic.
    let _ = en(5000, FileSize::BINARY.smallest(SizeUnit::Tera).largest(SizeUnit::Kilo));
    let _ = en(5000, FileSize::BINARY.decimals(255));
}

#[test]
fn file_sizes_and_measures_are_translated() {
    let t = i18n();
    t.set_format(Format::from_tag("es-ES"));
    let es = lang(&t, "es");
    assert_eq!(t.file_size(es, 1536, FileSize::BINARY), "1,5 kB");
    assert_eq!(t.file_size(es, 2, FileSize::BINARY), "2 bytes");
    assert_eq!(t.file_size(es, 2 << 30, FileSize::BINARY), "2,0 GB", "no row: the English unit");
    assert_eq!(t.measure(es, 1920.0, 0, "{n} px"), "1920 píxeles");
    assert_eq!(t.measure(es, 3.25, 1, "{n} dB"), "3,2 dB");
    assert_eq!(t.measure(Lang::EN, 3.0, 0, "{n} dB"), "3 dB");
    assert_eq!(t.measure(lang(&t, "he"), 3.0, 0, "{n} dB"), "3 dB");
}
