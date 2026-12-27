// SPDX-License-Identifier: MIT OR Apache-2.0
//! Qualified, local and canonical names.

use nodalia_xml::{Canonical, Local, NsName, Options, Scope, XML_NS};

const DOC: &[u8] = br#"<x:doc xmlns:x="urn:main" xmlns="urn:def" xmlns:o="urn:other" o:a="1" b="2" xml:space="preserve"><p x:c="3"/><o:q/><none xmlns=""/><u:undeclared u:k="4"/></x:doc>"#;

#[test]
fn as_written_and_local() {
    let written = Options::default().parse(DOC).expect("parses");
    assert_eq!(written.name, "x:doc");
    assert_eq!((written.prefix(), written.local()), ("x", "doc"));
    assert_eq!(written.attrs.len(), 6);
    let decls: Vec<(&str, &str)> = written.ns_decls().collect();
    assert_eq!(decls, [("x", "urn:main"), ("", "urn:def"), ("o", "urn:other")]);
    let local = Options::local().parse(DOC).expect("parses");
    assert_eq!(local.name, "doc");
    assert_eq!(local.attrs.iter().map(|(k, _)| k.as_str()).collect::<Vec<_>>(), ["a", "b", "space"]);
    let names: Vec<&str> = local.elements().map(|e| e.name.as_str()).collect();
    assert_eq!(names, ["p", "q", "none", "undeclared"]);
    assert_eq!(local.ns_decls().count(), 0);
}

#[test]
fn canonical_prefixes() {
    let table = [("m", "urn:main"), ("d", "urn:def"), ("m", "urn:strict-main")];
    let canon = Canonical::new(&table);
    assert_eq!(canon.unknown, "?");
    assert_eq!(canon.prefix("urn:main"), "m");
    assert_eq!(canon.prefix("urn:strict-main"), "m");
    assert_eq!(canon.prefix("urn:nope"), "?");
    assert_eq!(canon.prefix(XML_NS), "xml");
    let root = Options::canonical(&canon).parse(DOC).expect("parses");
    assert_eq!(root.name, "m:doc");
    assert_eq!(root.attrs, [("?:a", "1"), ("b", "2"), ("xml:space", "preserve")].map(|(k, v)| (k.to_string(), v.to_string())));
    let names: Vec<&str> = root.elements().map(|e| e.name.as_str()).collect();
    assert_eq!(names, ["d:p", "?:q", "none", "undeclared"]);
    assert_eq!(root.child("d:p").and_then(|p| p.attr("m:c")), Some("3"));
    // A vocabulary's own namespace can be read without a prefix.
    let bare = [("", "urn:main")];
    assert_eq!(Options::canonical(&Canonical::new(&bare)).parse(DOC).map(|r| r.name), Ok("doc".into()));
    // A declaration goes out of scope with its element.
    let doc = br#"<a><b xmlns:p="urn:main"><p:c/></b><p:d/></a>"#;
    let root = Options::canonical(&canon).parse(doc).expect("parses");
    assert!(root.find("m:c").is_some());
    assert!(root.child("d").is_some());
}

#[test]
fn hooks_override_prefixes_and_rewrite_values() {
    let table = [("w", "urn:w")];
    let element = |name: &NsName<'_>| (name.local == "r" && name.parent == Some("w:math")).then_some("m");
    let value = |el: &str, attr: &str, v: &str, scope: &Scope<'_>| {
        (el == "w:choice" && attr == "requires").then(|| scope.uri(v).unwrap_or("none").to_string())
    };
    let canon = Canonical { element: Some(&element), attr_value: Some(&value), ..Canonical::new(&table) };
    let doc = br#"<w:math xmlns:w="urn:w" xmlns:ext="urn:ext"><w:r/><w:p><w:r/></w:p><w:choice requires="ext" other="ext"/><w:choice requires="zz"/><w:choice requires="xml"/></w:math>"#;
    let root = Options::canonical(&canon).parse(doc).expect("parses");
    let names: Vec<&str> = root.elements().map(|e| e.name.as_str()).collect();
    assert_eq!(names, ["m:r", "w:p", "w:choice", "w:choice", "w:choice"]);
    assert_eq!(root.path(&["w:p", "w:r"]).map(|e| e.name.as_str()), Some("w:r"));
    let choices: Vec<_> = root.children("w:choice").collect();
    assert_eq!(choices.first().and_then(|c| c.attr("requires")), Some("urn:ext"));
    assert_eq!(choices.first().and_then(|c| c.attr("other")), Some("ext"));
    assert_eq!(choices.get(1).and_then(|c| c.attr("requires")), Some("none"));
    assert_eq!(choices.get(2).and_then(|c| c.attr("requires")), Some(XML_NS));
    assert!(root.child(Local("r")).is_some());
}

#[test]
fn element_hooks_follow_namespace_aliases_and_the_remapped_parent() {
    let table = [("wp", "urn:drawing")];
    let element = |name: &NsName<'_>| match (name.prefix, name.local, name.parent) {
        ("wp", "shape", _) => Some("wps"),
        ("?", "story", Some("wps:shape")) if name.uri == "urn:extension" => Some("w"),
        _ => None,
    };
    let canon = Canonical { element: Some(&element), ..Canonical::new(&table) };
    let options = Options::canonical(&canon);
    for input in [
        r#"<d:shape xmlns:d="urn:drawing" xmlns:x="urn:extension"><x:story/></d:shape>"#,
        r#"<shape xmlns="urn:drawing" xmlns:w="urn:extension"><w:story/></shape>"#,
    ] {
        let root = options.parse(input.as_bytes()).expect("aliased document");
        assert_eq!(root.name, "wps:shape");
        assert!(root.child("w:story").is_some());
        let mut events = options.events(input.as_bytes());
        assert!(matches!(events.next(), Ok(Some(nodalia_xml::Event::Start { name, .. })) if name == "wps:shape"));
        assert!(matches!(events.next(), Ok(Some(nodalia_xml::Event::Start { name, .. })) if name == "w:story"));
    }

    // Spelling a foreign prefix "wp" must not opt into the drawing vocabulary.
    let foreign = options.parse(br#"<wp:shape xmlns:wp="urn:foreign"/>"#).expect("foreign element");
    assert_eq!(foreign.name, "?:shape");
}
