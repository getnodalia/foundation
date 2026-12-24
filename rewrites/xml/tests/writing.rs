// SPDX-License-Identifier: MIT OR Apache-2.0
//! Escaping, serialising a tree and the streaming writer.

use nodalia_xml::{DECL, DECL_STANDALONE, El, Node, Writer, esc, esc_attr, is_name, is_xml_char, push_esc, push_esc_attr};

#[test]
fn declarations() {
    assert_eq!(DECL, "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n");
    assert_eq!(DECL_STANDALONE, "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>\n");
}

#[test]
fn escaping() {
    assert_eq!(esc("a<b>&\"'\t\n\r"), "a&lt;b&gt;&amp;\"'\t\n&#13;");
    assert_eq!(esc_attr("a<b>&\"'\t\n\r"), "a&lt;b&gt;&amp;&quot;'&#9;&#10;&#13;");
    // Characters XML 1.0 cannot carry are left out.
    assert_eq!(esc("a\0\u{1}\u{b}\u{c}\u{1f}\u{fffe}\u{ffff}b\u{7f}\u{85}"), "ab\u{7f}\u{85}");
    assert_eq!(esc_attr("\0x\u{8}"), "x");
    let mut out = String::from("> ");
    push_esc(&mut out, "<");
    push_esc_attr(&mut out, "\"");
    assert_eq!(out, "> &lt;&quot;");
}

#[test]
fn characters_and_names() {
    for c in ['\t', '\n', '\r', ' ', 'a', '\u{d7ff}', '\u{e000}', '\u{fffd}', '\u{10000}', '\u{10ffff}'] {
        assert!(is_xml_char(c), "{c:?}");
    }
    for c in ['\0', '\u{8}', '\u{b}', '\u{e}', '\u{1f}', '\u{fffe}', '\u{ffff}'] {
        assert!(!is_xml_char(c), "{c:?}");
    }
    for name in ["a", "_a", ":a", "a:b", "a-1.2", "ñ", "a·b", "a\u{300}", "\u{4e00}", "\u{10000}x"] {
        assert!(is_name(name), "{name:?}");
    }
    for name in ["", "1a", "-a", ".a", "a b", "a<", "a>", "a=", "a\"", "?:a", "\u{d7}", "\u{300}a", "a\u{37e}", "a/"] {
        assert!(!is_name(name), "{name:?}");
    }
}

#[test]
fn a_tree_on_one_line() {
    let tree = El::new("r")
        .with_attr("k", "<\"&\n")
        .with_child(El::new("e"))
        .with_text("<&>")
        .with_node(Node::CData("a]]>b".into()))
        .with_node(Node::Comment("fine".into()))
        .with_node(Node::Pi { target: "go".into(), data: "now".into() })
        .with_node(Node::Pi { target: "bare".into(), data: String::new() });
    let text = tree.to_xml();
    assert_eq!(text, "<r k=\"&lt;&quot;&amp;&#10;\"><e/>&lt;&amp;&gt;<![CDATA[a]]]]><![CDATA[>b]]><!--fine--><?go now?><?bare?></r>");
    let mut out = String::from("x");
    tree.write_xml(&mut out);
    assert_eq!(out, format!("x{text}"));
}

#[test]
fn what_cannot_be_written_is_left_out() {
    let tree = El::new("r")
        .with_attr("bad name", 1)
        .with_attr("?:u", 2)
        .with_attr("ok", 3)
        .with_child(El::new("?:unknown").with_child(El::new("inner")))
        .with_child(El::new("a><b"))
        .with_node(Node::Comment("a--b".into()))
        .with_node(Node::Comment("ends-".into()))
        .with_node(Node::Pi { target: "xml".into(), data: "v".into() })
        .with_node(Node::Pi { target: "t".into(), data: "a?>b".into() })
        .with_node(Node::Pi { target: "1t".into(), data: String::new() });
    assert_eq!(tree.to_xml(), r#"<r ok="3"/>"#);
    assert_eq!(El::new("").to_xml(), "");
}

#[test]
fn pretty_printing() {
    let tree = El::new("a")
        .with_child(El::new("b").with_child(El::new("c")))
        .with_child(El::new("d").with_text("t").with_child(El::new("e").with_child(El::new("f"))));
    assert_eq!(tree.to_xml_pretty("  "), "<a>\n  <b>\n    <c/>\n  </b>\n  <d>t<e><f/></e></d>\n</a>\n");
    assert_eq!(El::new("a").to_xml_pretty("\t"), "<a/>\n");
    let mut out = String::new();
    El::new("a").write_xml_pretty(&mut out, " ");
    assert_eq!(out, "<a/>\n");
}

#[test]
fn the_writer() {
    let mut w = Writer::document();
    w.open("a", &[("x", "1")]);
    w.tag("b").attr("n", 2).attr_opt("o", Some(3)).attr_opt("p", None::<u8>).attrs(&[("q", "<")]).empty();
    w.tag("c").text("t&");
    w.tag("d").open();
    w.text("u");
    w.cdata("<v>");
    w.close();
    w.empty("e", &[]);
    w.leaf("f", &[("g", "h")], "i");
    w.raw("<raw/>");
    w.tree(&El::new("t").with_text("x"));
    assert!(w.as_str().starts_with(DECL_STANDALONE));
    let text = w.finish();
    assert_eq!(
        text,
        format!(
            "{DECL_STANDALONE}<a x=\"1\"><b n=\"2\" o=\"3\" q=\"&lt;\"/><c>t&amp;</c><d>u<![CDATA[<v>]]></d><e/><f g=\"h\">i</f><raw/><t>x</t></a>"
        )
    );
}

#[test]
fn the_writer_closes_what_is_open() {
    let mut w = Writer::new();
    w.open("a", &[]);
    w.open("b", &[]);
    assert_eq!(w.finish(), "<a><b></b></a>");
    let mut w = Writer::new();
    w.close();
    w.empty("a", &[]);
    w.close();
    assert_eq!(w.into_bytes(), b"<a/>");
    let mut w = Writer::new();
    w.decl(false);
    w.doctype("plist");
    w.pi("app", "x");
    w.open("a", &[]);
    assert_eq!(String::from_utf8(w.into_bytes()).expect("utf8"), format!("{DECL}<!DOCTYPE plist>\n<?app x?>\n<a></a>"));
}

#[test]
fn the_pretty_writer() {
    let mut w = Writer::pretty("  ");
    w.decl(false);
    w.open("a", &[]);
    w.leaf("b", &[], "t");
    w.open("c", &[]);
    w.empty("d", &[]);
    w.close();
    let text = w.finish();
    assert!(text.starts_with(DECL), "{text:?}");
    assert_eq!(&text[DECL.len()..], "<a>\n  <b>t</b>\n  <c>\n    <d/>\n  </c>\n</a>\n");
}
