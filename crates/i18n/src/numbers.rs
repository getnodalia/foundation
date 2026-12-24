// SPDX-License-Identifier: MIT OR Apache-2.0
//! Writing and reading numbers with CLDR's symbols and digits.

use std::fmt::Write as _;
use std::sync::OnceLock;

use icu_decimal::provider::{DecimalDigitsV1, DecimalSymbolsV1};
use icu_locale_core::Locale;
use icu_properties::CodePointMapData;
use icu_properties::props::GeneralCategory;
use icu_provider::buf::AsDeserializingBufferProvider;
use icu_provider::{DataIdentifierBorrowed, DataLocale, DataMarkerAttributes, DataProvider, DataRequest};

use crate::{Region, data};

/// More decimals than any `f64` has.
pub(crate) const MAX_DECIMALS: usize = 1100;

const ASCII_DIGITS: [char; 10] = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'];

/// Which digits to write.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Hash)]
pub enum Digits {
    /// The locale's own.
    #[default]
    Locale,
    /// 0 to 9.
    Latin,
}

/// Why a text is not a number.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum NumberError {
    /// There is nothing to read.
    Empty,
    /// A character that no number has.
    Unexpected(char),
    /// Digits of two scripts.
    MixedDigits,
    /// A decimal or grouping mark where none can be.
    Separator,
    /// Larger than an `f64` holds.
    TooLarge,
}

impl std::fmt::Display for NumberError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Empty => f.write_str("no digits"),
            Self::Unexpected(c) => write!(f, "unexpected character '{c}'"),
            Self::MixedDigits => f.write_str("digits from more than one script"),
            Self::Separator => f.write_str("misplaced or ambiguous decimal or grouping mark"),
            Self::TooLarge => f.write_str("number too large"),
        }
    }
}

impl std::error::Error for NumberError {}

/// The first code point of each run of ten decimal digits, in order.
fn digit_zeros() -> &'static [u32] {
    static ZEROS: OnceLock<Vec<u32>> = OnceLock::new();
    ZEROS.get_or_init(|| {
        let ranges = CodePointMapData::<GeneralCategory>::new().iter_ranges_for_value(GeneralCategory::DecimalNumber);
        let mut zeros: Vec<u32> = ranges.flat_map(|range| range.step_by(10)).collect();
        zeros.sort_unstable();
        zeros
    })
}

/// The zero of a decimal digit's run, and the digit's value.
pub(crate) fn decimal_digit(c: char) -> Option<(u32, u8)> {
    let code = u32::from(c);
    if c.is_ascii() {
        return c.is_ascii_digit().then(|| (0x30, (code - 0x30) as u8));
    }
    let zeros = digit_zeros();
    let zero = *zeros.get(zeros.partition_point(|&zero| zero <= code).checked_sub(1)?)?;
    let value = u8::try_from(code - zero).ok().filter(|&value| value < 10)?;
    Some((zero, value))
}

/// The symbols of a locale.
struct Symbols {
    decimal: String,
    group: String,
    minus: (String, String),
    primary: u8,
    secondary: u8,
    min_grouping: u8,
    numbering: String,
}

fn request<'a>(attributes: &'a str, locale: &'a DataLocale) -> Option<DataRequest<'a>> {
    let attributes = DataMarkerAttributes::try_from_str(attributes).ok()?;
    Some(DataRequest { id: DataIdentifierBorrowed::for_marker_attributes_and_locale(attributes, locale), metadata: Default::default() })
}

fn load_symbols(locale: &DataLocale, numbering: &str) -> Option<Symbols> {
    let provider = data::core()?.as_deserializing();
    let response = DataProvider::<DecimalSymbolsV1>::load(&provider, request(numbering, locale)?).ok()?;
    let symbols = response.payload.get();
    let strings = &symbols.strings;
    Some(Symbols {
        decimal: strings.decimal_separator().to_owned(),
        group: strings.grouping_separator().to_owned(),
        minus: (strings.minus_sign_prefix().to_owned(), strings.minus_sign_suffix().to_owned()),
        primary: symbols.grouping_sizes.primary,
        secondary: symbols.grouping_sizes.secondary,
        min_grouping: symbols.grouping_sizes.min_grouping,
        numbering: strings.numsys().to_owned(),
    })
}

