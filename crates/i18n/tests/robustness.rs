// SPDX-License-Identifier: MIT OR Apache-2.0
//! Every entry point that takes text, fed with mixtures of the characters that matter to them.

use nodalia_i18n::{Embedded, Folder, Format, I18n, Region, base_direction, fmt, fmt_plain, han, isolate, scripts};

/// Xorshift: the same inputs on every run.
struct Random(u64);

impl Random {
    fn below(&mut self, limit: usize) -> usize {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 % limit as u64) as usize
    }

    fn text(&mut self, pieces: &[&str], most: usize) -> String {
        (0..self.below(most)).map(|_| pieces[self.below(pieces.len())]).collect()
    }
}

const PIECES: &[&str] = &[
    "a",
    "B",
    "I",
    "i",
    "1",
    "9",
    " ",
    ".",
    ",",
    "'",
    "-",
    "_",
    "@",
    "=",
    ";",
    "{",
    "}",
    "{n}",
    "|",
    "\\",
    "\t",
    "\n",
    "#",
    "é",
    "\u{301}",
    "\u{307}",
    "İ",
    "ı",
    "ß",
    "ﬁ",
    "㎏",
    "½",
    "ς",
    "ש",
    "ا",
    "ۀ",
    "١",
    "۵",
    "１",
    "가",
    "힣",
    "ᄀ",
    "ᅡ",
    "ᆨ",
    "😀",
    "\u{ad}",
    "\u{200d}",
    "\u{202b}",
    "\u{202c}",
    "\u{2066}",
    "\u{2068}",
    "\u{2069}",
    "\u{feff}",
    "٫",
    "٬",
    "\u{a0}",
    "es",
    "zh",
    "pt",
    "sr",
    "latn",
    "-u-nu-",
    "arab",
    "rg",
    "@plural",
    "@id",
    "Latn",
    "\u{10ffff}",
    "\0",
];

#[test]
fn folded_ranges_are_always_slices_of_the_source() {
    let mut random = Random(0x9e37_79b9_7f4a_7c15);
    let folders = [Folder::new("en"), Folder::new("tr").keep_accents(), Folder::new("en").keep_accents()];
    for round in 0..20_000 {
        let folder = folders[round % folders.len()];
        let text = random.text(PIECES, 24);
        let needle = random.text(PIECES, 4);
        let folded = folder.fold(&text);
        let needle = folder.fold(&needle);
        let mut after = 0;
        for found in folded.matches(&needle) {
            assert!(text.get(found.clone()).is_some(), "{text:?} {needle:?} {found:?}");
            assert!(found.start >= after, "{text:?} {needle:?} {found:?} overlaps");
            after = found.end;
        }
        let length = folded.as_str().len();
        let (a, b) = (random.below(length + 2), random.below(length + 2));
        let range = folded.source_range(a.min(b)..a.max(b));
        assert!(range.start <= range.end && range.end <= text.len(), "{text:?} {range:?}");
    }
}

#[test]
fn any_text_is_accepted() {
    let mut random = Random(0x2545_f491_4f6c_dd1d);
    let (i18n, _) = I18n::new(&[("es", "", ""), ("zh-hant", "", ""), ("ar", "", "")], &["es", "zh-hant", "ar"]);
    let format = Format::from_tag("de-DE");
    for _ in 0..20_000 {
        let text = random.text(PIECES, 32);
        let _ = (i18n.match_tag(&text), scripts(&text), han(&text), base_direction(&text));
        let _ = (format.parse(&text), Folder::new(&text));
        let value = isolate(&text);
        let _ = (fmt(&text, &[("n", &value), ("a", &text)]), fmt_plain(&text, &[("n", &text)]));
        let region = Region::from_tag(&text);
        assert!(region.numbers.len() < 128);
    }
}

#[test]
fn hostile_catalogs_are_reported_and_skipped() {
    let mut random = Random(0x1234_5678_9abc_def1);
    for _ in 0..300 {
        let rows: String = (0..20).map(|_| random.text(PIECES, 12) + if random.below(2) == 0 { "\t" } else { "\n" }).collect();
        let catalogs: &'static Embedded = Box::leak(Box::new([("es", &*rows.leak(), "@plural\t{n}|{n}\ta|b|c|d\n@nope\ta\tb\n")]));
        let (i18n, _) = I18n::new(catalogs, &["es"]);
        let es = i18n.from_code("es").expect("es");
        let problems = i18n.check_all();
        assert!(problems.iter().all(|problem| problem.starts_with("es/")), "{problems:?}");
        assert!(problems.len() >= 2);
        let _ = (i18n.t(es, "a"), i18n.tc(es, "a", "b"), i18n.tid(es, "a", "b"), i18n.trn(es, 2, "{n}", "{n}"), i18n.name(es));
    }
}
