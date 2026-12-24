// SPDX-License-Identifier: MIT OR Apache-2.0
//! Locale tags (BCP 47 and POSIX): which languages fit one, and how it is written.

use std::sync::OnceLock;

/// Which way text runs.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum Direction {
    /// Left to right.
    Ltr,
    /// Right to left.
    Rtl,
}

/// The regional shapes of Han characters.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
#[non_exhaustive]
pub enum Han {
    /// Mainland China and Singapore.
    Simplified,
    /// Taiwan and elsewhere.
    Traditional,
    /// Hong Kong and Macao.
    HongKong,
    /// Japan.
    Japanese,
    /// Korea.
    Korean,
}

macro_rules! scripts {
    ($($name:ident)*) => {
        /// A writing system, by its ISO 15924 code.
        #[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, PartialOrd, Ord)]
        #[non_exhaustive]
        #[allow(missing_docs)]
        pub enum Script { $($name),* }

        impl Script {
            /// The ISO 15924 code.
            #[must_use]
            pub fn code(self) -> &'static str {
                match self { $(Self::$name => stringify!($name)),* }
            }

            const ALL: &[Script] = &[$(Self::$name),*];

            fn alone(self) -> &'static [Script] {
                match self { $(Self::$name => &[Self::$name]),* }
            }
        }
    };
}

scripts!(Arab Armn Beng Cyrl Deva Ethi Geor Grek Gujr Guru Hang Hani Hebr Hira Kana Khmr Knda Laoo Latn Mlym Mong Mymr Orya Sinh Syrc Taml Telu Thaa Thai Tibt);

impl Script {
    /// Whether the script is written right to left.
    #[must_use]
    pub fn rtl(self) -> bool {
        matches!(self, Self::Arab | Self::Hebr | Self::Syrc | Self::Thaa)
    }
}

/// Locale tags longer than this are no locales.
const MAX_TAG: usize = 128;

fn is_alpha(text: &str, lengths: &[usize]) -> bool {
    lengths.contains(&text.len()) && text.bytes().all(|b| b.is_ascii_alphabetic())
}

fn is_region(text: &str) -> bool {
    is_alpha(text, &[2]) || (text.len() == 3 && text.bytes().all(|b| b.is_ascii_digit()))
}

/// The script and territory written in a lowercase tag with `-` between subtags.
fn script_and_region(name: &str) -> (Option<&str>, Option<&str>) {
    // Extensions start at the first one-letter subtag.
    let mut rest = name.split('-').skip(1).take_while(|s| s.len() > 1).peekable();
    let script = rest.next_if(|s| is_alpha(s, &[4]));
    (script, rest.find(|s| is_region(s)))
}

fn language_of(name: &str) -> &str {
    name.split_once('-').map_or(name, |(language, _)| language)
}

/// The start of a tag in lowercase with `-` between subtags, without codeset or modifier; a glibc
/// script modifier becomes a script subtag.
fn normalize(tag: &str) -> String {
    let mut end = tag.len().min(MAX_TAG);
    while !tag.is_char_boundary(end) {
        end -= 1;
    }
    let tag = tag.get(..end).unwrap_or_default().trim();
    let (name, modifier) = tag.split_once('@').unwrap_or((tag, ""));
    let name = name.split_once('.').map_or(name, |(name, _)| name);
    let mut name: String = name.chars().map(|c| if c == '_' { '-' } else { c.to_ascii_lowercase() }).collect();
    let script = if modifier.eq_ignore_ascii_case("latin") {
        "-latn"
    } else if modifier.eq_ignore_ascii_case("cyrillic") {
        "-cyrl"
    } else {
        return name;
    };
    if script_and_region(&name).0.is_none() {
        name.insert_str(language_of(&name).len(), script);
    }
    name
}

