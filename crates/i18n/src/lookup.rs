// SPDX-License-Identifier: MIT OR Apache-2.0
//! Languages and lookup.

use std::borrow::Cow;
use std::collections::{BTreeSet, HashMap, HashSet};
use std::sync::{Arc, Mutex, OnceLock, PoisonError, RwLock};

use fixed_decimal::Decimal;
use icu_plurals::PluralOperands;

use crate::catalog::{self, Catalog};
use crate::plural::{self, Plurals};
use crate::{Digits, Direction, Format, Region, direction, fmt, ltr, strip_isolates, tags};

/// Catalogs compiled into an app: `(code, shared TSV, app TSV)`.
pub type Embedded = [(&'static str, &'static str, &'static str)];

/// A language of one [`I18n`].
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Lang(u32);

impl Lang {
    /// English, the language of the source texts.
    pub const EN: Lang = Lang(0);
    /// A made-up language that marks every translated text, to find the ones that are not.
    pub const PSEUDO: Lang = Lang(u32::MAX);
}

struct Locale {
    code: String,
    common: &'static str,
    app: &'static str,
    offered: bool,
    /// This locale and the ones it falls back to, as indices.
    chain: Vec<usize>,
    catalog: OnceLock<(Catalog, Vec<String>)>,
    plurals: OnceLock<Option<Plurals>>,
    name: OnceLock<String>,
}

impl Locale {
    fn plurals(&self) -> Option<&Plurals> {
        self.plurals.get_or_init(|| Plurals::load(&self.code)).as_ref()
    }

    fn parsed(&self) -> &(Catalog, Vec<String>) {
        self.catalog.get_or_init(|| {
            let forms = self.plurals().map(Plurals::count);
            let parsed = catalog::parse(&self.code, self.common, self.app, forms);
            for problem in &parsed.1 {
                log::warn!("{problem}");
            }
            parsed
        })
    }

    fn catalog(&self) -> &Catalog {
        &self.parsed().0
    }

    /// The `@id language.name` row, found without parsing the catalogs.
    fn read_name(&self) -> Option<String> {
        [self.app, self.common].into_iter().find_map(|text| {
            text.strip_prefix('\u{feff}').unwrap_or(text).lines().find_map(|line| {
                let name = line.strip_prefix("@id\tlanguage.name\t")?;
                let valid = !name.is_empty() && !name.chars().any(|c| c.is_control() || c == '\u{feff}');
                valid.then(|| catalog::unescape(name).ok().map(Cow::into_owned)).flatten()
            })
        })
    }
}

/// What a count looks like to the plural rules.
#[derive(Clone, Copy)]
enum Count {
    Number(PluralOperands),
    NotFinite,
}

/// The catalogs of an app and the languages it offers.
pub struct I18n {
    locales: Vec<Locale>,
    /// Offered locales, sorted by code.
    offered: Vec<usize>,
    by_code: HashMap<String, usize>,
    format: RwLock<Option<Arc<Format>>>,
    system_format: OnceLock<Arc<Format>>,
    /// Pseudo translations, which are leaked so that they can be returned like the others.
    pseudo: Mutex<HashMap<String, &'static str>>,
    looked_up: Mutex<BTreeSet<String>>,
}

/// The code a locale falls back to: itself without its region.
fn parent(code: &str) -> Option<&str> {
    let (rest, last) = code.rsplit_once('-')?;
    let region = match last.len() {
        2 => last.bytes().all(|b| b.is_ascii_alphabetic()),
        3 => last.bytes().all(|b| b.is_ascii_digit()),
        _ => false,
    };
    region.then_some(rest)
}

fn pseudo_text(source: &str) -> String {
    source.split('\n').map(|line| format!("⟦{line}⟧")).collect::<Vec<_>>().join("\n")
}

impl I18n {
    /// The catalogs `embedded`, offering the locales of `offered` among them, and what is wrong
    /// with the list. Catalogs are read when first used.
    #[must_use]
    pub fn new(embedded: &'static Embedded, offered: &[&str]) -> (I18n, Vec<String>) {
        let wanted: HashSet<String> = offered.iter().map(|code| code.to_ascii_lowercase()).collect();
        let mut problems = Vec::new();
        let mut locales: Vec<Locale> = Vec::with_capacity(embedded.len());
        let mut by_code = HashMap::with_capacity(embedded.len());
        for &(code, common, app) in embedded {
            let code = code.to_ascii_lowercase();
            if code == "en" || code == "pseudo" || by_code.contains_key(&code) {
                problems.push(format!("{code}: reserved or embedded twice; skipped"));
                continue;
            }
            if plural::language(&code).is_none() {
                problems.push(format!("{code}: no plural rules; plurals show in English"));
            }
            by_code.insert(code.clone(), locales.len());
            locales.push(Locale {
                offered: wanted.contains(&code),
                code,
                common,
                app,
                chain: Vec::new(),
                catalog: OnceLock::new(),
                plurals: OnceLock::new(),
                name: OnceLock::new(),
            });
        }
        for index in 0..locales.len() {
            let mut chain = vec![index];
            let mut code = locales.get(index).map_or("", |locale| locale.code.as_str());
            while let Some(shorter) = parent(code) {
                let Some(&found) = by_code.get(shorter) else { break };
                chain.push(found);
                code = shorter;
            }
            if let Some(locale) = locales.get_mut(index) {
                locale.chain = chain;
            }
        }
        let mut offered: Vec<usize> = locales.iter().enumerate().filter(|(_, locale)| locale.offered).map(|(i, _)| i).collect();
        offered.sort_by_key(|&i| locales.get(i).map(|locale| locale.code.as_str()));
        let i18n = I18n {
            locales,
            offered,
            by_code,
            format: RwLock::new(None),
            system_format: OnceLock::new(),
            pseudo: Mutex::new(HashMap::new()),
            looked_up: Mutex::new(BTreeSet::new()),
        };
        (i18n, problems)
    }

    /// Read every catalog and list the rows that were skipped.
    #[must_use]
    pub fn check_all(&self) -> Vec<String> {
        self.locales.iter().flat_map(|locale| locale.parsed().1.iter().cloned()).collect()
    }

    fn lang_of(index: usize) -> Lang {
        u32::try_from(index).map_or(Lang::EN, |i| Lang(i.saturating_add(1)))
    }

    fn locale(&self, lang: Lang) -> Option<&Locale> {
        self.locales.get(usize::try_from(lang.0.checked_sub(1)?).ok()?)
    }

    /// The locales to look in for `lang`, nearest first.
    fn chain(&self, lang: Lang) -> impl Iterator<Item = &Locale> {
        self.locale(lang).into_iter().flat_map(|locale| locale.chain.iter().filter_map(|&i| self.locales.get(i)))
    }

    /// The language with this code, if it can be selected.
    #[must_use]
    pub fn from_code(&self, code: &str) -> Option<Lang> {
        if code.eq_ignore_ascii_case("en") {
            return Some(Lang::EN);
        }
        if code.eq_ignore_ascii_case("pseudo") {
            return cfg!(debug_assertions).then_some(Lang::PSEUDO);
        }
        self.offered_index(&code.to_ascii_lowercase()).map(Self::lang_of)
    }

    fn offered_index(&self, code: &str) -> Option<usize> {
        self.by_code.get(code).copied().filter(|&i| self.locales.get(i).is_some_and(|locale| locale.offered))
    }

    /// The lowercase code of a language.
    #[must_use]
    pub fn code(&self, lang: Lang) -> &str {
        match self.locale(lang) {
            Some(locale) => &locale.code,
            None if lang == Lang::PSEUDO => "pseudo",
            None => "en",
        }
    }

    fn pseudo<'a>(&'a self, source: &str, record: bool) -> &'a str {
        if record {
            let mut seen = self.looked_up.lock().unwrap_or_else(PoisonError::into_inner);
            if !seen.contains(source) {
                seen.insert(source.to_owned());
            }
        }
        let mut made = self.pseudo.lock().unwrap_or_else(PoisonError::into_inner);
        if let Some(&text) = made.get(source) {
            return text;
        }
        let text: &'static str = pseudo_text(source).leak();
        made.insert(source.to_owned(), text);
        text
    }

    /// The translation of `source`, or `source` itself.
    #[must_use]
    pub fn t<'a>(&'a self, lang: Lang, source: &'a str) -> &'a str {
        if lang == Lang::PSEUDO {
            return self.pseudo(source, true);
        }
        self.chain(lang).find_map(|locale| locale.catalog().plain.get(source)).map_or(source, AsRef::as_ref)
    }

    /// The translation of `source` in `context`, or without context, or `source`.
    #[must_use]
    pub fn tc<'a>(&'a self, lang: Lang, context: &str, source: &'a str) -> &'a str {
        if lang == Lang::PSEUDO {
            return self.pseudo(source, true);
        }
        self.chain(lang)
            .find_map(|locale| {
                let catalog = locale.catalog();
                catalog.get(context, source).or_else(|| catalog.get("", source))
            })
            .unwrap_or(source)
    }

    /// The translation of `source` in exactly `context`, if there is one.
    #[must_use]
    pub fn get<'a>(&'a self, lang: Lang, context: &str, source: &'a str) -> Option<&'a str> {
        self.chain(lang).find_map(|locale| locale.catalog().get(context, source))
    }

    /// The translation of the text with the stable id `id`, else of `label`, else `label`.
    #[must_use]
    pub fn tid<'a>(&'a self, lang: Lang, id: &str, label: &'a str) -> &'a str {
        if lang == Lang::PSEUDO {
            return self.pseudo(label, true);
        }
        self.chain(lang)
            .find_map(|locale| {
                let catalog = locale.catalog();
                catalog.get("@id", id).or_else(|| catalog.get("", label))
            })
            .unwrap_or(label)
    }

    /// The plural template for a count, filled with `number` for `{n}`.
    fn plural_text(&self, lang: Lang, count: Count, english_one: bool, number: &str, one: &str, other: &str) -> String {
        let found = self.chain(lang).find_map(|locale| {
            let forms = locale.catalog().plural(one, other)?;
            let plurals = locale.plurals()?;
            let form = match count {
                Count::Number(operands) => plurals.form(operands),
                Count::NotFinite => plurals.other(),
            };
            forms.get(form)
        });
        let template = found.map_or(if english_one { one } else { other }, AsRef::as_ref);
        if lang == Lang::PSEUDO {
            return fmt(&pseudo_text(template), &[("n", number)]);
        }
        fmt(template, &[("n", number)])
    }

    /// "`n` things": the form of `one`/`other` (or of its translation) for `n`, with `{n}` as the
    /// region writes it.
    #[must_use]
    pub fn trn(&self, lang: Lang, n: u64, one: &str, other: &str) -> String {
        let number = ltr(&self.format().integer(n));
        self.plural_text(lang, Count::Number(n.into()), n == 1, &number, one, other)
    }

    /// [`trn`](Self::trn) with `{n}` in plain ASCII digits and no isolates.
    #[must_use]
    pub fn trn_plain(&self, lang: Lang, n: u64, one: &str, other: &str) -> String {
        strip_isolates(&self.plural_text(lang, Count::Number(n.into()), n == 1, &n.to_string(), one, other))
    }

    /// [`trn`](Self::trn) for a number shown with `decimals` places; the digits shown choose the
    /// form.
    #[must_use]
    pub fn trn_decimal(&self, lang: Lang, n: f64, decimals: usize, one: &str, other: &str) -> String {
        let format = self.format();
        let number = ltr(&format.number(n, decimals));
        let shown = n.is_finite().then(|| format!("{:.*}", decimals.min(crate::numbers::MAX_DECIMALS), n));
        let count = shown
            .as_deref()
            .and_then(|shown| Decimal::try_from_str(shown.trim_start_matches('-')).ok())
            .map_or(Count::NotFinite, |decimal| Count::Number((&decimal).into()));
        self.plural_text(lang, count, shown.as_deref() == Some("1"), &number, one, other)
    }

    /// How numbers are written: what was set, else what the system says.
    #[must_use]
    pub fn format(&self) -> Arc<Format> {
        if let Some(format) = self.format.read().unwrap_or_else(PoisonError::into_inner).as_ref() {
            return Arc::clone(format);
        }
        Arc::clone(self.system_format.get_or_init(|| Arc::new(Format::new(&Region::system(), Digits::Locale))))
    }

    /// Write numbers this way from now on.
    pub fn set_format(&self, format: Format) {
        *self.format.write().unwrap_or_else(PoisonError::into_inner) = Some(Arc::new(format));
    }

    /// Go back to the system's way of writing numbers.
    pub fn reset_format(&self) {
        *self.format.write().unwrap_or_else(PoisonError::into_inner) = None;
    }

    /// English, then the offered languages sorted by code.
    #[must_use]
    pub fn languages(&self) -> Vec<Lang> {
        std::iter::once(Lang::EN).chain(self.offered.iter().map(|&i| Self::lang_of(i))).collect()
    }

    /// The name of a language in that language.
    #[must_use]
    pub fn name(&self, lang: Lang) -> &str {
        match self.locale(lang) {
            Some(locale) => locale.name.get_or_init(|| locale.read_name().unwrap_or_else(|| locale.code.clone())),
            None if lang == Lang::PSEUDO => "pseudo",
            None => "English",
        }
    }

    /// Whether the language is written right to left.
    #[must_use]
    pub fn rtl(&self, lang: Lang) -> bool {
        direction(self.code(lang)) == Direction::Rtl
    }

    /// The language for a system locale tag (BCP 47 or POSIX), if one fits.
    #[must_use]
    pub fn match_tag(&self, tag: &str) -> Option<Lang> {
        tags::find(tag, |candidate| match candidate {
            "en" => Some(Lang::EN),
            "pseudo" => None,
            code => self.offered_index(code).map(Self::lang_of),
        })
    }

    /// The language of the first tag that has one, else English.
    #[must_use]
    pub fn match_tags<'t>(&self, tags: impl IntoIterator<Item = &'t str>) -> Lang {
        tags.into_iter().find_map(|tag| self.match_tag(tag)).unwrap_or(Lang::EN)
    }

    /// The language the system asks for.
    #[must_use]
    pub fn system_lang(&self) -> Lang {
        self.match_tags(tags::system_tags().iter().map(String::as_str))
    }

    /// The source texts looked up in [`Lang::PSEUDO`] so far.
    #[must_use]
    pub fn looked_up(&self) -> BTreeSet<String> {
        self.looked_up.lock().unwrap_or_else(PoisonError::into_inner).clone()
    }
}