fn load_digits(numbering: &str) -> Option<[char; 10]> {
    let provider = data::core()?.as_deserializing();
    let locale = DataLocale::default();
    let response = DataProvider::<DecimalDigitsV1>::load(&provider, request(numbering, &locale)?).ok()?;
    Some(*response.payload.get())
}

/// The percent pattern of a tag, dropping subtags until one is listed.
fn percent_affixes(tag: &str, ascii: bool) -> (&'static str, &'static str) {
    let table = if ascii { data::PERCENT_LATIN } else { data::PERCENT_NATIVE };
    let mut tag = tag;
    loop {
        if let Ok(found) = table.binary_search_by_key(&tag, |&(tag, _, _)| tag)
            && let Some(&(_, prefix, suffix)) = table.get(found)
        {
            return (prefix, suffix);
        }
        match tag.rsplit_once('-') {
            Some((shorter, _)) => tag = shorter,
            None => return ("", "%"),
        }
    }
}

/// The visible character of a mark, which may carry direction marks.
fn mark_char(mark: &str) -> Option<char> {
    mark.chars().find(|&c| !is_direction_mark(c))
}

fn is_direction_mark(c: char) -> bool {
    matches!(c, '\u{200e}' | '\u{200f}' | '\u{061c}' | '\u{202a}'..='\u{202e}' | '\u{2066}'..='\u{2069}')
}

/// How numbers are written in one region.
#[derive(Debug)]
pub struct Format {
    decimal: String,
    /// Empty for no grouping.
    group: String,
    minus: (String, String),
    primary: usize,
    secondary: usize,
    min_grouping: usize,
    digits: [char; 10],
    percent: (&'static str, &'static str),
    /// The decimal mark the locale uses with Latin digits, when it writes others.
    latin_decimal: Option<char>,
}

impl Format {
    /// What Rust writes, for when the locale data cannot be read.
    fn plain() -> Self {
        Self {
            decimal: ".".to_owned(),
            group: String::new(),
            minus: ("-".to_owned(), String::new()),
            primary: 0,
            secondary: 0,
            min_grouping: 1,
            digits: ASCII_DIGITS,
            percent: ("", "%"),
            latin_decimal: None,
        }
    }

    /// The format of a region.
    #[must_use]
    pub fn new(region: &Region, digits: Digits) -> Format {
        let (base, keyword) =
            region.numbers.split_once("-u-nu-").map_or((region.numbers.as_str(), None), |(base, rest)| (base, rest.split('-').next()));
        let locale: Locale = base.parse().unwrap_or(Locale::UNKNOWN);
        let data_locale = DataLocale::from(&locale);
        let wanted = match digits {
            Digits::Latin => Some("latn"),
            Digits::Locale => keyword,
        };
        let Some(symbols) = wanted.and_then(|nu| load_symbols(&data_locale, nu)).or_else(|| load_symbols(&data_locale, "")) else {
            return Self::plain();
        };
        let numbering = wanted.filter(|nu| load_digits(nu).is_some()).unwrap_or(&symbols.numbering);
        let digits = load_digits(numbering).unwrap_or(ASCII_DIGITS);
        let ascii = digits == ASCII_DIGITS;
        let latin_decimal = (!ascii).then(|| load_symbols(&data_locale, "latn").and_then(|s| mark_char(&s.decimal))).flatten();
        let percent = percent_affixes(&locale.id.to_string(), ascii);

        let locale_decimal = symbols.decimal.clone();
        let mut format = Self {
            decimal: symbols.decimal,
            group: symbols.group,
            minus: symbols.minus,
            primary: symbols.primary.into(),
            secondary: if symbols.secondary == 0 { symbols.primary.into() } else { symbols.secondary.into() },
            min_grouping: symbols.min_grouping.max(1).into(),
            digits,
            percent,
            latin_decimal,
        };
        if ascii {
            if let Some(decimal) = region.decimal {
                format.decimal = decimal.to_string();
            }
            if let Some(grouping) = region.grouping {
                format.group = grouping.map(String::from).unwrap_or_default();
            }
            if format.group == format.decimal {
                format.group = if region.grouping.is_none() && locale_decimal != format.decimal { locale_decimal } else { String::new() };
            }
        }
        format
    }

