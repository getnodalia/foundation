// SPDX-License-Identifier: MIT OR Apache-2.0
//! Generated documents: what is written reads back, and damaged input never panics or breaks a
//! limit.

use nodalia_xml::{Canonical, El, Limits, Node, Options};

struct Rng(u64);

impl Rng {
    fn next(&mut self, below: u64) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0 % below
    }

    fn pick<'a>(&mut self, from: &[&'a str]) -> &'a str {
        from.get(self.next(from.len() as u64) as usize).copied().unwrap_or("")
    }

    fn text(&mut self) -> String {
        const PARTS: &[&str] = &["a", " ", "<", ">", "&", "\"", "'", "\n", "\t", "\r", "]]>", "--", "?>", "é", "€", "\u{1F600}", "&amp;", "&#1;"];
        (0..1 + self.next(8)).map(|_| self.pick(PARTS)).collect()
    }

    fn element(&mut self, depth: usize) -> El {
        const NAMES: &[&str] = &["a", "b", "p:c", "x-y.z", "ñ", "_1"];
        let mut el = El::new(self.pick(NAMES));
        for i in 0..self.next(4) {
            el.set_attr(&format!("k{i}"), self.text());
        }
        let mut last_text = false;
        for _ in 0..self.next(5) {
            let node = match self.next(if depth < 5 { 4 } else { 3 }) {
                0 if !last_text => Node::Text(self.text()),
                1 => Node::CData(self.text()),
                2 => Node::Comment("note".into()),
                _ => Node::El(self.element(depth + 1)),
            };
            last_text = matches!(node, Node::Text(_));
            el.push(node);
        }
        el
    }
}

/// CDATA cannot hold a literal CR or `]]>` in one section: what a reader gets back.
fn normalised(mut el: El) -> El {
    let mut children: Vec<Node> = Vec::new();
    for node in el.children.drain(..) {
        match node {
            Node::El(e) => children.push(Node::El(normalised(e))),
            Node::CData(s) => {
                let s = s.replace("\r\n", "\n").replace('\r', "\n");
                let pieces: Vec<&str> = s.split("]]>").collect();
                let last = pieces.len() - 1;
                for (i, piece) in pieces.iter().enumerate() {
                    let head = if i > 0 { ">" } else { "" };
                    let tail = if i < last { "]]" } else { "" };
                    children.push(Node::CData(format!("{head}{piece}{tail}")));
                }
            }
            other => children.push(other),
        }
    }
    el.children = children;
    el
}

#[test]
fn what_is_written_reads_back() {
    let mut rng = Rng(0x9E3779B97F4A7C15);
    let opts = Options { cdata: true, comments: true, ..Options::default() };
    for round in 0..2_000 {
        let tree = rng.element(0);
        let text = tree.to_xml();
        let read = opts.strict().parse(text.as_bytes()).unwrap_or_else(|e| panic!("round {round}: {e}\n{text}"));
        assert_eq!(read, normalised(tree), "round {round}\n{text}");
        assert_eq!(read.to_xml(), opts.parse(read.to_xml().as_bytes()).expect("again").to_xml());
    }
}

#[test]
fn damaged_documents_never_panic_and_stay_within_limits() {
    let mut rng = Rng(42);
    let canon_table = [("p", "urn:p")];
    let canon = Canonical::new(&canon_table);
    let limits = Limits { max_input: 1 << 16, max_depth: 8, max_nodes: 64, max_elements: 48, max_attrs: 6, max_attrs_total: 40 };
    let all = [
        Options::default(),
        Options::local(),
        Options::canonical(&canon),
        Options::default().strict(),
        Options { cdata: true, comments: true, pis: true, drop_blank_text: true, ..Options::default() },
    ];
    const BITS: &[&[u8]] = &[
        b"<",
        b">",
        b"/",
        b"&",
        b"\"",
        b"'",
        b"=",
        b"?",
        b"!",
        b"-",
        b"[",
        b"]",
        b":",
        b" ",
        b"<!DOCTYPE a [",
        b"<![CDATA[",
        b"<!--",
        b"<?x ",
        b"xmlns:p='urn:p' ",
        b"&#x41;",
        b"\0",
        b"\xff",
        b"\xfe",
        b"<a>",
    ];
    for _ in 0..4_000 {
        let mut doc = format!("<r xmlns:p='urn:p'>{}</r>", rng.element(0).to_xml()).into_bytes();
        for _ in 0..1 + rng.next(6) {
            let at = rng.next(doc.len() as u64 + 1) as usize;
            match rng.next(4) {
                0 => doc.truncate(at),
                1 if at < doc.len() => doc[at] ^= 1 << rng.next(8),
                2 if at < doc.len() => drop(doc.drain(at..(at + 1 + rng.next(8) as usize).min(doc.len()))),
                _ => {
                    let bit = BITS[rng.next(BITS.len() as u64) as usize];
                    drop(doc.splice(at..at, bit.iter().copied()));
                }
            }
        }
        for opts in &all {
            let opts = opts.with_limits(limits);
            if let Ok(tree) = opts.parse(&doc) {
                assert!(tree.node_count() <= limits.max_nodes);
                assert!(tree.descendants().count() < limits.max_elements);
                assert!(tree.descendants().chain([&tree]).all(|e| e.attrs.len() <= limits.max_attrs));
                let _ = tree.to_xml();
            }
            let _ = opts.first_start(&doc, "a");
            let _ = opts.parse_streaming_partial(&doc, &["a", "b"], |_| Ok::<(), nodalia_xml::Error>(()));
            let mut events = opts.events(&doc);
            for _ in 0..100_000 {
                if !matches!(events.next(), Ok(Some(_))) {
                    break;
                }
                let span = events.span();
                assert!(span.start <= span.end && span.end <= doc.len(), "{span:?}");
            }
        }
    }
}

#[test]
fn large_flat_and_hostile_shapes_finish() {
    // Each would be quadratic in a careless reader.
    let many_attrs = format!("<a {}/>", (0..1000).map(|i| format!("k{i}='v' ")).collect::<String>());
    assert!(Options::default().strict().parse(many_attrs.as_bytes()).is_ok());
    let many_refs = format!("<a>{}</a>", "&amp;".repeat(1_000_000));
    assert_eq!(Options::default().parse(many_refs.as_bytes()).map(|e| e.text().len()), Ok(1_000_000));
    let amps = format!("<a>{}</a>", "&".repeat(1_000_000));
    assert!(Options::default().parse(amps.as_bytes()).is_ok());
    let deep_ns = (0..250).map(|i| format!("<e xmlns:p{i}='u{i}'>")).collect::<String>() + &"<f p0:x='1'/>".repeat(20_000);
    assert!(Options::default().parse(deep_ns.as_bytes()).is_ok());
    let comments = format!("<a>{}</a>", "<!---->".repeat(300_000));
    assert!(Options::default().parse(comments.as_bytes()).is_ok());
}
