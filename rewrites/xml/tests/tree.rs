// SPDX-License-Identifier: MIT OR Apache-2.0
//! Building, searching and changing the tree, and the value conversions.

use nodalia_xml::{El, Local, Node, parse, value};

fn sample() -> El {
    parse(br#"<s:a p:id="7" id="8" s:only="o"><s:b n="1">x<c>y</c>z</s:b><t:b n="2"/><d><s:b n="3"/></d></s:a>"#).expect("parses")
}

#[test]
fn searching() {
    let a = sample();
    let n = |e: Option<&El>| e.and_then(|e| e.attr("n")).map(str::to_string);
    assert_eq!(n(a.child("t:b")).as_deref(), Some("2"));
    assert_eq!(n(a.child(Local("b"))).as_deref(), Some("1"));
    assert_eq!(n(a.child("b")), None);
    assert_eq!(a.children(Local("b")).count(), 2);
    assert_eq!(a.find_all(Local("b")).filter_map(|e| e.attr("n")).collect::<Vec<_>>(), ["1", "2", "3"]);
    assert_eq!(n(a.find("s:b")).as_deref(), Some("1"));
    assert_eq!(n(a.path(&["d", "s:b"])).as_deref(), Some("3"));
    assert_eq!(a.path(&["d", "nope"]), None);
    assert_eq!(a.path::<&str>(&[]).map(|e| e.name.as_str()), Some("s:a"));
    assert_eq!(a.child_attr(Local("b"), "n"), Some("1"));
    assert!(a.is(Local("a")) && a.is("s:a") && !a.is("a"));
    let order: Vec<&str> = a.descendants().map(|e| e.name.as_str()).collect();
    assert_eq!(order, ["s:b", "c", "t:b", "d", "s:b"]);
}

#[test]
fn attributes_by_name() {
    let a = sample();
    assert_eq!(a.attr("id"), Some("8"));
    assert_eq!(a.attr("p:id"), Some("7"));
    assert_eq!(a.attr("only"), None);
    assert_eq!(a.attr_or_plain("w:id"), Some("8"));
    assert_eq!(a.attr_or_plain("p:id"), Some("7"));
    assert_eq!(a.attr_or_plain("w:only"), None);
    assert_eq!(a.attr_local("id"), Some("8"), "the exact name first");
    assert_eq!(a.attr_local("only"), Some("o"));
    assert_eq!(a.attr_local("r:id"), Some("7"), "any prefixed id");
    assert!(a.has_attr("s:only") && !a.has_attr("only"));
}

#[test]
fn text_of_an_element_and_of_its_descendants() {
    let a = sample();
    let b = a.child("s:b").expect("b");
    assert_eq!(b.text(), "xz");
    assert_eq!(b.deep_text(), "xyz");
    assert_eq!(a.child_text("s:b").as_deref(), Some("xz"));
    assert_eq!(a.child_text("nope"), None);
    let cdata = El::new("e").with_text("1").with_node(Node::CData("2".into())).with_node(Node::Comment("no".into()));
    assert_eq!(cdata.text(), "12");
    assert_eq!(cdata.deep_text(), "12");
    assert_eq!(El::new("e").text(), "");
}

#[test]
fn building_and_changing() {
    let mut e = El::new("r").with_attr("a", 1).with_child(El::new("c")).with_text("t").with_node("u").with_node(String::from("v"));
    assert_eq!(e.to_xml(), r#"<r a="1"><c/>tuv</r>"#);
    e.set_attr("a", "2");
    e.set_attr("b", 3.5);
    assert_eq!(e.attrs, [("a".to_string(), "2".to_string()), ("b".to_string(), "3.5".to_string())]);
    assert_eq!(e.remove_attr("a").as_deref(), Some("2"));
    assert_eq!(e.remove_attr("a"), None);
    e.push(El::new("d"));
    for child in e.elements_mut() {
        child.set_attr("seen", true);
    }
    if let Some(c) = e.child_mut("c") {
        c.push("in");
    }
    assert_eq!(e.to_xml(), r#"<r b="3.5"><c seen="true">in</c>tuv<d seen="true"/></r>"#);
    assert_eq!(El::default().name, "");
    assert_eq!(e.node_count(), 7);
}

#[test]
fn numbers_and_booleans() {
    assert_eq!(value::to_u32(" 42 "), Some(42));
    assert_eq!(value::to_u32("-1"), None);
    assert_eq!(value::to_u32("4294967296"), None);
    assert_eq!(value::to_i32("-2147483648"), Some(i32::MIN));
    assert_eq!(value::to_i32("1.5"), None);
    assert_eq!(value::to_i64("+7"), Some(7));
    assert_eq!(value::to_i64(""), None);
    assert_eq!(value::to_f64(" -1.5e3 "), Some(-1500.0));
    for bad in ["NaN", "inf", "-infinity", "1e999", "", "1,5", "0x10"] {
        assert_eq!(value::to_f64(bad), None, "{bad}");
    }
    for yes in ["1", "true", "on", "t", " true "] {
        assert_eq!(value::to_bool(yes), Some(true), "{yes}");
    }
    for no in ["0", "false", "off", "f"] {
        assert_eq!(value::to_bool(no), Some(false), "{no}");
    }
    for other in ["", "TRUE", "True", "yes", "2"] {
        assert_eq!(value::to_bool(other), None, "{other}");
    }
    assert_eq!(value::to_i64_lossy("2.9"), Some(2));
    assert_eq!(value::to_i64_lossy("-2.9"), Some(-2));
    assert_eq!(value::to_i64_lossy("1e300"), Some(9_000_000_000_000_000_000));
    assert_eq!(value::to_i64_lossy("-1e300"), Some(-9_000_000_000_000_000_000));
    assert_eq!(value::to_i64_lossy("x"), None);
    assert_eq!(value::to_i64_lossy("NaN"), None);
    assert_eq!(value::to_i32_lossy("1e20"), Some(i32::MAX));
    assert_eq!(value::to_i32_lossy("-1e20"), Some(i32::MIN));
    assert_eq!(value::to_u32_lossy("-5.5"), Some(0));
    assert_eq!(value::to_u32_lossy("1e20"), Some(u32::MAX));
    let e = El::new("n").with_attr("u", "5").with_attr("i", "-5").with_attr("f", "0.5").with_attr("b", "off").with_attr("x", "x");
    assert_eq!(
        (e.attr_u32("u"), e.attr_i32("i"), e.attr_i64("i"), e.attr_f64("f"), e.attr_bool("b")),
        (Some(5), Some(-5), Some(-5), Some(0.5), Some(false))
    );
    assert_eq!((e.attr_u32("i"), e.attr_i32("x"), e.attr_bool("x"), e.attr_f64("nope")), (None, None, None, None));
    assert_eq!((e.flag("b", true), e.flag("x", true), e.flag("nope", false), e.flag("nope", true)), (false, true, false, true));
}

#[test]
fn a_very_deep_tree_built_in_code_does_not_use_the_stack() {
    let mut e = El::new("leaf").with_text("x");
    for _ in 0..200_000 {
        e = El::new("n").with_child(e);
    }
    assert_eq!(e.node_count(), 200_002);
    assert_eq!(e.deep_text(), "x");
    assert_eq!(e.find("leaf").map(|l| l.text().into_owned()).as_deref(), Some("x"));
    assert_eq!(e.descendants().count(), 200_000);
    assert!(e.to_xml().len() > 1_000_000);
    // Dropping (like cloning and comparing) does recurse, so a tree this deep is not dropped.
    // Parsed trees are bounded by `max_depth`.
    std::mem::forget(e);
}
