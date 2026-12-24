// SPDX-License-Identifier: MIT OR Apache-2.0
//! Placeholders and bidirectional isolation (UAX #9).

use nodalia_i18n::{fmt, fmt_plain, isolate, ltr, strip_isolates};

const LRI: &str = "\u{2066}";
const FSI: &str = "\u{2068}";
const PDI: &str = "\u{2069}";

#[test]
fn placeholders() {
    let args = [("name", "a.txt"), ("n", "3")];
    assert_eq!(fmt("{name}: {n} of {n}", &args), "a.txt: 3 of 3");
    assert_eq!(fmt("{other} {name}", &args), "{other} a.txt");
    assert_eq!(fmt("", &args), "");
    assert_eq!(fmt("{", &args), "{");
    assert_eq!(fmt("{}", &args), "{}");
    assert_eq!(fmt("a { b", &args), "a { b");
    assert_eq!(fmt("}{name}{", &args), "}a.txt{");
    // A value is never read as a template.
    assert_eq!(fmt("{a} {b}", &[("a", "{b}"), ("b", "x")]), "{b} x");
    // The first of two arguments with one name.
    assert_eq!(fmt("{a}", &[("a", "1"), ("a", "2")]), "1");
}

#[test]
fn wrapping() {
    assert_eq!(isolate("x"), format!("{FSI}x{PDI}"));
    assert_eq!(ltr("x"), format!("{LRI}x{PDI}"));
    assert_eq!(ltr(""), format!("{LRI}{PDI}"));
    // What a value opens is closed inside; stray closers are dropped.
    assert_eq!(isolate("a\u{202E}b"), format!("{FSI}a\u{202E}b\u{202C}{PDI}"));
    assert_eq!(isolate("a\u{2067}b\u{202B}c"), format!("{FSI}a\u{2067}b\u{202B}c\u{202C}{PDI}{PDI}"));
    assert_eq!(isolate("a\u{202C}b\u{2069}c"), format!("{FSI}abc{PDI}"));
    assert_eq!(isolate("\u{2066}a\u{202A}b\u{2069}"), format!("{FSI}\u{2066}a\u{202A}b\u{202C}{PDI}{PDI}"));
    assert_eq!(strip_isolates("\u{2066}a\u{2067}b\u{2068}c\u{2069}\u{202A}d\u{200F}"), "abc\u{202A}d\u{200F}");
}

#[test]
fn values_are_isolated_only_when_direction_matters() {
    // Left-to-right text gets no marks, and a value's own isolate is taken off.
    assert_eq!(fmt("Saved {f}", &[("f", "a.txt")]), "Saved a.txt");
    assert_eq!(fmt("Saved {f}", &[("f", &ltr("10"))]), "Saved 10");
    // A right-to-left template.
    assert_eq!(fmt("נשמר {f}", &[("f", "a.txt")]), format!("נשמר {FSI}a.txt{PDI}"));
    // A right-to-left value in an English template.
    assert_eq!(fmt("Saved {f}!", &[("f", "שלום")]), format!("Saved {FSI}שלום{PDI}!"));
    // A value that already is one isolate keeps its kind.
    assert_eq!(fmt("ملف {n}", &[("n", &ltr("10"))]), format!("ملف {LRI}10{PDI}"));
    // An override in a file name ends with the name.
    assert_eq!(fmt("Open {f} now", &[("f", "a\u{202E}gpj.exe")]), format!("Open {FSI}a\u{202E}gpj.exe\u{202C}{PDI} now"));
    assert_eq!(fmt("x {f}", &[("f", "\u{200F}y")]), format!("x {FSI}\u{200F}y{PDI}"));
    // Nothing to isolate.
    assert_eq!(fmt("ملف {n}", &[("n", "")]), "ملف ");
}

#[test]
fn plain_has_no_marks() {
    assert_eq!(fmt_plain("{a} שלום {b}", &[("a", "x"), ("b", &isolate("y"))]), "x שלום y");
    assert_eq!(fmt_plain("\u{2068}t\u{2069} {a}", &[("a", "\u{202E}z")]), "t \u{202E}z");
}

#[test]
fn long_hostile_values_finish() {
    let open = "\u{2067}".repeat(200_000) + &"\u{202A}".repeat(200_000) + &"\u{2069}".repeat(100_000);
    let wrapped = isolate(&open);
    assert!(wrapped.len() > open.len());
    assert!(fmt("x {a}", &[("a", &open)]).ends_with(PDI));
    let braces = "{".repeat(200_000);
    assert_eq!(fmt(&braces, &[]), braces);
}
