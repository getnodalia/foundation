// SPDX-License-Identifier: MIT OR Apache-2.0
//! Formatting regions from locale tags (BCP 47 and POSIX), and the Unicode extensions.

use nodalia_i18n::{Format, HourCycle, Measurement, Paper, Region};

fn summary(r: &Region) -> (String, Measurement, Paper) {
    (r.numbers.clone(), r.measurement, r.paper)
}

#[test]
fn tags() {
    use Measurement::{Metric, Us};
    use Paper::{A4, Letter};
    for (tag, numbers, measurement, paper) in [
        ("", "en-US", Us, Letter),
        ("en", "en-US", Us, Letter),
        ("en_GB.UTF-8", "en-GB", Metric, A4),
        ("de_AT.UTF-8@euro", "de-AT", Metric, A4),
        ("pl-PL", "pl-PL", Metric, A4),
        ("de", "de", Metric, A4),
        ("es-MX", "es-MX", Metric, Letter),
        ("fr-CA", "fr-CA", Metric, Letter),
        ("en-LR", "en-LR", Us, A4),
        ("my-MM", "my-MM", Us, A4),
        ("sr-Latn-RS", "sr-Latn-RS", Metric, A4),
        ("sr_RS@latin", "sr-Latn-RS", Metric, A4),
        ("zh-Hans-CN", "zh-Hans-CN", Metric, A4),
        ("es-419", "es-419", Metric, A4),
        ("!!!", "en-US", Us, Letter),
    ] {
        assert_eq!(summary(&Region::from_tag(tag)), (numbers.to_string(), measurement, paper), "{tag:?}");
    }
    assert_eq!(Region::default(), Region::from_tag("en-US"));
    let d = Region::default();
    assert_eq!((d.decimal, d.grouping, d.hour_cycle), (None, None, None));
    assert_eq!(d.time, "en-US");
}

#[test]
fn the_c_locale() {
    for tag in ["C", "POSIX", "C.UTF-8"] {
        let r = Region::from_tag(tag);
        assert_eq!((r.measurement, r.paper), (Measurement::Metric, Paper::A4), "{tag}");
        assert_eq!(Format::new(&r, Default::default()).number(1234567.5, 1), "1234567.5", "{tag}");
    }
}

#[test]
fn unicode_extensions() {
    let r = Region::from_tag("en-US-u-ms-metric");
    assert_eq!((r.measurement, r.paper), (Measurement::Metric, Paper::Letter));
    assert_eq!(Region::from_tag("en-GB-u-ms-ussystem").measurement, Measurement::Us);
    assert_eq!(Region::from_tag("en-GB-u-ms-uksystem").measurement, Measurement::Metric);
    assert_eq!(Region::from_tag("en-US-u-hc-h23").hour_cycle, Some(HourCycle::H23));
    assert_eq!(Region::from_tag("de-DE-u-hc-h12").hour_cycle, Some(HourCycle::H12));
    let r = Region::from_tag("en_US@rg=plzzzz");
    assert_eq!((r.measurement, r.paper), (Measurement::Metric, Paper::A4));
    let r = Region::from_tag("ar-EG-u-nu-latn");
    assert!(r.numbers.contains("-u-nu-latn"), "{}", r.numbers);
    assert_eq!(Format::new(&r, Default::default()).integer(123), "123");
    assert_eq!(Format::from_tag("en-US-u-nu-arab").integer(123), "١٢٣");
}

#[test]
fn settings() {
    // A saved setting is a locale tag.
    assert_eq!(Region::from_setting("de-CH").numbers, "de-CH");
    let system = Region::system();
    for empty in ["", "system", "  "] {
        let r = Region::from_setting(empty);
        assert!(r == system || r == Region::from_tag(empty), "{empty:?}: {r:?}");
    }
}

#[test]
fn long_and_hostile_tags() {
    for tag in [&"a".repeat(1_000_000), &"en-u-".repeat(10_000), "en@@@=;=;", "en_US@rg=", "en-u-", "-u-ms-metric", "\0_\0"] {
        let r = Region::from_tag(tag);
        assert!(!r.numbers.is_empty() && r.numbers.len() < 128, "{}", r.numbers);
        let _ = Format::new(&r, Default::default()).integer(5);
    }
}
