// SPDX-License-Identifier: MIT OR Apache-2.0
//! What a document reads as: text, references, encodings, lenient and strict reads, DOCTYPE.

use nodalia_xml::{Doctype, El, Error, Node, Options, UnknownEntity, entity, parse, to_utf8, unescape};

fn text(doc: &[u8]) -> String {
    parse(doc).expect("parses").text().into_owned()
}

fn attr(doc: &[u8]) -> String {
    parse(doc).expect("parses").attr("k").expect("attribute").to_string()
}

fn names(el: &El) -> Vec<&str> {
    el.elements().map(|e| e.name.as_str()).collect()
}

#[test]
fn a_small_document() {
    let root = parse(br#"<?xml version="1.0"?><!-- c --><r a='1' b="two"> x <c/><c n="2">y</c></r><!-- after -->"#).expect("parses");
    assert_eq!(root.name, "r");
    assert_eq!(root.attrs, [("a".to_string(), "1".to_string()), ("b".to_string(), "two".to_string())]);
    assert_eq!(root.children.len(), 3);
    assert_eq!(root.children.first(), Some(&Node::Text(" x ".into())));
    assert_eq!(names(&root), ["c", "c"]);
}

#[test]
fn predefined_and_numeric_references() {
    assert_eq!(text(b"<a>&amp;&lt;&gt;&quot;&apos;&#65;&#x42;&#x1F600;&#13;&#9;</a>"), "&<>\"'AB\u{1F600}\r\t");
    assert_eq!(attr(br#"<a k="&amp;&#10;&#13;&#9;&quot;"/>"#), "&\n\r\t\"");
    // Entity names are case-sensitive and references to characters XML cannot carry are unknown.
    for unknown in ["&AMP;", "&nbsp;", "&#0;", "&#1;", "&#xD800;", "&#x110000;", "&#;", "&#x;", "&#-1;", "&#99999999999;", "&;"] {
        let doc = format!("<a>1{unknown}2</a>");
        assert_eq!(text(doc.as_bytes()), "12", "{unknown}");
    }
    assert_eq!(entity("amp"), Some('&'));
    assert_eq!(entity("#x41"), Some('A'));
    assert_eq!(entity("#65"), Some('A'));
    assert_eq!(entity("nbsp"), None);
    assert_eq!(entity("#0"), None);
    assert_eq!(unescape("a &lt; b &amp;&amp; &nope; & c"), "a < b && &nope; & c");
}

#[test]
fn unknown_entities_by_policy() {
    let doc = b"<a k='x&nbsp;y'>1&nbsp;2</a>";
    let with = |unknown_entity| Options { unknown_entity, ..Options::default() }.parse(doc);
    let dropped = with(UnknownEntity::Drop).expect("drop");
    assert_eq!((dropped.text().as_ref(), dropped.attr("k")), ("12", Some("xy")));
    let kept = with(UnknownEntity::Literal).expect("literal");
    assert_eq!((kept.text().as_ref(), kept.attr("k")), ("1&nbsp;2", Some("x&nbsp;y")));
    assert!(matches!(with(UnknownEntity::Error), Err(Error::UnknownEntity { name, .. }) if name == "nbsp"));
    // The position is that of the reference.
    let strict = Options { unknown_entity: UnknownEntity::Error, ..Options::default() };
    assert!(matches!(strict.parse(b"<a>12&x;</a>"), Err(Error::UnknownEntity { at: 5, .. })));
}

#[test]
fn a_bare_ampersand_is_kept() {
    // XML 1.0 forbids it; it is kept as written, in strict reads too.
    for doc in [&b"<a>a & b</a>"[..], b"<a>AT&T</a>", b"<a>&</a>"] {
        let inner = std::str::from_utf8(&doc[3..doc.len() - 4]).expect("utf8");
        assert_eq!(text(doc), inner);
        assert_eq!(Options::default().strict().parse(doc).expect("strict").text(), inner);
    }
}

#[test]
fn line_ends_and_attribute_whitespace() {
    assert_eq!(text(b"<a>1\r\n2\r3\n4</a>"), "1\n2\n3\n4");
    assert_eq!(text(b"<a><![CDATA[1\r\n2\r3]]></a>"), "1\n2\n3");
    assert_eq!(attr(b"<a k=\"1\r\n2\r3\n4\t5\"/>"), "1 2 3 4 5");
}

#[test]
fn cdata_comments_and_instructions() {
    let doc = b"<a>1<![CDATA[<&>]]>2<!--c-->3<?pi  some data ?></a>";
    let plain = parse(doc).expect("parses");
    assert_eq!(plain.children, [Node::Text("1<&>23".into())]);
    let all = Options { cdata: true, comments: true, pis: true, ..Options::default() }.parse(doc).expect("parses");
    assert_eq!(
        all.children,
        [
            Node::Text("1".into()),
            Node::CData("<&>".into()),
            Node::Text("2".into()),
            Node::Comment("c".into()),
            Node::Text("3".into()),
            Node::Pi { target: "pi".into(), data: "some data ".into() },
        ]
    );
    // Only inside the root.
    let outside = Options { comments: true, pis: true, ..Options::default() }.parse(b"<?a?><!--b--><r/><?c?><!--d-->").expect("parses");
    assert!(outside.children.is_empty());
}

#[test]
fn blank_text_between_elements() {
    let doc = b"<a>\n  <b> </b>\n  <b>x <i/> y</b>\n</a>";
    let kept = parse(doc).expect("parses");
    assert_eq!(kept.children.len(), 5);
    let dropped = Options { drop_blank_text: true, ..Options::default() }.parse(doc).expect("parses");
    assert_eq!(dropped.children.len(), 2);
    let bs: Vec<&El> = dropped.elements().collect();
    // An element with no element children keeps its blank text; mixed content keeps real text.
    assert_eq!(bs.first().map(|b| b.text().into_owned()).as_deref(), Some(" "));
    assert_eq!(bs.get(1).map(|b| b.children.len()), Some(3));
}

#[test]
fn lenient_reads_repair() {
    let tree = |doc: &[u8]| parse(doc).expect("lenient").to_xml();
    assert_eq!(tree(b"<a><b>x</c></a>"), "<a><b>x</b></a>");
    assert_eq!(tree(b"</z><a></a>"), "<a/>");
    assert_eq!(tree(b"<a><b>x"), "<a><b>x</b></a>");
    assert_eq!(tree(b"<a/>junk<b/>"), "<a/>");
    assert_eq!(tree(b"<a></a><"), "<a/>");
    assert_eq!(tree(br#"<a x y=2 z="3"/>"#), r#"<a z="3"/>"#);
    assert_eq!(text(b"<a>1\xff2\xc3</a>"), "1\u{fffd}2\u{fffd}");
    // Repeated attributes are all kept, the first one found by name.
    let twice = parse(br#"<a k="1" k="2"/>"#).expect("lenient");
    assert_eq!(twice.attrs.len(), 2);
    assert_eq!(twice.attr("k"), Some("1"));
}

#[test]
fn strict_reads_refuse() {
    let strict = Options::default().strict();
    for doc in [
        &b"<a><b>x</c></a>"[..],
        b"</z><a/>",
        b"<a></a></a>",
        b"<a><b>x",
        b"<a/><b/>",
        b"<a/>junk",
        b"junk<a/>",
        b"<a x/>",
        b"<a y=2/>",
        br#"<a k="1" k="2"/>"#,
        br#"<a xmlns:p="u" xmlns:q="u" p:k="1" q:k="2"/>"#,
        b"<a>1\xff2</a>",
        b"<a k='\xff'/>",
        b"<a>&nbsp;</a>",
    ] {
        assert!(strict.parse(doc).is_err(), "{:?}", String::from_utf8_lossy(doc));
    }
    assert!(matches!(strict.parse(b"<a>12\xff</a>"), Err(Error::Encoding(5))));
    // Accepted: what is allowed around the root, and prefixes a fragment does not declare.
    for doc in [
        &b"<?xml version='1.0'?>\r\n<!-- c -->\n<a/>\n<!-- d --><?p?>\n"[..],
        b"<p:a q:k='1' r:k='2'/>",
        br#"<a xmlns:p="u" xmlns:q="v" p:k="1" q:k="2" k="3"/>"#,
    ] {
        assert!(strict.parse(doc).is_ok(), "{:?}", String::from_utf8_lossy(doc));
    }
}

#[test]
fn strict_end_tags_alone() {
    let opts = Options { strict_end_tags: true, ..Options::default() };
    assert!(opts.parse(b"<a><b></c></a>").is_err());
    assert!(opts.parse(b"<a><b>").is_err());
    // The rest stays lenient.
    assert_eq!(opts.parse(b"<a x>&nbsp;</a><b/>junk").map(|e| e.to_xml()), Ok("<a/>".into()));
}

#[test]
fn nothing_to_read() {
    for doc in [&b""[..], b"   ", b"<?xml version='1.0'?>", b"<!-- only -->", b"text only", b"</a>"] {
        assert_eq!(parse(doc), Err(Error::NoRoot), "{:?}", String::from_utf8_lossy(doc));
    }
}

#[test]
fn markup_that_cannot_be_read() {
    for doc in [&b"<a b='1"[..], b"<a><!-- x", b"<a><![CDATA[x", b"<a><?p", b"<a"] {
        assert!(matches!(parse(doc), Err(Error::Syntax { .. })), "{:?} {:?}", String::from_utf8_lossy(doc), parse(doc));
    }
}

#[test]
fn encodings() {
    let text = "<?xml version=\"1.0\" encoding=\"UTF-16\"?><a k='ñ'>€ \u{1F600}</a>";
    let units: Vec<u16> = text.encode_utf16().collect();
    let le: Vec<u8> = units.iter().flat_map(|u| u.to_le_bytes()).collect();
    let be: Vec<u8> = units.iter().flat_map(|u| u.to_be_bytes()).collect();
    let bom = |b: &[u8], rest: &[u8]| [b, rest].concat();
    for doc in [le.clone(), be.clone(), bom(&[0xff, 0xfe], &le), bom(&[0xfe, 0xff], &be), bom(&[0xef, 0xbb, 0xbf], text.as_bytes())] {
        assert_eq!(&*to_utf8(&doc), text.as_bytes());
        let root = Options::default().strict().parse(&doc).expect("reads");
        assert_eq!((root.attr("k"), root.text().into_owned()), (Some("ñ"), "€ \u{1F600}".to_string()));
    }
    assert!(matches!(to_utf8(text.as_bytes()), std::borrow::Cow::Borrowed(_)));
    // An unpaired surrogate becomes U+FFFD.
    let lone: Vec<u8> = [0x3c, 0x61, 0x3e, 0xd800, 0x3c, 0x2f, 0x61, 0x3e].iter().flat_map(|u: &u16| u.to_le_bytes()).collect();
    assert_eq!(parse(&lone).map(|e| e.text().into_owned()), Ok("\u{fffd}".into()));
    // The declared encoding is not consulted.
    assert_eq!(self::text_of(b"<?xml version='1.0' encoding='ISO-8859-1'?><a>\xc3\xa9</a>"), "é");
}

fn text_of(doc: &[u8]) -> String {
    parse(doc).expect("parses").text().into_owned()
}

#[test]
fn doctype_is_never_processed() {
    let bomb = br#"<!DOCTYPE a [<!ENTITY x "xxxxxxxx"><!ENTITY y "&x;&x;&x;&x;"><!ENTITY z SYSTEM "file:///etc/passwd">]><a>&y;&z;</a>"#;
    let external = br#"<!DOCTYPE a SYSTEM "http://example.invalid/a.dtd"><a/>"#;
    let tricky = br#"<!DOCTYPE a SYSTEM "a[1]>.dtd"><a/>"#;
    let plain = b"<!DOCTYPE a><a/>";
    let with = |doctype, doc: &[u8]| Options { doctype, ..Options::default() }.parse(doc);
    assert_eq!(with(Doctype::Ignore, bomb).map(|e| e.to_xml()), Ok("<a/>".into()));
    assert_eq!(with(Doctype::RejectInternalSubset, bomb), Err(Error::Doctype));
    assert_eq!(with(Doctype::Reject, bomb), Err(Error::Doctype));
    // A `[` inside a quoted identifier is not a subset.
    assert!(with(Doctype::Ignore, tricky).is_ok());
    assert_eq!(with(Doctype::Reject, tricky), Err(Error::Doctype));
    for doc in [&external[..], plain] {
        assert!(with(Doctype::Ignore, doc).is_ok());
        assert!(with(Doctype::RejectInternalSubset, doc).is_ok(), "{:?}", String::from_utf8_lossy(doc));
        assert_eq!(with(Doctype::Reject, doc), Err(Error::Doctype));
    }
    // Not a declaration: the same characters inside a comment or a CDATA section.
    let quoted = b"<!-- <!DOCTYPE x [ --><a><![CDATA[<!DOCTYPE y>]]></a>";
    assert!(with(Doctype::Reject, quoted).is_ok());
}