/// The script a region implies for a language, where it is not the usual one (and, for Chinese,
/// wherever it is Traditional).
fn region_script(language: &str, region: &str) -> Option<&'static str> {
    Some(match (language, region) {
        ("az", "iq" | "ir") | ("ha", "cm" | "sd") | ("kk", "af" | "cn" | "ir" | "mn") => "arab",
        ("ku", "iq" | "ir" | "lb") | ("ky", "cn") | ("ms", "cc") | ("pa" | "tg", "pk") | ("uz", "af") => "arab",
        ("az", "ru") | ("ku", "am" | "az" | "ge" | "tm") | ("ug", "kz" | "mn") | ("uz", "cn") => "cyrl",
        ("ky", "tr") | ("sr", "me" | "ro" | "tr") => "latn",
        ("sd", "in") => "deva",
        ("zh", "au" | "bn" | "gb" | "gf" | "hk" | "id" | "mo" | "pa" | "pf" | "ph" | "sr" | "th" | "tw" | "us" | "vn") => "hant",
        ("yue", "cn") => "hans",
        _ => return None,
    })
}

/// The script a language is written in when its tag says nothing. Compare ignoring case.
fn usual_script(language: &str) -> &'static str {
    match language {
        "zh" => "hans",
        "ja" => "jpan",
        "ko" => "kore",
        "yue" => "hant",
        // Listed apart from the scripts that `scripts` gives: these are written in several.
        "az" | "bs" | "ha" | "ku" | "ms" | "uz" => "latn",
        "ks" | "sd" | "ug" => "arab",
        _ => language_scripts(language).first().map_or("latn", |script| script.code()),
    }
}

/// Offer `found` the catalog codes that fit a system tag, best first, until it takes one.
pub(crate) fn find<T>(tag: &str, mut found: impl FnMut(&str) -> Option<T>) -> Option<T> {
    let tag = tag.trim();
    if tag.len() > MAX_TAG {
        return None;
    }
    let name = normalize(tag);
    let language = language_of(&name);
    if language.is_empty() {
        return None;
    }
    if language == "c" || language == "posix" {
        return found("en");
    }
    let usual = usual_script(language);
    let (written, region) = script_and_region(&name);
    let implied = if written.is_none() { region.and_then(|region| region_script(language, region)) } else { None };
    let script = written.or(implied).unwrap_or(usual);

    // A code counts only if it is in the tag's script, when that is not the language's usual one.
    let unusual = !script.eq_ignore_ascii_case(usual);
    let mut offer = |code: &str| {
        if unusual {
            let (written, region) = script_and_region(code);
            let implied = || region.and_then(|region| region_script(language, region));
            if !written.or_else(implied).unwrap_or(usual).eq_ignore_ascii_case(script) {
                return None;
            }
        }
        found(code)
    };
    // A tag and each shorter run of its subtags.
    let prefixes = |name: &str, offer: &mut dyn FnMut(&str) -> Option<T>| {
        let ends = name.rmatch_indices('-').map(|(at, _)| at);
        std::iter::once(name.len()).chain(ends).find_map(|end| offer(name.get(..end)?))
    };
    let first = if language == "zh" && written.is_none() {
        let by_script = if implied == Some("hant") { "zh-hant" } else { "zh-hans" };
        (name != language).then(|| offer(&name)).flatten().or_else(|| offer(by_script)).or_else(|| offer(language))
    } else if let Some(implied) = implied.filter(|implied| !implied.eq_ignore_ascii_case(usual)) {
        offer(&name).or_else(|| {
            let mut with_script = name.clone();
            with_script.insert_str(language.len(), implied);
            with_script.insert(language.len(), '-');
            prefixes(&with_script, &mut offer)
        })
    } else {
        prefixes(&name, &mut offer)
    };
    first.or_else(|| (language == "pt").then(|| offer("pt-br")).flatten())
}

