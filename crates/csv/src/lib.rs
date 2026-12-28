//! Text for spreadsheet imports. Reuse row storage and borrow all fields that
//! have a contiguous representation in the input. No type inference here.

use std::borrow::Cow;
use std::iter::Peekable;
use std::str::CharIndices;

mod encoding;
pub use encoding::{decode, decode_text};

#[cfg(feature = "sylk")]
pub mod sylk;

// The cursor is always at the start of the next field. Only a quote at that
// exact position can open a quoted field. A closing quote ends the escaped
// part, not the field: tolerate trailing text before the separator.
struct Cursor<'a> {
    text: &'a str,
    chars: Peekable<CharIndices<'a>>,
    delimiter: char,
    quote: char,
}

impl<'a> Cursor<'a> {
    fn new(text: &'a str, delimiter: char, quote: char) -> Self {
        Self { text, chars: text.char_indices().peekable(), delimiter, quote }
    }

    fn pos(&mut self) -> usize {
        self.chars.peek().map_or(self.text.len(), |&(i, _)| i)
    }

    fn field(&mut self, keep: bool) -> (Cow<'a, str>, bool) {
        let mut quoted = self.chars.next_if(|&(_, c)| c == self.quote).is_some();
        let mut start = self.pos();
        let mut joined: Option<String> = None;
        let mut tail = None;
        let mut another = false;
        let mut end = self.text.len();
        while let Some((at, c)) = self.chars.next() {
            if quoted {
                if c == self.quote {
                    if self.chars.next_if(|&(_, next)| next == self.quote).is_some() {
                        if keep {
                            joined.get_or_insert_default().push_str(&self.text[start..at + c.len_utf8()]);
                        }
                        start = self.pos();
                    } else {
                        quoted = false;
                        tail = Some(at);
                    }
                }
            } else if c == self.delimiter || matches!(c, '\r' | '\n') {
                end = at;
                another = c == self.delimiter;
                if c == '\r' {
                    self.chars.next_if(|&(_, next)| next == '\n');
                }
                break;
            }
        }
        if !keep {
            return (Cow::Borrowed(""), another);
        }
        let piece = &self.text[start..tail.unwrap_or(end)];
        let suffix = tail.map_or("", |last| &self.text[last + self.quote.len_utf8()..end]);
        let value = match joined {
            None if suffix.is_empty() => Cow::Borrowed(piece),
            buffer => {
                let mut out = buffer.unwrap_or_default();
                out.push_str(piece);
                out.push_str(suffix);
                Cow::Owned(out)
            }
        };
        (value, another)
    }
}

/// Visit one row at a time. Fields past the cap are skipped without unescaping.
/// Return false to stop immediately. Empty records preserve row positions.
pub fn visit_rows<'a>(text: &'a str, delim: char, quote: char, max_fields: usize, mut visit: impl FnMut(&[Cow<'a, str>]) -> bool) {
    let mut cursor = Cursor::new(text, delim, quote);
    let mut row = Vec::new();
    while cursor.chars.peek().is_some() {
        row.clear();
        loop {
            let keep = row.len() < max_fields;
            let (field, more) = cursor.field(keep);
            if keep {
                row.push(field);
            }
            if !more {
                break;
            }
        }
        if !visit(&row) {
            break;
        }
    }
}

/// Owned callback for consumers retaining the whole record.
pub fn parse_records(text: &str, delim: char, quote: char, max_fields: usize, mut visit: impl FnMut(Vec<String>) -> bool) {
    visit_rows(text, delim, quote, max_fields, |fields| visit(fields.iter().map(|s| s.to_string()).collect()));
}

/// Collect a bounded rectangle, keeping short rows ragged.
pub fn records(text: &str, delim: char, quote: char, max_records: usize, max_fields: usize) -> Vec<Vec<String>> {
    let mut result = Vec::new();
    if max_records != 0 {
        parse_records(text, delim, quote, max_fields, |row| {
            result.push(row);
            result.len() < max_records
        });
    }
    result
}

/// Choose a consistent separator outside quoted fields. Prefer uniform
/// widths, then the greatest common minimum. Ties keep the earlier choice.
pub fn sniff_delimiter(text: &str, quote: char) -> u8 {
    let mut best = (false, 0);
    let mut result = b',';
    for delimiter in [b',', b';', b'\t'] {
        let mut cursor = Cursor::new(text, char::from(delimiter), quote);
        let (mut low, mut high, mut seen) = (usize::MAX, 0, 0);
        while seen < 20 && cursor.chars.peek().is_some() {
            let start = cursor.pos();
            let mut separators = 0;
            while cursor.field(false).1 {
                separators += 1;
            }
            if separators == 0 && text[start..cursor.pos()].trim().is_empty() {
                continue;
            }
            low = low.min(separators);
            high = high.max(separators);
            seen += 1;
            if low == 0 {
                break;
            }
        }
        let rank = (low == high, low);
        if seen > 0 && low > 0 && rank > best {
            result = delimiter;
            best = rank;
        }
    }
    result
}

/// Exact byte length after escaping. Excludes separators and row endings.
pub fn field_len(field: &str, delim: char) -> usize {
    if !field.contains([delim, '"', '\r', '\n']) {
        return field.len();
    }
    field.len().saturating_add(2).saturating_add(field.matches('"').count())
}

/// Append a field, quoting only if necessary and doubling embedded quotes.
pub fn push_field(out: &mut String, field: &str, delim: char) {
    if !field.contains([delim, '"', '\r', '\n']) {
        out.push_str(field);
        return;
    }
    out.push('"');
    for piece in field.split_inclusive('"') {
        out.push_str(piece);
        if piece.ends_with('"') {
            out.push('"');
        }
    }
    out.push('"');
}
