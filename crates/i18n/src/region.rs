// SPDX-License-Identifier: MIT OR Apache-2.0
//! What a person's region says about numbers, times, units and paper.

use std::sync::OnceLock;

/// A 12-hour or 24-hour clock.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum HourCycle {
    /// 1 to 12, with am and pm.
    H12,
    /// 0 to 23.
    H23,
}

/// The measurement system.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Measurement {
    /// Metres and kilograms.
    Metric,
    /// US customary units.
    Us,
}

/// The paper size.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Paper {
    /// 210 by 297 mm.
    A4,
    /// 8.5 by 11 inches.
    Letter,
}

/// Regional settings. The default is that of `en-US`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Region {
    /// The locale whose symbols and digits write numbers.
    pub numbers: String,
    /// The locale that writes dates and times.
    pub time: String,
    /// The measurement system.
    pub measurement: Measurement,
    /// The paper size.
    pub paper: Paper,
    /// The system's decimal mark, if it has its own.
    pub decimal: Option<char>,
    /// The system's grouping mark, if it has its own; `Some(None)` is no grouping.
    pub grouping: Option<Option<char>>,
    /// The system's clock, if it says.
    pub hour_cycle: Option<HourCycle>,
}

impl Default for Region {
    fn default() -> Self {
        Self {
            numbers: "en-US".to_owned(),
            time: "en-US".to_owned(),
            measurement: Measurement::Us,
            paper: Paper::Letter,
            decimal: None,
            grouping: None,
            hour_cycle: None,
        }
    }
}

fn alpha(text: &str, lengths: std::ops::RangeInclusive<usize>) -> bool {
    lengths.contains(&text.len()) && text.bytes().all(|b| b.is_ascii_alphabetic())
}

/// A territory, in capitals.
fn territory(text: &str) -> Option<String> {
    let digits = text.len() == 3 && text.bytes().all(|b| b.is_ascii_digit());
    (digits || alpha(text, 2..=2)).then(|| text.to_ascii_uppercase())
}

fn title(script: &str) -> String {
    let mut out = script.to_ascii_lowercase();
    if let Some(first) = out.get_mut(..1) {
        first.make_ascii_uppercase();
    }
    out
}

/// The keywords of a locale tag that say something about the region.
#[derive(Default)]
struct Keywords<'a> {
    measurement: Option<&'a str>,
    hours: Option<&'a str>,
    numbers: Option<&'a str>,
    region: Option<&'a str>,
}

impl<'a> Keywords<'a> {
    fn set(&mut self, key: &str, value: &'a str) {
        let slot = match key.to_ascii_lowercase().as_str() {
            "ms" | "measure" => &mut self.measurement,
            "hc" | "hours" => &mut self.hours,
            "nu" | "numbers" => &mut self.numbers,
            "rg" => &mut self.region,
            _ => return,
        };
        slot.get_or_insert(value);
    }
}

impl Region {
    /// The settings of the C locale: what programs write.
    fn c() -> Self {
        Self { measurement: Measurement::Metric, paper: Paper::A4, decimal: Some('.'), grouping: Some(None), ..Self::default() }
    }

    /// The settings of a locale tag, BCP 47 or POSIX. What cannot be read is `en-US`.
    #[must_use]
    pub fn from_tag(tag: &str) -> Region {
        let end = tag.char_indices().nth(64).map_or(tag.len(), |(i, _)| i);
        let tag = tag.get(..end).unwrap_or_default().trim();
        let (name, at) = tag.split_once('@').unwrap_or((tag, ""));
        let name = name.split_once('.').map_or(name, |(name, _)| name);
        if name.eq_ignore_ascii_case("c") || name.eq_ignore_ascii_case("posix") {
            return Self::c();
        }
        let mut subtags = name.split(['-', '_']).peekable();
        let language = subtags.next().unwrap_or_default();
        if !alpha(language, 2..=3) {
            return Self::default();
        }
        let language = language.to_ascii_lowercase();
        let mut script = subtags.next_if(|s| alpha(s, 4..=4)).map(title);
        let mut region = subtags.peek().and_then(|s| territory(s));
        if region.is_some() {
            subtags.next();
        }

        let mut keywords = Keywords::default();
        // The `-u-` extension: keys of two characters, each followed by its values.
        if subtags.any(|s| s.eq_ignore_ascii_case("u")) {
            let mut key = "";
            for subtag in subtags.take_while(|s| s.len() > 1) {
                if subtag.len() == 2 {
                    key = subtag;
                } else if subtag.len() <= 8 && subtag.bytes().all(|b| b.is_ascii_alphanumeric()) {
                    keywords.set(key, subtag);
                }
            }
        }
        for part in at.split(';') {
            match part.split_once('=') {
                Some((key, value)) => keywords.set(key, value),
                None if part.eq_ignore_ascii_case("latin") => script = script.or_else(|| Some("Latn".to_owned())),
                None if part.eq_ignore_ascii_case("cyrillic") => script = script.or_else(|| Some("Cyrl".to_owned())),
                None => {}
            }
        }

        if region.is_none() && language == "en" && script.is_none() {
            region = Some("US".to_owned());
        }
        let mut locale = language;
        for part in [script, region.clone()].into_iter().flatten() {
            locale.push('-');
            locale.push_str(&part);
        }
        if let Some(nu) = keywords.numbers.filter(|nu| (3..=8).contains(&nu.len()) && nu.bytes().all(|b| b.is_ascii_alphanumeric())) {
            locale.push_str("-u-nu-");
            locale.push_str(&nu.to_ascii_lowercase());
        }

        // `rg` moves the regional preferences to another territory.
        let preferences = keywords.region.and_then(|rg| rg.get(..2)).and_then(territory).or(region);
        let preferences = preferences.as_deref().unwrap_or_default();
        let paper = match preferences {
            "BZ" | "CA" | "CL" | "CO" | "CR" | "GT" | "MX" | "NI" | "PA" | "PH" | "PR" | "SV" | "US" | "VE" => Paper::Letter,
            _ => Paper::A4,
        };
        let measurement = match keywords.measurement.map(str::to_ascii_lowercase).as_deref() {
            Some("metric" | "uksystem") => Measurement::Metric,
            Some("ussystem") => Measurement::Us,
            _ if matches!(preferences, "LR" | "MM" | "US") => Measurement::Us,
            _ => Measurement::Metric,
        };
        let hour_cycle = match keywords.hours.map(str::to_ascii_lowercase).as_deref() {
            Some("h11" | "h12") => Some(HourCycle::H12),
            Some("h23" | "h24") => Some(HourCycle::H23),
            _ => None,
        };
        Self { numbers: locale.clone(), time: locale, measurement, paper, decimal: None, grouping: None, hour_cycle }
    }

