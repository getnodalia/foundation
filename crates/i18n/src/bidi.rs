// SPDX-License-Identifier: MIT OR Apache-2.0
//! Placeholders, and keeping inserted values from reordering their sentence (UAX #9).

use icu_properties::CodePointMapData;
use icu_properties::props::BidiClass;
use memchr::{memchr, memchr2};

use crate::Direction;

const LRE: char = '\u{202a}';
const RLE: char = '\u{202b}';
const PDF: char = '\u{202c}';
const LRO: char = '\u{202d}';
const RLO: char = '\u{202e}';
const LRI: char = '\u{2066}';
const RLI: char = '\u{2067}';
const FSI: char = '\u{2068}';
const PDI: char = '\u{2069}';

fn is_isolate_start(c: char) -> bool {
    matches!(c, LRI | RLI | FSI)
}

fn is_control(c: char) -> bool {
    matches!(c, LRE..=RLO | LRI..=PDI | '\u{200e}' | '\u{200f}' | '\u{061c}')
}

/// Whether the text has a right-to-left letter.
fn has_rtl(text: &str) -> bool {
    // Nothing below U+0590 is right to left.
    !text.is_ascii() && {
        let classes = CodePointMapData::<BidiClass>::new();
        text.chars().any(|c| c >= '\u{590}' && matches!(classes.get(c), BidiClass::RightToLeft | BidiClass::ArabicLetter))
    }
}

/// The initiator and contents of a text that is exactly one isolate.
fn single_isolate(text: &str) -> Option<(char, &str)> {
    let mut chars = text.chars();
    let (first, last) = (chars.next()?, chars.next_back()?);
    if !is_isolate_start(first) || last != PDI {
        return None;
    }
    let inner = chars.as_str();
    let mut depth = 0usize;
    for c in inner.chars() {
        if is_isolate_start(c) {
            depth += 1;
        } else if c == PDI {
            // The first initiator's partner would be this one, not the last character.
            depth = depth.checked_sub(1)?;
        }
    }
    Some((first, inner))
}

/// Whether a value carries bidi controls other than one isolate around all of it.
fn has_stray_controls(value: &str) -> bool {
    !value.is_ascii() && single_isolate(value).map_or(value, |(_, inner)| inner).chars().any(is_control)
}

/// Append `text` with stray closers dropped and whatever it opens closed.
fn push_balanced(out: &mut String, text: &str) {
    if text.is_ascii() {
        out.push_str(text);
        return;
    }
    // `true` for an isolate, `false` for an embedding or override.
    let mut open: Vec<bool> = Vec::new();
    let mut isolates = 0usize;
    for c in text.chars() {
        match c {
            LRE | RLE | LRO | RLO => open.push(false),
            LRI | RLI | FSI => {
                open.push(true);
                isolates += 1;
            }
            PDF => {
                if open.last() != Some(&false) {
                    continue;
                }
                open.pop();
            }
            PDI => {
                if isolates == 0 {
                    continue;
                }
                while open.pop() == Some(false) {
                    out.push(PDF);
                }
                isolates -= 1;
            }
            _ => {}
        }
        out.push(c);
    }
    while let Some(isolate) = open.pop() {
        out.push(if isolate { PDI } else { PDF });
    }
}

fn wrap(start: char, value: &str) -> String {
    let mut out = String::with_capacity(value.len() + 6);
    out.push(start);
    push_balanced(&mut out, value);
    out.push(PDI);
    out
}

/// `value` as an isolate whose direction is that of its first strong character (FSI ... PDI).
#[must_use]
pub fn isolate(value: &str) -> String {
    wrap(FSI, value)
}

/// `value` as a left-to-right isolate (LRI ... PDI).
#[must_use]
pub fn ltr(value: &str) -> String {
    wrap(LRI, value)
}

fn is_isolate_mark(c: char) -> bool {
    is_isolate_start(c) || c == PDI
}

/// Remove the isolate characters.
#[must_use]
pub fn strip_isolates(text: &str) -> String {
    if text.is_ascii() { text.to_owned() } else { text.replace(is_isolate_mark, "") }
}

