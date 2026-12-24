// SPDX-License-Identifier: MIT OR Apache-2.0
//! Shapes that would cost the square of their size in a careless reader or checker.

use std::fmt::Write as _;

use nodalia_xml::{Options, dtd};

#[test]
fn a_run_of_percent_signs_in_a_dtd() {
    let src = format!("<!ELEMENT a (b)><!ELEMENT b EMPTY><!ELEMENT c {}>{}", "%".repeat(200_000), "%".repeat(200_000));
    assert!(dtd::parse(&src).is_err());
    let between = format!("<!ELEMENT a EMPTY>{}", "%".repeat(400_000));
    assert!(dtd::parse(&between).is_ok());
}

#[test]
fn many_required_attributes() {
    let mut src = String::from("<!ELEMENT r ANY><!ELEMENT a EMPTY><!ATTLIST a");
    for i in 0..30_000 {
        let _ = write!(src, " k{i} CDATA #REQUIRED");
    }
    src.push('>');
    let dtd = dtd::parse(&src).expect("dtd");
    let xml = format!("<r>{}</r>", "<a/>".repeat(50_000));
    let problems = dtd::validate(&dtd, &xml);
    assert!(!problems.is_empty() && problems.len() <= 1_000);
}

#[test]
fn a_large_model_checked_many_times() {
    let names = (0..60_000).map(|i| format!("n{i}?")).collect::<Vec<_>>().join(",");
    let dtd = dtd::parse(&format!("<!ELEMENT r ANY><!ELEMENT a ({names})>")).expect("dtd");
    let xml = format!("<r>{}</r>", "<a/>".repeat(50_000));
    assert!(!dtd::validate(&dtd, &xml).is_empty());
}

#[test]
fn long_names_nested_deeply() {
    let name = "n".repeat(20_000);
    let dtd = dtd::parse(&format!("<!ELEMENT {name} ANY><!ELEMENT a EMPTY>")).expect("dtd");
    let open = format!("<{name}>").repeat(200);
    let xml = format!("{open}{}{}", "<a/>".repeat(50_000), format!("</{name}>").repeat(200));
    assert_eq!(dtd::validate(&dtd, &xml), []);
}

#[test]
fn a_long_namespace_under_two_prefixes() {
    let uri = "u".repeat(1 << 20);
    let tags = "<b p:k='1' q:l='2'/>".repeat(20_000);
    let doc = format!("<a xmlns:p='{uri}' xmlns:q='{uri}'>{tags}</a>");
    let strict = Options::default().strict();
    assert!(strict.parse(doc.as_bytes()).is_ok());
    let twice = format!("<a xmlns:p='{uri}' xmlns:q='{uri}' p:k='1' q:k='2'/>");
    assert!(strict.parse(twice.as_bytes()).is_err());
}
