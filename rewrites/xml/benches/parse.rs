// SPDX-License-Identifier: MIT OR Apache-2.0
//! Reading and writing generated parts shaped like the apps' files: a worksheet (many small
//! elements), a word-processing body (prefixed names, text) and an SVG (long attributes).

#[path = "../../support/bench.rs"]
mod bench;

use std::fmt::Write as _;
use std::hint::black_box;

use nodalia_xml::{Canonical, Error, Options, esc, esc_attr, parse, to_utf8};

fn sheet() -> String {
    let mut s = String::from(r#"<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="urn:main" xmlns:r="urn:rel"><sheetData>"#);
    for r in 1..=8_000 {
        let _ = write!(s, r#"<row r="{r}" spans="1:8">"#);
        for c in ["A", "B", "C", "D", "E", "F", "G", "H"] {
            let _ = write!(s, r#"<c r="{c}{r}" s="3" t="n"><f>SUM(A{r}:A{r})</f><v>{}.25</v></c>"#, r * 7);
        }
        s.push_str("</row>");
    }
    s.push_str("</sheetData></worksheet>");
    s
}

fn body() -> String {
    let mut s = String::from(r#"<w:document xmlns:w="urn:w"><w:body>"#);
    for i in 0..6_000 {
        let _ = write!(
            s,
            "<w:p>\r\n<w:pPr><w:jc w:val=\"both\"/></w:pPr><w:r><w:rPr><w:b/></w:rPr><w:t xml:space=\"preserve\">Párrafo {i}: texto &amp; más &lt;texto&gt; con &#x20AC; y acentos.\r\nSegunda línea del párrafo, sin referencias. </w:t></w:r></w:p>"
        );
    }
    s.push_str("</w:body></w:document>");
    s
}

fn svg() -> String {
    let path = "M12.5 7.25 L100 200 C 3 4 5 6 7 8 Z ".repeat(60);
    let mut s = String::from(r#"<svg xmlns="urn:svg">"#);
    for i in 0..600 {
        let _ = write!(s, r##"<g id="g{i}"><path fill="#336699" stroke-width="1.5" d="{path}"/></g>"##);
    }
    s.push_str("</svg>");
    s
}

fn main() {
    let (sheet, body, svg) = (sheet(), body(), svg());
    for (name, doc) in [("sheet", &sheet), ("body", &body), ("svg", &svg)] {
        bench::throughput(&format!("parse/{name}"), doc.len(), || parse(black_box(doc.as_bytes())).expect("parses"));
    }
    let n = sheet.len();
    bench::throughput("parse local/sheet", n, || Options::local().parse(black_box(sheet.as_bytes())).expect("parses"));
    bench::throughput("parse strict/sheet", n, || Options::default().strict().parse(black_box(sheet.as_bytes())).expect("parses"));
    let table = [("x", "urn:main"), ("r", "urn:rel")];
    let canonical = Canonical::new(&table);
    bench::throughput("parse canonical/sheet", n, || Options::canonical(&canonical).parse(black_box(sheet.as_bytes())).expect("parses"));
    bench::throughput("stream rows/sheet", n, || {
        let mut rows = 0usize;
        Options::local()
            .parse_streaming(black_box(sheet.as_bytes()), &["row"], |row| {
                rows += row.children.len();
                Ok::<(), Error>(())
            })
            .expect("streams");
        rows
    });
    bench::throughput("events/sheet", n, || {
        let mut events = Options::default().events(black_box(sheet.as_bytes()));
        let mut count = 0usize;
        while events.next().expect("events").is_some() {
            count += 1;
        }
        count
    });
    bench::run("first_start/sheet", || Options::local().first_start(black_box(sheet.as_bytes()), "sheetData"));
    let utf16: Vec<u8> = std::iter::once(0xfeff).chain(body.encode_utf16()).flat_map(u16::to_le_bytes).collect();
    bench::throughput("to_utf8/utf-16 body", utf16.len(), || to_utf8(black_box(&utf16)).len());

    let tree = parse(sheet.as_bytes()).expect("parses");
    let written = tree.to_xml().len();
    bench::throughput("write/sheet", written, || black_box(&tree).to_xml());
    bench::throughput("write pretty/sheet", written, || black_box(&tree).to_xml_pretty("  "));
    bench::run("walk/sheet deep_text", || black_box(&tree).deep_text());
    let text = "Texto sin nada que escapar, y luego <algo> & \"más\"\n".repeat(2_000);
    bench::throughput("esc", text.len(), || esc(black_box(&text)));
    bench::throughput("esc_attr", text.len(), || esc_attr(black_box(&text)));
}
