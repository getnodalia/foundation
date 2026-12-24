// SPDX-License-Identifier: MIT OR Apache-2.0
//! The small DTD checker: element declarations, content models and required attributes.

use nodalia_xml::dtd::{self, Problem};

const DTD: &str = r##"
<!-- a book -->
<!ENTITY % inline "#PCDATA | em">
<!ELEMENT book (title, chapter+, appendix?)>
<!ATTLIST book lang CDATA #REQUIRED year CDATA #IMPLIED>
<!ELEMENT title (#PCDATA)>
<!ELEMENT chapter (title, (para | list)*)>
<!ELEMENT para (%inline;)*>
<!ELEMENT em (#PCDATA)>
<!ELEMENT list (item+)>
<!ELEMENT item (#PCDATA)>
<!ELEMENT appendix ANY>
<!ELEMENT br EMPTY>
"##;

fn check(xml: &str) -> Vec<Problem> {
    dtd::validate(&dtd::parse(DTD).expect("dtd"), xml)
}

fn messages(xml: &str) -> Vec<(String, String)> {
    check(xml).into_iter().map(|p| (p.path, p.message)).collect()
}

#[test]
fn declared_elements() {
    let dtd = dtd::parse(DTD).expect("dtd");
    let mut names: Vec<&str> = dtd.element_names().collect();
    names.sort_unstable();
    assert_eq!(names, ["appendix", "book", "br", "chapter", "em", "item", "list", "para", "title"]);
}

#[test]
fn a_valid_document() {
    let xml = r#"<book lang="es"><title>T &amp; U</title><chapter><title>1</title><para>a <em>b</em> c</para><list><item/></list></chapter><appendix><br/>x</appendix></book>"#;
    assert_eq!(check(xml), []);
}

#[test]
fn what_is_wrong_is_said_with_its_path() {
    let got = messages(r#"<book><title>T</title></book>"#);
    assert!(got.iter().any(|(p, m)| p == "book" && m.contains("`lang`")), "{got:?}");
    assert!(got.iter().any(|(_, m)| m.starts_with("`book` contains title")), "{got:?}");
    let got = messages(r#"<book lang="x"><title/><chapter><title/><zz/></chapter></book>"#);
    assert!(got.iter().any(|(p, m)| p.starts_with("book/chapter") && m == "`zz` isn't declared in the DTD"), "{got:?}");
    let got = messages(r#"<book lang="x"><title><br>no</br></title><chapter><title/></chapter></book>"#);
    assert!(got.iter().any(|(_, m)| m == "`br` isn't allowed in `title`"), "{got:?}");
    assert!(got.iter().any(|(_, m)| m == "`br` should be empty"), "{got:?}");
    let got = messages(r#"<book lang="x">loose<title/><chapter><title/></chapter></book>"#);
    assert!(got.iter().any(|(_, m)| m == "`book` can't contain text"), "{got:?}");
    let got = messages("<book");
    assert!(got.iter().any(|(_, m)| m.starts_with("not well-formed XML")), "{got:?}");
    let got = messages(r#"<book lang="x"><title>&nope;</title><chapter><title/></chapter></book>"#);
    assert!(got.iter().any(|(_, m)| m.contains("&nope;")), "{got:?}");
    // Siblings of the same name are numbered in the path.
    let got = messages(r#"<book lang="x"><title/><chapter><title/></chapter><chapter><title/><zz/></chapter></book>"#);
    assert!(got.iter().any(|(p, _)| p.contains("chapter[2]")), "{got:?}");
}

#[test]
fn bad_declarations_are_errors() {
    for bad in ["", "<!ELEMENT a (b", "<!-- open", "<!ELEMENT a (b, c | d)>", "<!ATTLIST a b CDATA #IMPLIED>"] {
        assert!(dtd::parse(bad).is_err(), "{bad:?}");
    }
    let deep = format!("<!ELEMENT a {}b{}>", "(".repeat(5_000), ")".repeat(5_000));
    assert!(dtd::parse(&deep).is_err());
    assert!(dtd::parse(&" ".repeat((1 << 20) + 1)).is_err());
    let cycle = r#"<!ENTITY % a "%b;"><!ENTITY % b "%a;"><!ELEMENT r (%a;)>"#;
    assert!(dtd::parse(cycle).is_err());
}

#[test]
fn hostile_content_models_finish() {
    // Exponential for a backtracking matcher.
    let dtd = dtd::parse("<!ELEMENT a ((b?, b?, b?, b?, b?, b?, b?, b?)*, c)><!ELEMENT b EMPTY><!ELEMENT c EMPTY>").expect("dtd");
    let xml = format!("<a>{}</a>", "<b/>".repeat(20_000));
    assert!(!dtd::validate(&dtd, &xml).is_empty());
    let deep = "<a>".repeat(100_000);
    assert!(!dtd::validate(&dtd, &deep).is_empty());
}
