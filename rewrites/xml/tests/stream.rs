// SPDX-License-Identifier: MIT OR Apache-2.0
//! Streaming repeated elements, the pull reader and the first start tag.

use nodalia_xml::{El, Error, Event, Limits, Local, Options};

fn rows(opts: &Options<'_>, doc: &[u8], split: &[&str]) -> (Vec<String>, Result<El, Error>) {
    let mut seen = Vec::new();
    let root = opts.parse_streaming(doc, split, |el| {
        seen.push(el.to_xml());
        Ok::<(), Error>(())
    });
    (seen, root)
}

#[test]
fn elements_are_handed_out_and_left_out_of_the_tree() {
    let doc = br#"<s><cols><col/></cols><data><row r="1"><c/></row>t<row r="2"/></data></s>"#;
    let (seen, root) = rows(&Options::default(), doc, &["row"]);
    assert_eq!(seen, [r#"<row r="1"><c/></row>"#, r#"<row r="2"/>"#]);
    assert_eq!(root.map(|r| r.to_xml()), Ok("<s><cols><col/></cols><data>t</data></s>".into()));
    let (seen, _) = rows(&Options::default(), doc, &["col", "row"]);
    assert_eq!(seen.len(), 3);
    let (seen, root) = rows(&Options::default(), doc, &[]);
    assert!(seen.is_empty());
    assert_eq!(root.map(|r| r.node_count()), Ok(8));
}

#[test]
fn split_depth() {
    let doc = b"<r><x/><a><x/><b><x/></b></a></r>";
    let at = |split_depth| rows(&Options { split_depth, ..Options::default() }, doc, &["x"]).0.len();
    assert_eq!((at(0), at(1), at(2), at(3), at(9)), (0, 1, 2, 3, 3));
    // The root itself is never handed out.
    let (seen, root) = rows(&Options::default(), b"<x><x/></x>", &["x"]);
    assert_eq!((seen.len(), root.map(|r| r.name)), (1, Ok("x".into())));
    // Names are matched as the options read them.
    let doc = b"<p:r><p:x/></p:r>";
    assert_eq!(rows(&Options::default(), doc, &["x"]).0.len(), 0);
    assert_eq!(rows(&Options::default(), doc, &["p:x"]).0.len(), 1);
    assert_eq!(rows(&Options::local(), doc, &["x"]).0.len(), 1);
}

#[test]
fn a_streamed_part_can_be_longer_than_the_limits() {
    let doc = format!("<r>{}</r>", "<row a=\"1\"><c>t</c></row>".repeat(10_000));
    let opts = Options::default().with_limits(Limits { max_nodes: 16, max_attrs_total: 4, max_elements: 8, ..Limits::DEFAULT });
    let mut n = 0;
    let got = opts.parse_streaming(doc.as_bytes(), &["row"], |_| {
        n += 1;
        Ok::<(), Error>(())
    });
    // Node and attribute counts are given back; the element count is checked against the tree
    // and the element being read.
    assert!(got.is_ok() || matches!(got, Err(Error::TooManyElements(_))), "{got:?}");
    if got.is_ok() {
        assert_eq!(n, 10_000);
    }
}

#[test]
fn the_callback_error_stops_the_read() {
    #[derive(Debug, PartialEq)]
    enum AppError {
        Xml(Error),
        Stop,
    }
    impl From<Error> for AppError {
        fn from(e: Error) -> Self {
            AppError::Xml(e)
        }
    }
    let mut n = 0;
    let got = Options::default().parse_streaming(b"<r><x/><x/><x/></r>", &["x"], |_| {
        n += 1;
        Err(AppError::Stop)
    });
    assert_eq!((got, n), (Err(AppError::Stop), 1));
    let got = Options::default().parse_streaming(b"<r><x/><bad", &["x"], |_| Ok::<(), AppError>(()));
    assert!(matches!(got, Err(AppError::Xml(Error::Syntax { .. }))), "{got:?}");
}

#[test]
fn a_partial_read_keeps_what_it_had() {
    let opts = Options::default().with_limits(Limits { max_depth: 3, ..Limits::DEFAULT });
    let mut seen = 0;
    let (tree, error) = opts.parse_streaming_partial(b"<r><k/><d><x/><a><b/></a></d></r>", &["x"], |_| {
        seen += 1;
        Ok::<(), Error>(())
    });
    assert_eq!(error, Some(Error::TooDeep(3)));
    assert_eq!(seen, 1);
    let tree = tree.expect("partial tree");
    assert_eq!(tree.name, "r");
    assert!(tree.child("k").is_some());
    let (tree, error) = opts.parse_streaming_partial(b"<r/>", &[], |_| Ok::<(), Error>(()));
    assert_eq!((tree.map(|t| t.name), error), (Some("r".into()), None));
    let (tree, error) = opts.parse_streaming_partial(b"", &[], |_| Ok::<(), Error>(()));
    assert_eq!((tree, error), (None, Some(Error::NoRoot)));
}

#[test]
fn the_first_start_tag() {
    let doc = br#"<a><b n="1"><c/></b><p:b n="2"/></a>"#;
    let opts = Options::default();
    assert_eq!(opts.first_start(doc, "b").map(|e| e.to_xml()), Some(r#"<b n="1"/>"#.into()));
    assert_eq!(opts.first_start(doc, "p:b").and_then(|e| e.attr_u32("n")), Some(2));
    assert_eq!(Options::local().first_start(doc, "b").and_then(|e| e.attr_u32("n")), Some(1));
    assert_eq!(opts.first_start(doc, Local("c")).map(|e| e.name), Some("c".into()));
    assert_eq!(opts.first_start(doc, "a").map(|e| e.name), Some("a".into()));
    assert_eq!(opts.first_start(doc, "zz"), None);
    // What follows the tag is not read, and depth is not limited.
    assert!(opts.first_start(b"<a><b/><broken", "b").is_some());
    let deep = "<a>".repeat(100_000) + "<z/>";
    assert!(opts.first_start(deep.as_bytes(), "z").is_some());
}

fn all_events(opts: Options<'_>, doc: &[u8]) -> Result<Vec<Event>, Error> {
    let mut events = opts.events(doc);
    let mut out = Vec::new();
    while let Some(e) = events.next()? {
        out.push(e);
    }
    Ok(out)
}

fn merged(events: Vec<Event>) -> Vec<Event> {
    let mut out: Vec<Event> = Vec::new();
    for e in events {
        match (out.last_mut(), e) {
            (Some(Event::Text(a)), Event::Text(b)) => a.push_str(&b),
            (_, e) => out.push(e),
        }
    }
    out
}

#[test]
fn pull_events() {
    let opts = Options { cdata: true, comments: true, pis: true, ..Options::default() };
    let got = merged(all_events(opts, br#"<?xml version="1.0"?><a k="v">t&amp;u<b/><![CDATA[c]]><!--d--><?p q?></a>"#).expect("events"));
    let text = |s: &str| Event::Text(s.into());
    assert_eq!(
        got,
        [
            Event::Start { name: "a".into(), attrs: vec![("k".into(), "v".into())] },
            text("t&u"),
            Event::Start { name: "b".into(), attrs: vec![] },
            Event::End { name: "b".into() },
            Event::CData("c".into()),
            Event::Comment("d".into()),
            Event::Pi { target: "p".into(), data: "q".into() },
            Event::End { name: "a".into() },
        ]
    );
    // The options that shape the tree do not filter the events: CDATA sections, comments and
    // instructions are always reported.
    let got = all_events(Options::default(), b"<a>1<![CDATA[2]]><!--x--><?y?>3</a>").expect("events");
    assert_eq!(got.len(), 7, "{got:?}");
    assert_eq!(got.get(2), Some(&Event::CData("2".into())));
    // Lenient: an end tag names the element it closes, whatever it said itself. The pull
    // reader makes up no end events for elements still open at the end of the input.
    let got = all_events(Options::local(), b"<p:a><p:b></p:zzz>").expect("events");
    let ends: Vec<&Event> = got.iter().filter(|e| matches!(e, Event::End { .. })).collect();
    assert_eq!(ends, [&Event::End { name: "b".into() }]);
    assert!(all_events(Options::default().strict(), b"<a><b></a></b>").is_err());
}

#[test]
fn spans_are_byte_ranges_of_the_event() {
    let doc = br#"<a><b x="1"/>text</a>"#;
    let mut events = Options::default().events(doc);
    let mut spans = Vec::new();
    while let Some(e) = events.next().expect("events") {
        let span = events.span();
        spans.push((e, String::from_utf8_lossy(&doc[span]).into_owned()));
    }
    let tags: Vec<&str> = spans.iter().map(|(_, s)| s.as_str()).collect();
    assert_eq!(tags, ["<a>", r#"<b x="1"/>"#, r#"<b x="1"/>"#, "text", "</a>"]);
}

#[test]
fn events_have_no_node_limit_but_keep_depth() {
    let doc = format!("<a>{}</a>", "<b/>".repeat(100));
    let limits = Limits { max_nodes: 3, max_input: 4, max_depth: 2, ..Limits::DEFAULT };
    assert!(all_events(Options::default().with_limits(limits), doc.as_bytes()).is_ok());
    assert_eq!(all_events(Options::default().with_limits(limits), b"<a><b><c/></b></a>"), Err(Error::TooDeep(2)));
}

#[test]
fn attribute_spans_keep_the_source_spelling_and_follow_visible_names() {
    let doc = "\u{feff}<p:á xmlns:p='urn:x' p:t\t= 'a>é&amp;\"' xmlns='urn:y' k=\"\"/>";
    for options in [Options::default().strict(), Options::local().strict()] {
        let mut events = options.events(doc.as_bytes());
        assert_eq!(events.attribute_spans().count(), 0);
        let attrs = match events.next().expect("start") {
            Some(Event::Start { attrs, .. }) => attrs,
            other => panic!("missing start: {other:?}"),
        };
        let fields: Vec<_> = events.attribute_spans().map(|span| &doc[span]).collect();
        assert_eq!(fields.len(), attrs.len());
        if options.ns_decls {
            assert_eq!(fields, ["xmlns:p='urn:x'", "p:t\t= 'a>é&amp;\"'", "xmlns='urn:y'", "k=\"\""]);
        } else {
            assert_eq!(fields, ["p:t\t= 'a>é&amp;\"'", "k=\"\""]);
            assert_eq!(attrs[0], ("t".into(), "a>é&\"".into()));
        }
        assert!(matches!(events.next(), Ok(Some(Event::End { .. }))));
        assert_eq!(events.attribute_spans().count(), 0);
        assert_eq!(events.next(), Ok(None));
        assert_eq!(events.attribute_spans().count(), 0);
    }
}

#[test]
fn no_stale_ranges_after_text_or_partial_tags() {
    let mut events = Options::default().strict().events(b"<root id='x'>ab<tag a='1'b='2'/>");
    assert!(matches!(events.next(), Ok(Some(Event::Start { .. }))));
    assert_eq!(events.attribute_spans().count(), 1);
    assert_eq!(events.next(), Ok(Some(Event::Text("ab".into()))));
    assert_eq!(events.attribute_spans().count(), 0);
    assert!(events.next().is_err());
    assert_eq!(events.attribute_spans().count(), 0);
    assert_eq!(events.next(), Ok(None));
    let mut loose = Options::default().events(b"<r bare y='2'/>");
    assert!(matches!(loose.next(), Ok(Some(Event::Start { .. }))));
    assert_eq!(loose.attribute_spans().next(), Some(8..13));
}
