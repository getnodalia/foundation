// SPDX-License-Identifier: MIT OR Apache-2.0
//! Folding text for search (compatibility decomposition of UAX #15, clusters of UAX #29), with the
//! way back from the folded text to the source.

use std::iter::Peekable;
use std::ops::Range;
use std::str::CharIndices;

use icu_normalizer::DecomposingNormalizerBorrowed;
use icu_properties::props::{GeneralCategory, GeneralCategoryGroup, GraphemeExtend};
use icu_properties::{CodePointMapData, CodePointSetData, CodePointSetDataBorrowed};
use memchr::memchr;

use crate::numbers::decimal_digit;

/// Folds text so that searches ignore case, compatibility forms, invisible characters and,
/// unless told otherwise, accents.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Folder {
    /// Turkish and Azeri, where `I` is the capital of `ı`.
    turkic: bool,
    keep: bool,
}

/// Hangul jamo and precomposed syllables, by their place in a syllable.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Hangul {
    Leading,
    Vowel,
    Trailing,
    /// Precomposed without a trailing consonant.
    Lv,
    /// Precomposed with one.
    Lvt,
    Other,
}

fn hangul(c: char) -> Hangul {
    match c {
        '\u{1100}'..='\u{115f}' | '\u{a960}'..='\u{a97c}' => Hangul::Leading,
        '\u{1160}'..='\u{11a7}' | '\u{d7b0}'..='\u{d7c6}' => Hangul::Vowel,
        '\u{11a8}'..='\u{11ff}' | '\u{d7cb}'..='\u{d7fb}' => Hangul::Trailing,
        '\u{ac00}'..='\u{d7a3}' if (u32::from(c) - 0xac00).is_multiple_of(28) => Hangul::Lv,
        '\u{ac00}'..='\u{d7a3}' => Hangul::Lvt,
        _ => Hangul::Other,
    }
}

/// Whether two characters belong to one syllable (UAX #29, rules GB6 to GB8).
fn joins(before: Hangul, after: Hangul) -> bool {
    use Hangul::{Leading, Lv, Lvt, Trailing, Vowel};
    match before {
        Leading => matches!(after, Leading | Vowel | Lv | Lvt),
        Lv | Vowel => matches!(after, Vowel | Trailing),
        Lvt | Trailing => after == Trailing,
        Hangul::Other => false,
    }
}

fn invisible(c: char) -> bool {
    matches!(c, '\u{ad}' | '\u{61c}' | '\u{640}' | '\u{180b}'..='\u{180f}' | '\u{200b}'..='\u{200f}' | '\u{202a}'..='\u{202e}'
        | '\u{2060}'..='\u{206f}' | '\u{fe00}'..='\u{fe0f}' | '\u{feff}' | '\u{e0000}'..='\u{e0fff}')
}

/// Marks that searches ignore: diacritics, Hebrew points and Arabic vowel marks.
fn accent(c: char) -> bool {
    matches!(c, '\u{300}'..='\u{36f}' | '\u{591}'..='\u{5bd}' | '\u{5bf}' | '\u{5c1}' | '\u{5c2}' | '\u{5c4}' | '\u{5c5}' | '\u{5c7}'
        | '\u{610}'..='\u{61a}' | '\u{64b}'..='\u{65f}' | '\u{670}' | '\u{6d6}'..='\u{6dc}' | '\u{6df}'..='\u{6e4}' | '\u{6e7}'
        | '\u{6e8}' | '\u{6ea}'..='\u{6ed}' | '\u{1ab0}'..='\u{1aff}' | '\u{1dc0}'..='\u{1dff}' | '\u{20d0}'..='\u{20ff}'
        | '\u{fe20}'..='\u{fe2f}')
}