    /// The format of a locale tag.
    #[must_use]
    pub fn from_tag(tag: &str) -> Format {
        Self::new(&Region::from_tag(tag), Digits::Locale)
    }

    fn push_digits(&self, out: &mut String, ascii: &str) {
        if self.digits == ASCII_DIGITS {
            out.push_str(ascii);
        } else {
            out.extend(ascii.bytes().filter_map(|b| self.digits.get(usize::from(b.wrapping_sub(b'0')))));
        }
    }

    /// The integer part, with grouping marks.
    fn push_grouped(&self, out: &mut String, ascii: &str, group: bool) {
        let len = ascii.len();
        if !group || self.group.is_empty() || self.primary == 0 || len < self.primary + self.min_grouping {
            self.push_digits(out, ascii);
            return;
        }
        // The last `primary` digits form one group, the ones before them groups of `secondary`.
        let head = len - self.primary;
        let mut end = match head % self.secondary {
            0 => self.secondary,
            first => first,
        };
        let mut start = 0;
        while start < head {
            self.push_digits(out, ascii.get(start..end).unwrap_or_default());
            out.push_str(&self.group);
            start = end;
            end += self.secondary;
        }
        self.push_digits(out, ascii.get(head..).unwrap_or_default());
    }

    /// Write `ascii`, a non-negative number as Rust formats it.
    fn push_number(&self, out: &mut String, ascii: &str, group: bool) {
        match ascii.split_once('.') {
            Some((integer, fraction)) => {
                self.push_grouped(out, integer, group);
                out.push_str(&self.decimal);
                self.push_digits(out, fraction);
            }
            None => self.push_grouped(out, ascii, group),
        }
    }

    /// An integer, grouped.
    #[must_use]
    pub fn integer(&self, n: impl Into<i128>) -> String {
        let n: i128 = n.into();
        let mut ascii = String::new();
        // Writing to a `String` cannot fail.
        let _ = write!(ascii, "{}", n.unsigned_abs());
        let mut out = String::with_capacity(ascii.len() * 2);
        if n < 0 {
            out.push_str(&self.minus.0);
        }
        self.push_grouped(&mut out, &ascii, true);
        if n < 0 {
            out.push_str(&self.minus.1);
        }
        out
    }

    fn signed(&self, value: f64, decimals: usize, group: bool, affixes: (&str, &str)) -> String {
        let (prefix, suffix) = affixes;
        let mut out = String::with_capacity(24);
        if !value.is_finite() {
            out.push_str(prefix);
            out.push_str(if value.is_nan() {
                "NaN"
            } else if value > 0.0 {
                "∞"
            } else {
                "-∞"
            });
            out.push_str(suffix);
            return out;
        }
        let ascii = format!("{:.*}", decimals.min(MAX_DECIMALS), value.abs());
        // What rounds to zero has no sign.
        let negative = value < 0.0 && ascii.bytes().any(|b| matches!(b, b'1'..=b'9'));
        if negative {
            out.push_str(&self.minus.0);
        }
        out.push_str(prefix);
        self.push_number(&mut out, &ascii, group);
        out.push_str(suffix);
        if negative {
            out.push_str(&self.minus.1);
        }
        out
    }

    /// A number with `decimals` places, grouped.
    #[must_use]
    pub fn number(&self, value: f64, decimals: usize) -> String {
        self.signed(value, decimals, true, ("", ""))
    }

    /// A number with `decimals` places and no grouping marks.
    #[must_use]
    pub fn number_ungrouped(&self, value: f64, decimals: usize) -> String {
        self.signed(value, decimals, false, ("", ""))
    }

    /// `ratio` as a percentage: `0.5` is 50 %.
    #[must_use]
    pub fn percent(&self, ratio: f64, decimals: usize) -> String {
        self.signed(ratio * 100.0, decimals, true, self.percent)
    }