    /// A saved setting: empty or `auto` follows the system, else it is a locale tag.
    #[must_use]
    pub fn from_setting(setting: &str) -> Region {
        match setting.trim() {
            "" | "auto" => Self::system(),
            tag => Self::from_tag(tag),
        }
    }

    /// The system's settings, read once.
    #[must_use]
    pub fn system() -> Region {
        static SYSTEM: OnceLock<Region> = OnceLock::new();
        SYSTEM.get_or_init(read_system).clone()
    }
}

/// The pattern of a time says which clock it uses; quoted text is literal.
#[cfg(any(windows, target_vendor = "apple"))]
fn clock_of(pattern: &str) -> Option<HourCycle> {
    let mut quoted = false;
    for c in pattern.chars() {
        match c {
            '\'' => quoted = !quoted,
            'H' | 'k' if !quoted => return Some(HourCycle::H23),
            'h' | 'K' if !quoted => return Some(HourCycle::H12),
            _ => {}
        }
    }
    None
}

#[cfg(any(windows, target_os = "android", not(unix)))]
fn preferred() -> Region {
    sys_locale::get_locale().map_or_else(Region::default, |tag| Region::from_tag(&tag))
}

/// Linux and BSD: the POSIX variables.
#[cfg(all(unix, not(any(target_vendor = "apple", target_os = "android"))))]
fn read_system() -> Region {
    let variable = |name| std::env::var(name).ok().filter(|value| !value.is_empty());
    if let Some(all) = variable("LC_ALL") {
        return Region::from_tag(&all);
    }
    let base = variable("LANG")
        .filter(|lang| lang != "C")
        .or_else(|| sys_locale::get_locale().filter(|locale| locale != "C"))
        .map_or_else(Region::default, |tag| Region::from_tag(&tag));
    let category = |name| variable(name).map_or_else(|| base.clone(), |tag| Region::from_tag(&tag));
    let numbers = category("LC_NUMERIC");
    let time = category("LC_TIME");
    Region {
        numbers: numbers.numbers,
        time: time.time,
        measurement: category("LC_MEASUREMENT").measurement,
        paper: category("LC_PAPER").paper,
        decimal: numbers.decimal,
        grouping: numbers.grouping,
        hour_cycle: time.hour_cycle,
    }
}

#[cfg(windows)]
fn read_system() -> Region {
    let Ok(key) = windows_registry::CURRENT_USER.open("Control Panel\\International") else { return preferred() };
    let text = |name| key.get_string(name).ok();
    let mut region = text("LocaleName").map_or_else(preferred, |name| Region::from_tag(&name));
    let mark = |value: &str| {
        let mut chars = value.chars();
        chars.next().filter(|_| chars.next().is_none())
    };
    region.decimal = text("sDecimal").as_deref().and_then(mark).or(region.decimal);
    region.grouping = match text("sThousand") {
        Some(value) if value.is_empty() => Some(None),
        Some(value) => mark(&value).map(Some),
        None => region.grouping,
    };
    match text("iMeasure").as_deref() {
        Some("0") => region.measurement = Measurement::Metric,
        Some("1") => region.measurement = Measurement::Us,
        _ => {}
    }
    match text("iPaperSize").as_deref() {
        Some("1") => region.paper = Paper::Letter,
        Some("9") => region.paper = Paper::A4,
        _ => {}
    }
    region.hour_cycle = text("sShortTime").as_deref().and_then(clock_of).or(region.hour_cycle);
    region
}

#[cfg(target_vendor = "apple")]
fn read_system() -> Region {
    use objc2_foundation::{NSDateFormatter, NSLocale, NSString};

    let locale = NSLocale::currentLocale();
    let mut region = Region::from_tag(&locale.localeIdentifier().to_string());
    // Deprecated in favour of `measurementSystem`, which older systems lack.
    #[allow(deprecated)]
    let metric = locale.usesMetricSystem();
    region.measurement = if metric { Measurement::Metric } else { Measurement::Us };
    let mark = |value: String| {
        let mut chars = value.chars();
        chars.next().filter(|_| chars.next().is_none())
    };
    region.decimal = mark(locale.decimalSeparator().to_string()).or(region.decimal);
    region.grouping = match locale.groupingSeparator().to_string() {
        value if value.is_empty() => Some(None),
        value => mark(value).map(Some),
    };
    let template = NSString::from_str("j");
    let pattern = NSDateFormatter::dateFormatFromTemplate_options_locale(&template, 0, Some(&locale));
    region.hour_cycle = pattern.and_then(|pattern| clock_of(&pattern.to_string())).or(region.hour_cycle);
    region
}

/// Android, the web and the rest: the preferred language says it all.
#[cfg(any(target_os = "android", not(any(unix, windows))))]
fn read_system() -> Region {
    preferred()
}