/// Copy `template` to `out`, calling `insert` for every `{name}` that `insert` knows.
fn substitute(out: &mut String, template: &str, mut insert: impl FnMut(&mut String, &str) -> bool) {
    let mut rest = template;
    while let Some(open) = memchr(b'{', rest.as_bytes()) {
        let (before, tail) = rest.split_at(open);
        out.push_str(before);
        // The next brace after this one says whether this one opens a placeholder.
        let Some(next) = tail.get(1..).and_then(|t| memchr2(b'{', b'}', t.as_bytes())).map(|i| i + 1) else {
            out.push_str(tail);
            return;
        };
        let after = if tail.as_bytes().get(next) == Some(&b'}') {
            let name = tail.get(1..next).unwrap_or_default();
            if !insert(out, name) {
                out.push_str(tail.get(..=next).unwrap_or_default());
            }
            next + 1
        } else {
            out.push_str(tail.get(..next).unwrap_or_default());
            next
        };
        rest = tail.get(after..).unwrap_or_default();
    }
    out.push_str(rest);
}

/// The names of a text's placeholders, in order of appearance.
pub(crate) fn placeholders(text: &str) -> Vec<&str> {
    let mut names = Vec::new();
    let mut rest = text;
    while let Some((_, tail)) = rest.split_once('{') {
        let Some(next) = memchr2(b'{', b'}', tail.as_bytes()) else { break };
        let (name, after) = tail.split_at(next);
        if after.starts_with('}') {
            names.push(name);
        }
        rest = after;
    }
    names
}

fn value_of<'a>(args: &[(&str, &'a str)], name: &str) -> Option<&'a str> {
    args.iter().find(|(key, _)| *key == name).map(|&(_, value)| value)
}

/// Fill `{name}` placeholders from `args`.
///
/// In text with a right-to-left letter or bidi controls every value is isolated, so it cannot
/// reorder what is around it. In purely left-to-right text no marks are added. Unknown
/// placeholders stay and values are never read as templates.
#[must_use]
pub fn fmt(template: &str, args: &[(&str, &str)]) -> String {
    let isolating = has_rtl(template) || args.iter().any(|(_, value)| has_rtl(value) || has_stray_controls(value));
    let mut out = String::with_capacity(template.len() + args.iter().map(|(_, value)| value.len()).sum::<usize>());
    substitute(&mut out, template, |out, name| {
        let Some(value) = value_of(args, name) else { return false };
        let own = if value.is_ascii() { None } else { single_isolate(value) };
        match own {
            _ if !isolating => out.push_str(own.map_or(value, |(_, inner)| inner)),
            _ if value.is_empty() => {}
            own => {
                let (start, inner) = own.unwrap_or((FSI, value));
                out.push(start);
                push_balanced(out, inner);
                out.push(PDI);
            }
        }
        true
    });
    out
}

/// [`fmt`] for places that cannot show isolates: none are added and any are removed.
#[must_use]
pub fn fmt_plain(template: &str, args: &[(&str, &str)]) -> String {
    let template = strip_isolates(template);
    let mut out = String::with_capacity(template.len());
    substitute(&mut out, &template, |out, name| {
        let Some(value) = value_of(args, name) else { return false };
        out.extend(value.chars().filter(|&c| !is_isolate_mark(c)));
        true
    });
    out
}

/// The direction of the first strong character of the first paragraph, outside isolates (rules P2
/// and P3), or `None` if there is none.
#[must_use]
pub fn base_direction(text: &str) -> Option<Direction> {
    let classes = CodePointMapData::<BidiClass>::new();
    let mut depth = 0usize;
    for c in text.chars() {
        match classes.get(c) {
            BidiClass::ParagraphSeparator => break,
            BidiClass::LeftToRightIsolate | BidiClass::RightToLeftIsolate | BidiClass::FirstStrongIsolate => depth += 1,
            BidiClass::PopDirectionalIsolate => depth = depth.saturating_sub(1),
            BidiClass::LeftToRight if depth == 0 => return Some(Direction::Ltr),
            BidiClass::RightToLeft | BidiClass::ArabicLetter if depth == 0 => return Some(Direction::Rtl),
            _ => {}
        }
    }
    None
}