/// The letters that stand for another when accents are ignored.
fn plain_letter(c: char) -> Option<&'static str> {
    Some(match c {
        'ک' => "ك",
        'ی' | 'ى' => "ي",
        'ة' | 'ۀ' => "ه",
        'ٱ' => "ا",
        'ı' => "i",
        'ø' => "o",
        'ł' => "l",
        'đ' => "d",
        'ħ' => "h",
        'ŧ' => "t",
        'æ' => "ae",
        'œ' => "oe",
        _ => return None,
    })
}

/// A stretch of the folded text and the source it came from. It ends where the next one starts.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Segment {
    folded: usize,
    source: usize,
    end: usize,
    /// Folded and source characters correspond one to one, with the same lengths.
    linear: bool,
}

/// Folded text that knows where each part came from.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Folded {
    text: String,
    segments: Vec<Segment>,
    source_len: usize,
    keep: bool,
}

struct Builder {
    text: String,
    segments: Vec<Segment>,
}

impl Builder {
    /// Note that the folded text from `folded` on came from `source..end`.
    fn mark(&mut self, folded: usize, source: usize, end: usize, linear: bool) {
        if self.text.len() == folded {
            return;
        }
        if linear
            && let Some(last) = self.segments.last_mut()
            && last.linear
            && last.end == source
            && last.source + (folded - last.folded) == source
        {
            last.end = end;
            return;
        }
        self.segments.push(Segment { folded, source, end, linear });
    }
}

struct Tables {
    nfkd: DecomposingNormalizerBorrowed<'static>,
    extend: CodePointSetDataBorrowed<'static>,
}

/// The end of the cluster that starts with `first`: its marks, and the rest of a Hangul syllable.
fn cluster_end(tables: &Tables, chars: &mut Peekable<CharIndices<'_>>, first: char, len: usize) -> (usize, bool) {
    let mut before = hangul(first);
    let mut single = true;
    while let Some(&(at, c)) = chars.peek() {
        let after = if c < '\u{1100}' { Hangul::Other } else { hangul(c) };
        if !(c >= '\u{300}' && tables.extend.contains(c)) && !joins(before, after) {
            return (at, single);
        }
        before = after;
        single = false;
        chars.next();
    }
    (len, single)
}

impl Folder {
    /// The folding of a locale; only Turkish and Azeri differ.
    #[must_use]
    pub fn new(locale: &str) -> Folder {
        let language = locale.split(['-', '_', '.', '@']).next().unwrap_or_default();
        Folder { turkic: language.eq_ignore_ascii_case("tr") || language.eq_ignore_ascii_case("az"), keep: false }
    }

    /// Tell accented letters apart.
    #[must_use]
    pub fn keep_accents(self) -> Folder {
        Folder { keep: true, ..self }
    }

    fn push_char(self, out: &mut String, c: char) {
        match c {
            'ß' | 'ẞ' => out.push_str("ss"),
            'ς' => out.push('σ'),
            c if c.is_ascii() => out.push(c),
            c if invisible(c) || (!self.keep && accent(c)) => {}
            c => {
                if let Some((_, value)) = decimal_digit(c) {
                    out.push(char::from(b'0' + value));
                } else if let Some(plain) = plain_letter(c).filter(|_| !self.keep) {
                    out.push_str(plain);
                } else {
                    out.push(c);
                }
            }
        }
    }

    fn lower(self, out: &mut String, c: char) {
        if c.is_ascii() {
            let turkic = self.turkic && self.keep && c == 'I';
            out.push(if turkic { 'ı' } else { c.to_ascii_lowercase() });
        } else {
            for lower in c.to_lowercase() {
                self.push_char(out, lower);
            }
        }
    }