    /// Read a number written in this format.
    ///
    /// # Errors
    ///
    /// [`NumberError`] says what is wrong with the text.
    pub fn parse(&self, text: &str) -> Result<f64, NumberError> {
        let cleaned: String = text.chars().filter(|&c| !is_direction_mark(c)).collect();
        let mut body = cleaned.trim();
        let mut negative = false;
        let mut chars = body.chars();
        if let Some(sign @ ('-' | '−' | '－' | '+' | '＋')) = chars.next() {
            negative = !matches!(sign, '+' | '＋');
            body = chars.as_str().trim_start();
        }
        if body.is_empty() {
            return Err(NumberError::Empty);
        }
        self.read(body).map(|value| if negative { -value } else { value })
    }

    /// Read what follows the sign.
    fn read(&self, body: &str) -> Result<f64, NumberError> {
        // Which script the digits are from decides which marks the locale gives them.
        let script = body.chars().find_map(decimal_digit).map(|(zero, _)| zero);
        let (decimal, group) = match (self.latin_decimal, script) {
            (Some(latin), Some(0x30)) => (Some(latin), None),
            _ => (mark_char(&self.decimal), mark_char(&self.group)),
        };

        // Digits, with `.` for the decimal mark; grouping marks are noted apart.
        let mut ascii = String::with_capacity(body.len());
        let mut groups: Vec<usize> = Vec::new();
        let mut group_kind = None;
        let mut single = None;
        let mut point = None;
        for c in body.chars() {
            if let Some((zero, value)) = decimal_digit(c) {
                if Some(zero) != script {
                    return Err(NumberError::MixedDigits);
                }
                ascii.push(char::from(b'0' + value));
                continue;
            }
            let normal = match c {
                '．' => '.',
                '，' => ',',
                ' ' | '\u{a0}' | '\u{202f}' | '\u{2009}' => ' ',
                '’' => '\'',
                other => other,
            };
            let is_decimal = if c == '٫' || Some(c) == decimal {
                true
            } else if Some(c) == group {
                false
            } else {
                match normal {
                    '.' | ',' => Some(normal) == decimal,
                    '\'' | '٬' | ' ' => false,
                    _ => return Err(NumberError::Unexpected(c)),
                }
            };
            if is_decimal {
                if point.replace(ascii.len()).is_some() {
                    return Err(NumberError::Separator);
                }
                ascii.push('.');
            } else {
                if point.is_some() || group_kind.is_some_and(|kind| kind != normal) {
                    return Err(NumberError::Separator);
                }
                group_kind = Some(normal);
                single = groups.is_empty().then_some(normal);
                groups.push(ascii.len());
            }
        }
        if !ascii.bytes().any(|b| b.is_ascii_digit()) {
            return Err(NumberError::Separator);
        }

        // One `.` or `,` that cannot be grouping is the decimal mark.
        if let (None, Some('.' | ','), [at]) = (point, single, groups.as_slice()) {
            let (integer, fraction) = ascii.split_at_checked(*at).ok_or(NumberError::Separator)?;
            if integer.is_empty() || integer.starts_with('0') || integer.len() > 3 || fraction.len() != 3 {
                ascii.insert(*at, '.');
                groups.clear();
            }
        }
        if let Some(&first) = groups.first() {
            let end = point.unwrap_or(ascii.len());
            let sizes = |i: usize| groups.get(i + 1).copied().unwrap_or(end) - groups.get(i).copied().unwrap_or(end);
            let count = groups.len();
            let thousands = first <= 3 && (0..count).all(|i| sizes(i) == 3);
            // India: thousands, then pairs.
            let lakhs = first <= 2 && (0..count).all(|i| sizes(i) == if i + 1 == count { 3 } else { 2 });
            if first == 0 || ascii.starts_with('0') || !(thousands || lakhs) {
                return Err(NumberError::Separator);
            }
        }
        match ascii.parse::<f64>() {
            Ok(value) if value.is_finite() => Ok(value),
            Ok(_) => Err(NumberError::TooLarge),
            Err(_) => Err(NumberError::Separator),
        }
    }
}

/// Read a number written as `locale` writes it.
///
/// # Errors
///
/// [`NumberError`] says what is wrong with the text.
pub fn parse_number(text: &str, locale: &str) -> Result<f64, NumberError> {
    Format::from_tag(locale).parse(text)
}
