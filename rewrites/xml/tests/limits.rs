// SPDX-License-Identifier: MIT OR Apache-2.0
//! Every limit at its boundary, and the error it gives.

use nodalia_xml::{Error, Limits, Options};

fn with(limits: Limits) -> Options<'static> {
    Options::default().with_limits(limits)
}

#[test]
fn defaults() {
    let d = Limits::DEFAULT;
    assert_eq!(d, Limits::default());
    assert_eq!(
        (d.max_input, d.max_depth, d.max_nodes, d.max_elements, d.max_attrs, d.max_attrs_total),
        (256 << 20, 256, 2_000_000, usize::MAX, 1024, 4_000_000)
    );
}

#[test]
fn input_length() {
    let doc = b"<a>123</a>";
    let at = |max_input| with(Limits { max_input, ..Limits::DEFAULT }).parse(doc);
    assert!(at(doc.len()).is_ok());
    assert_eq!(at(doc.len() - 1), Err(Error::TooLarge(doc.len() - 1)));
}

#[test]
fn depth() {
    let nest = |n: usize| format!("{}{}", "<a>".repeat(n), "</a>".repeat(n));
    assert!(nodalia_xml::parse(nest(256).as_bytes()).is_ok());
    assert_eq!(nodalia_xml::parse(nest(257).as_bytes()), Err(Error::TooDeep(256)));
    let two = with(Limits { max_depth: 2, ..Limits::DEFAULT });
    assert!(two.parse(b"<a><b/><b/></a>").is_ok());
    assert_eq!(two.parse(b"<a><b><c/></b></a>"), Err(Error::TooDeep(2)));
    // Far past the limit: refused, without using the stack.
    assert_eq!(nodalia_xml::parse("<a>".repeat(200_000).as_bytes()), Err(Error::TooDeep(256)));
}

#[test]
fn nodes_and_elements() {
    // Three elements and two stretches of text.
    let doc = b"<a>x<b/>y<b/></a>";
    let nodes = |max_nodes| with(Limits { max_nodes, ..Limits::DEFAULT }).parse(doc);
    assert_eq!(nodes(5).map(|e| e.node_count()), Ok(5));
    assert_eq!(nodes(4), Err(Error::TooManyNodes(4)));
    let elements = |max_elements| with(Limits { max_elements, ..Limits::DEFAULT }).parse(doc);
    assert!(elements(3).is_ok());
    assert_eq!(elements(2), Err(Error::TooManyElements(2)));
    // Text in pieces (references, CDATA) is one node.
    assert_eq!(with(Limits { max_nodes: 2, ..Limits::DEFAULT }).parse(b"<a>1&amp;2<![CDATA[3]]>4</a>").map(|e| e.node_count()), Ok(2));
    // Kept CDATA, instructions and comments count.
    let kept = Options { cdata: true, pis: true, comments: true, ..Options::default() };
    let doc = b"<a><![CDATA[1]]><?p q?><!--c--></a>";
    assert_eq!(kept.with_limits(Limits { max_nodes: 4, ..Limits::DEFAULT }).parse(doc).map(|e| e.node_count()), Ok(4));
    assert_eq!(kept.with_limits(Limits { max_nodes: 3, ..Limits::DEFAULT }).parse(doc), Err(Error::TooManyNodes(3)));
}

#[test]
fn attributes() {
    let per_tag = |max_attrs| with(Limits { max_attrs, ..Limits::DEFAULT });
    assert!(per_tag(2).parse(br#"<a x="1" y="2"><b x="1" y="2"/></a>"#).is_ok());
    assert_eq!(per_tag(2).parse(br#"<a x="1" y="2" z="3"/>"#), Err(Error::TooManyAttrs(2)));
    // Declarations and malformed attributes count.
    assert_eq!(per_tag(1).parse(br#"<a xmlns:p="u" x="1"/>"#), Err(Error::TooManyAttrs(1)));
    assert_eq!(per_tag(1).parse(br#"<a x y/>"#), Err(Error::TooManyAttrs(1)));
    let total = |max_attrs_total| with(Limits { max_attrs_total, ..Limits::DEFAULT }).parse(br#"<a x="1"><b y="2"/><b z="3"/></a>"#);
    assert!(total(3).is_ok());
    assert_eq!(total(2), Err(Error::TooManyAttrsTotal(2)));
    // With expanded names in use, the declarations in scope are limited too.
    let nested = br#"<a xmlns:p="u"><b xmlns:q="v"><c xmlns:r="w"/></b></a>"#;
    let strict = Options::default().strict().with_limits(Limits { max_attrs: 2, ..Limits::DEFAULT });
    assert_eq!(strict.parse(nested), Err(Error::TooManyAttrs(2)));
    let local = Options::local().with_limits(Limits { max_attrs: 2, ..Limits::DEFAULT });
    assert!(local.parse(nested).is_ok() || local.parse(nested) == Err(Error::TooManyAttrs(2)));
}

#[test]
fn what_is_a_limit_and_what_the_messages_say() {
    let limits = [
        (Error::TooLarge(9), "the XML is larger than 9 bytes"),
        (Error::TooDeep(9), "XML elements are nested deeper than 9 levels"),
        (Error::TooManyNodes(9), "the XML holds more than 9 nodes"),
        (Error::TooManyElements(9), "the XML holds more than 9 elements"),
        (Error::TooManyAttrs(9), "an XML element has more than 9 attributes"),
        (Error::TooManyAttrsTotal(9), "the XML holds more than 9 attributes"),
    ];
    for (e, text) in limits {
        assert!(e.is_limit(), "{e:?}");
        assert_eq!(e.to_string(), text);
    }
    let others = [
        (Error::Doctype, "the XML has a document type declaration, which is not accepted"),
        (Error::UnknownEntity { at: 3, name: "nbsp".into() }, "the entity `&nbsp;` at byte 3 is not defined"),
        (Error::Encoding(4), "the XML is not valid UTF-8 at byte 4"),
        (Error::Syntax { at: 5, msg: "m".into() }, "malformed XML at byte 5: m"),
        (Error::NoRoot, "the XML has no root element"),
    ];
    for (e, text) in others {
        assert!(!e.is_limit(), "{e:?}");
        assert_eq!(e.to_string(), text);
        let _: &dyn std::error::Error = &e;
    }
}
