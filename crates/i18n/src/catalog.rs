// SPDX-License-Identifier: MIT OR Apache-2.0
//! Catalogs: `context TAB source TAB translation` rows, as nodalia-i18n's `docs/catalog-format.md`
//! describes them. Rows borrow from the embedded text unless they hold escapes.

use std::borrow::Cow;
use std::collections::HashMap;
use std::collections::hash_map::Entry;

use memchr::memchr;

use crate::bidi::placeholders;

pub(crate) type Text = Cow<'static, str>;
pub(crate) type Rows = HashMap<Text, Text>;

/// The translated forms of one English plural, found by its other form too.
type Plural = Vec<(Text, Vec<Text>)>;

#[derive(Default)]
pub(crate) struct Catalog {
    /// Rows without a context, by source.
    pub(crate) plain: Rows,
    /// Rows with a context, `@id` and `@msg` included.
    pub(crate) contexts: HashMap<Text, Rows>,
    /// `@plural` rows, by the English `one` form.
    plurals: HashMap<Text, Plural>,
}

impl Catalog {
    pub(crate) fn get(&self, context: &str, source: &str) -> Option<&str> {
        let rows = if context.is_empty() { &self.plain } else { self.contexts.get(context)? };
        rows.get(source).map(AsRef::as_ref)
    }

    pub(crate) fn plural(&self, one: &str, other: &str) -> Option<&[Text]> {
        let found = self.plurals.get(one)?.iter().find(|(key, _)| key == other)?;
        Some(&found.1)
    }

    /// Take over every row of `app`, which wins over this catalog's.
    fn overlay(&mut self, app: Self) {
        self.plain.extend(app.plain);
        for (context, rows) in app.contexts {
            self.contexts.entry(context).or_default().extend(rows);
        }
        for (one, others) in app.plurals {
            let shared = self.plurals.entry(one).or_default();
            for (other, forms) in others {
                shared.retain(|(key, _)| *key != other);
                shared.push((other, forms));
            }
        }
    }
}

/// Parse a locale's shared and app catalogs. `forms` is the number of plural forms of its
/// language, if it has plural rules.
pub(crate) fn parse(code: &str, common: &'static str, app: &'static str, forms: Option<usize>) -> (Catalog, Vec<String>) {
    let mut problems = Vec::new();
    let mut read = |name: &str, text: &'static str| {
        let mut catalog = Catalog::default();
        let text = text.strip_prefix('\u{feff}').unwrap_or(text);
        catalog.plain.reserve(text.len() / 64);
        for (number, line) in text.lines().enumerate() {
            if line.is_empty() || line.starts_with('#') {
                continue;
            }
            if let Err(reason) = row(&mut catalog, line, forms) {
                problems.push(format!("{code}/{name}: line {}: {reason}", number + 1));
            }
        }
        catalog
    };
    let mut catalog = read("common", common);
    let app = read("app", app);
    if catalog.plain.is_empty() && catalog.contexts.is_empty() && catalog.plurals.is_empty() {
        catalog = app;
    } else {
        catalog.overlay(app);
    }
    (catalog, problems)
}

/// Whether the text holds a control character (other than the tabs between columns) or U+FEFF.
fn has_control(line: &str) -> bool {
    let bytes = line.as_bytes();
    bytes.iter().any(|&b| (b < 0x20 && b != b'\t') || b == 0x7f)
        // C1 controls are `C2 80..9F`, and U+FEFF is `EF BB BF`.
        || (!line.is_ascii() && line.chars().any(|c| ('\u{80}'..='\u{9f}').contains(&c) || c == '\u{feff}'))
}

/// Undo the three escapes a catalog knows.
pub(crate) fn unescape(text: &'static str) -> Result<Text, String> {
    if memchr(b'\\', text.as_bytes()).is_none() {
        return Ok(Cow::Borrowed(text));
    }
    let mut out = String::with_capacity(text.len());
    let mut chars = text.chars();
    while let Some(c) = chars.next() {
        if c != '\\' {
            out.push(c);
            continue;
        }
        out.push(match chars.next() {
            Some('n') => '\n',
            Some('t') => '\t',
            Some('\\') => '\\',
            Some(other) => return Err(format!("unknown escape \\{other}")),
            None => return Err("a backslash at the end".to_owned()),
        });
    }
    Ok(Cow::Owned(out))
}

fn sorted_placeholders(text: &str) -> Vec<&str> {
    let mut names = placeholders(text);
    names.sort_unstable();
    names
}

fn insert(rows: &mut Rows, source: Text, translation: Text) -> Result<(), String> {
    match rows.entry(source) {
        Entry::Occupied(_) => Err("defined twice; the first is kept".to_owned()),
        Entry::Vacant(slot) => {
            slot.insert(translation);
            Ok(())
        }
    }
}

fn row(catalog: &mut Catalog, line: &'static str, forms: Option<usize>) -> Result<(), String> {
    let mut columns = line.split('\t');
    let (Some(context), Some(source), Some(translation), None) = (columns.next(), columns.next(), columns.next(), columns.next()) else {
        return Err("expected context, source and translation, separated by tabs".to_owned());
    };
    if has_control(line) {
        return Err("a control character or U+FEFF".to_owned());
    }
    let (context, source, translation) = (unescape(context)?, unescape(source)?, unescape(translation)?);
    if source.is_empty() || translation.is_empty() {
        return Err("an empty source or translation".to_owned());
    }
    match context.as_ref() {
        "@plural" => plural(catalog, source, translation, forms),
        "@id" => insert(catalog.contexts.entry(context).or_default(), source, translation),
        other => {
            if other.starts_with('@') && other != "@msg" {
                return Err(format!("unknown context {other}"));
            }
            if (source.contains('{') || translation.contains('{')) && sorted_placeholders(&source) != sorted_placeholders(&translation) {
                return Err("the placeholders of the translation differ from the source's".to_owned());
            }
            if source.ends_with('…') != translation.ends_with('…') {
                return Err("only one of source and translation ends in …".to_owned());
            }
            let rows = if context.is_empty() { &mut catalog.plain } else { catalog.contexts.entry(context).or_default() };
            insert(rows, source, translation)
        }
    }
}

/// Split a cow, keeping borrowed parts borrowed.
fn split(text: &Text) -> Vec<Text> {
    match text {
        Cow::Borrowed(text) => text.split('|').map(Cow::Borrowed).collect(),
        Cow::Owned(text) => text.split('|').map(|part| Cow::Owned(part.to_owned())).collect(),
    }
}

fn plural(catalog: &mut Catalog, source: Text, translation: Text, count: Option<usize>) -> Result<(), String> {
    let mut english = split(&source).into_iter();
    let (Some(one), Some(other), None) = (english.next(), english.next(), english.next()) else {
        return Err("a plural source is one|other".to_owned());
    };
    let wanted = sorted_placeholders(&other);
    if one.is_empty() || other.is_empty() || sorted_placeholders(&one) != wanted {
        return Err("the two English forms must be non-empty, with the same placeholders".to_owned());
    }
    // A language without plural rules shows English, so its forms cannot be checked or used.
    let Some(count) = count else { return Ok(()) };
    let forms = split(&translation);
    if forms.len() != count || forms.iter().any(|form| form.is_empty() || sorted_placeholders(form) != wanted) {
        return Err(format!("expected {count} forms separated by |, each with the placeholders of the source"));
    }
    drop(wanted);
    let others = catalog.plurals.entry(one).or_default();
    if others.iter().any(|(key, _)| *key == other) {
        return Err("defined twice; the first is kept".to_owned());
    }
    others.push((other, forms));
    Ok(())
}