    /// Fold one cluster of characters.
    fn push_cluster(self, tables: &Tables, out: &mut String, cluster: &str) {
        // These two decompose into characters that would fold to something else.
        let prepared = cluster.chars().map(|c| match c {
            'İ' => 'i',
            'ۀ' => 'ه',
            other => other,
        });
        let mut decomposed = tables.nfkd.normalize_iter(prepared).peekable();
        while let Some(c) = decomposed.next() {
            // A decomposed `İ` is `I` with a dot above.
            if c == 'I' && self.turkic && self.keep && decomposed.next_if_eq(&'\u{307}').is_some() {
                out.push('i');
            } else {
                self.lower(out, c);
            }
        }
    }

    /// Fold `s`.
    #[must_use]
    pub fn fold(&self, s: &str) -> Folded {
        let tables = Tables { nfkd: DecomposingNormalizerBorrowed::new_nfkd(), extend: CodePointSetData::new::<GraphemeExtend>() };
        let mut out = Builder { text: String::with_capacity(s.len()), segments: Vec::new() };
        let bytes = s.as_bytes();
        let mut at = 0;
        while at < bytes.len() {
            let rest = bytes.get(at..).unwrap_or_default();
            let ascii = rest.iter().position(|b| !b.is_ascii()).unwrap_or(rest.len());
            // The last ASCII letter before something else may carry marks.
            let run = if ascii == rest.len() { ascii } else { ascii.saturating_sub(1) };
            if run > 0 {
                self.fold_ascii(&mut out, s, at..at + run);
                at += run;
                continue;
            }
            // One cluster at a time until plain ASCII comes back.
            let tail = s.get(at..).unwrap_or_default();
            let mut chars = tail.char_indices().peekable();
            let Some((_, first)) = chars.next() else { break };
            let (end, single) = cluster_end(&tables, &mut chars, first, tail.len());
            let cluster = tail.get(..end).unwrap_or_default();
            let folded = out.text.len();
            self.push_cluster(&tables, &mut out.text, cluster);
            let made = out.text.get(folded..).unwrap_or_default();
            let linear = single && made.len() == cluster.len() && made.chars().nth(1).is_none();
            out.mark(folded, at, at + end, linear);
            at += end;
        }
        Folded { text: out.text, segments: out.segments, source_len: s.len(), keep: self.keep }
    }

    fn fold_ascii(self, out: &mut Builder, s: &str, range: Range<usize>) {
        let mut start = range.start;
        let turkic = self.turkic && self.keep;
        for part in s.get(range).unwrap_or_default().split_inclusive(|c| turkic && c == 'I') {
            let (plain, dotless) = match part.strip_suffix('I') {
                Some(plain) if turkic => (plain, true),
                _ => (part, false),
            };
            let folded = out.text.len();
            out.text.push_str(plain);
            if let Some(new) = out.text.get_mut(folded..) {
                new.make_ascii_lowercase();
            }
            out.mark(folded, start, start + plain.len(), true);
            start += plain.len();
            if dotless {
                let folded = out.text.len();
                out.text.push('ı');
                out.mark(folded, start, start + 1, false);
                start += 1;
            }
        }
    }

    /// The folded form of `s`, to compare or index.
    #[must_use]
    pub fn key(&self, s: &str) -> String {
        self.fold(s).text
    }

    /// Whether `needle` is in `haystack`, both folded.
    #[must_use]
    pub fn contains(&self, haystack: &str, needle: &str) -> bool {
        self.fold(haystack).find(&self.fold(needle)).is_some()
    }
}

impl Folded {
    /// The folded text.
    #[must_use]
    pub fn as_str(&self) -> &str {
        &self.text
    }

    /// The segment holding the folded byte `at`, with its index.
    fn segment(&self, at: usize) -> Option<(usize, Segment)> {
        let index = self.segments.partition_point(|segment| segment.folded <= at).checked_sub(1)?;
        self.segments.get(index).map(|&segment| (index, segment))
    }

    fn start_of(&self, at: usize) -> usize {
        match self.segment(at) {
            _ if at >= self.text.len() => self.source_len,
            Some((_, s)) if s.linear => s.source + (at - s.folded),
            Some((_, s)) => s.source,
            None => 0,
        }
    }

