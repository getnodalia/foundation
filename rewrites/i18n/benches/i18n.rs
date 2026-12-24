// SPDX-License-Identifier: MIT OR Apache-2.0
//! Start-up, lookups, counts, number formatting, search folding and sorting.

#[path = "../../support/bench.rs"]
mod bench;

use std::fmt::Write as _;
use std::hint::black_box;

use nodalia_i18n::{Collator, Embedded, Folder, Format, I18n, fmt};

/// Forty locales of three thousand rows each, the size of an app's catalogs.
fn catalogs() -> &'static Embedded {
    const CODES: [&str; 40] = [
        "ar", "bg", "cs", "da", "de", "el", "es", "et", "fa", "fi", "fr", "he", "hi", "hr", "hu", "id", "it", "ja", "ka", "kk", "ko", "lt", "nl",
        "no", "pl", "pt", "pt-br", "ro", "ru", "sk", "sl", "sr", "sv", "te", "th", "tr", "uk", "vi", "zh-hans", "zh-hant",
    ];
    let rows: Vec<(&'static str, &'static str, &'static str)> = CODES
        .iter()
        .map(|&code| {
            let mut text = String::from("@id\tlanguage.name\tName\n");
            for i in 0..3_000 {
                let _ = writeln!(text, "\tSource sentence number {i} with {{name}}\tFrase traducida número {i} con {{name}}");
            }
            (code, &*text.leak(), "")
        })
        .collect();
    rows.leak()
}

fn main() {
    let catalogs = catalogs();
    let codes: Vec<&str> = catalogs.iter().map(|c| c.0).collect();
    bench::run("new, 40 locales", || I18n::new(black_box(catalogs), &codes));
    bench::run("new and first lookup", || {
        let (t, _) = I18n::new(catalogs, &codes);
        let es = t.from_code("es").expect("es");
        t.t(es, "Source sentence number 7 with {name}").len()
    });
    let (t, _) = I18n::new(catalogs, &codes);
    let es = t.from_code("es").expect("es");
    t.set_format(Format::from_tag("es-ES"));
    bench::run("t, hit", || t.t(es, black_box("Source sentence number 1500 with {name}")));
    bench::run("t, miss", || t.t(es, black_box("A sentence nothing translates")));
    bench::run("tc, context miss", || t.tc(es, "menu", black_box("Source sentence number 1500 with {name}")));
    bench::run("trn", || t.trn(es, black_box(1_234_567), "{n} file", "{n} files"));
    bench::run("fmt, ltr", || fmt(black_box("Saved {name} to {folder}"), &[("name", "report.pdf"), ("folder", "/home/x/Documents")]));
    bench::run("fmt, rtl", || fmt(black_box("נשמר {name} אל {folder}"), &[("name", "report.pdf"), ("folder", "/home/x/Documents")]));
    let format = Format::from_tag("de-DE");
    bench::run("Format::from_tag", || Format::from_tag(black_box("de-DE")));
    bench::run("number", || format.number(black_box(1234567.891), 2));
    bench::run("parse", || format.parse(black_box("1.234.567,89")));
    bench::run("match_tag", || t.match_tag(black_box("zh_Hant_HK.UTF-8")));

    let folder = Folder::new("en");
    let text = "Rötulo número 12 — Straße, ﬁle and a plain English sentence. ".repeat(400);
    bench::throughput("fold", text.len(), || folder.fold(black_box(&text)));
    let ascii = "a plain english layer name and another one of them, forty two. ".repeat(400);
    bench::throughput("fold, ascii", ascii.len(), || folder.fold(black_box(&ascii)));
    let folded = folder.fold(&text);
    let needle = folder.fold("sentence");
    bench::throughput("matches", text.len(), || folded.matches(black_box(&needle)).count());

    let names: Vec<String> = (0..5_000).map(|i| format!("Layer {} {}", (i * 7919) % 5_000, ["é", "a", "Z", "ñ"][i % 4])).collect();
    let collator = Collator::new("es");
    bench::run("Collator::new", || Collator::new(black_box("es")));
    bench::run("sort 5,000 names", || {
        let mut names = names.clone();
        collator.sort_by_key(&mut names, |n| n);
        names
    });
}