fn language_scripts(language: &str) -> &'static [Script] {
    match language {
        "ja" => &[Script::Hani, Script::Hira, Script::Kana],
        "ko" => &[Script::Hang, Script::Hani],
        "zh" | "yue" | "wuu" => &[Script::Hani],
        "be" | "bg" | "ba" | "ce" | "cv" | "kk" | "ky" | "mk" | "mn" | "ru" | "sah" | "sr" | "tg" | "tt" | "uk" => &[Script::Cyrl],
        "el" => &[Script::Grek],
        "ar" | "ckb" | "fa" | "ks" | "ps" | "sd" | "ug" | "ur" => &[Script::Arab],
        "he" | "yi" => &[Script::Hebr],
        "syr" => &[Script::Syrc],
        "dv" => &[Script::Thaa],
        "ka" => &[Script::Geor],
        "hy" => &[Script::Armn],
        "hi" | "mr" | "ne" | "sa" | "kok" | "mai" | "bho" => &[Script::Deva],
        "bn" | "as" | "mni" => &[Script::Beng],
        "pa" => &[Script::Guru],
        "gu" => &[Script::Gujr],
        "or" => &[Script::Orya],
        "ta" => &[Script::Taml],
        "te" => &[Script::Telu],
        "kn" => &[Script::Knda],
        "ml" => &[Script::Mlym],
        "si" => &[Script::Sinh],
        "th" => &[Script::Thai],
        "lo" => &[Script::Laoo],
        "km" => &[Script::Khmr],
        "my" => &[Script::Mymr],
        "am" | "ti" => &[Script::Ethi],
        "bo" | "dz" => &[Script::Tibt],
        _ => &[Script::Latn],
    }
}

fn scripts_of_code(code: &str) -> Option<&'static [Script]> {
    match code {
        "hans" | "hant" | "hani" => Some(&[Script::Hani]),
        "jpan" => Some(language_scripts("ja")),
        "kore" => Some(language_scripts("ko")),
        _ => Script::ALL.iter().find(|script| script.code().eq_ignore_ascii_case(code)).map(|script| script.alone()),
    }
}

/// The scripts a language is written in, the main one first. A script in the tag wins, then what
/// its region implies, then the language; unknown languages are Latin.
#[must_use]
pub fn scripts(tag: &str) -> &'static [Script] {
    let name = normalize(tag);
    let language = language_of(&name);
    let (written, region) = script_and_region(&name);
    let implied = || region.and_then(|region| region_script(language, region));
    written.and_then(scripts_of_code).or_else(|| implied().and_then(scripts_of_code)).unwrap_or_else(|| language_scripts(language))
}

/// Which way the language of a tag is written.
#[must_use]
pub fn direction(tag: &str) -> Direction {
    if scripts(tag).first().is_some_and(|script| script.rtl()) { Direction::Rtl } else { Direction::Ltr }
}

/// The Han shapes a language wants, if it is written with them.
#[must_use]
pub fn han(tag: &str) -> Option<Han> {
    let name = normalize(tag);
    let language = language_of(&name);
    let (written, region) = script_and_region(&name);
    match language {
        "ja" => Some(Han::Japanese),
        "ko" => Some(Han::Korean),
        "zh" | "yue" | "wuu" => {
            let region = region.unwrap_or_default();
            let written = written.filter(|&s| s == "hans" || s == "hant");
            Some(match written.or_else(|| region_script(language, region)) {
                Some("hans") => Han::Simplified,
                Some(_) if language == "yue" && region != "tw" => Han::HongKong,
                Some(_) if language != "yue" && matches!(region, "hk" | "mo") => Han::HongKong,
                Some(_) => Han::Traditional,
                None if language == "yue" => Han::HongKong,
                None => Han::Simplified,
            })
        }
        _ => None,
    }
}

/// The locales the system asks for, best first; read once.
pub(crate) fn system_tags() -> &'static [String] {
    static TAGS: OnceLock<Vec<String>> = OnceLock::new();
    TAGS.get_or_init(read_system_tags)
}

#[cfg(all(unix, not(any(target_vendor = "apple", target_os = "android"))))]
fn read_system_tags() -> Vec<String> {
    let variable = |name| std::env::var(name).ok().filter(|value| !value.is_empty());
    let mut tags: Vec<String> = Vec::new();
    if let Some(list) = variable("LANGUAGE") {
        tags.extend(list.split(':').filter(|tag| !tag.is_empty()).map(str::to_owned));
    }
    tags.extend(["LC_ALL", "LC_MESSAGES", "LANG"].into_iter().find_map(variable));
    tags
}

#[cfg(not(all(unix, not(any(target_vendor = "apple", target_os = "android")))))]
fn read_system_tags() -> Vec<String> {
    sys_locale::get_locales().collect()
}