    fn end_of(&self, end: usize) -> usize {
        match end.checked_sub(1).and_then(|last| self.segment(last)) {
            Some((_, s)) if s.linear => s.source + (end - s.folded),
            Some((_, s)) => s.end,
            None => 0,
        }
    }

    /// The source text that the folded bytes in `range` came from, as whole characters with their
    /// marks. Out of range is clamped.
    #[must_use]
    pub fn source_range(&self, range: Range<usize>) -> Range<usize> {
        let end = range.end.min(self.text.len());
        let start = range.start.min(end);
        let from = self.start_of(start);
        if start == end {
            return from..from;
        }
        from..self.end_of(end).max(from)
    }

    /// Whether the folded text goes on at `end` with a mark of the character before.
    fn cuts_a_mark(&self, end: usize) -> bool {
        let Some(c) = self.text.get(end..).and_then(|rest| rest.chars().next()) else { return false };
        let inside = self.segment(end).is_some_and(|(_, s)| !s.linear && s.folded < end);
        inside && GeneralCategoryGroup::Mark.contains(CodePointMapData::<GeneralCategory>::new().get(c))
    }

    /// The first place of `needle`, as a range of the source.
    #[must_use]
    pub fn find(&self, needle: &Folded) -> Option<Range<usize>> {
        self.matches(needle).next()
    }

    /// Every place of `needle` that does not overlap the one before, as ranges of the source.
    pub fn matches<'a>(&'a self, needle: &'a Folded) -> impl Iterator<Item = Range<usize>> + 'a {
        let mut search = Search::new(needle.text.as_bytes());
        let mut empty = needle.text.is_empty();
        let mut last = 0;
        std::iter::from_fn(move || {
            if std::mem::take(&mut empty) {
                return Some(0..0);
            }
            while let Some(end) = search.next(self.text.as_bytes()) {
                let start = end - needle.text.len();
                if self.keep && self.cuts_a_mark(end) {
                    continue;
                }
                let range = self.source_range(start..end);
                if range.start >= last {
                    last = range.end;
                    search.restart();
                    return Some(range);
                }
            }
            None
        })
    }
}

/// Knuth, Morris and Pratt: linear in the lengths of both texts.
struct Search<'a> {
    needle: &'a [u8],
    /// For each prefix of the needle, the length of its longest border.
    borders: Vec<usize>,
    at: usize,
    matched: usize,
}

impl<'a> Search<'a> {
    fn new(needle: &'a [u8]) -> Self {
        let mut borders = vec![0; needle.len()];
        let mut length = 0;
        for i in 1..needle.len() {
            while length > 0 && needle.get(i) != needle.get(length) {
                length = borders.get(length - 1).copied().unwrap_or(0);
            }
            if needle.get(i) == needle.get(length) {
                length += 1;
            }
            if let Some(slot) = borders.get_mut(i) {
                *slot = length;
            }
        }
        Self { needle, borders, at: 0, matched: 0 }
    }

    /// Forget a match in progress: the next one starts after this place.
    fn restart(&mut self) {
        self.matched = 0;
    }

    /// The end of the next match in `text`.
    fn next(&mut self, text: &[u8]) -> Option<usize> {
        let first = *self.needle.first()?;
        while self.at < text.len() {
            if self.matched == 0 {
                self.at += memchr(first, text.get(self.at..)?)?;
            }
            let byte = *text.get(self.at)?;
            while self.matched > 0 && self.needle.get(self.matched) != Some(&byte) {
                self.matched = self.borders.get(self.matched - 1).copied().unwrap_or(0);
            }
            if self.needle.get(self.matched) == Some(&byte) {
                self.matched += 1;
            }
            self.at += 1;
            if self.matched == self.needle.len() {
                self.matched = self.borders.last().copied().unwrap_or(0);
                return Some(self.at);
            }
        }
        None
    }
}
