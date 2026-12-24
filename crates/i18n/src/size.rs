// SPDX-License-Identifier: MIT OR Apache-2.0
//! File sizes and other measures.

use crate::numbers::MAX_DECIMALS;
use crate::{I18n, Lang, fmt, ltr};

/// The units of a file size.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub enum SizeUnit {
    /// Bytes.
    Byte,
    /// Thousands or 1024s of bytes.
    Kilo,
    /// Millions.
    Mega,
    /// Milliards.
    Giga,
    /// Billions.
    Tera,
}

const UNITS: [SizeUnit; 5] = [SizeUnit::Byte, SizeUnit::Kilo, SizeUnit::Mega, SizeUnit::Giga, SizeUnit::Tera];

/// How to write a file size.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct FileSize {
    /// Bytes in one unit step.
    step: u16,
    symbols: [&'static str; 4],
    /// Decimals of kilo, mega, giga and tera.
    decimals: [u8; 4],
    whole_from: Option<u32>,
    smallest: SizeUnit,
    largest: SizeUnit,
    byte_symbol: bool,
}

impl FileSize {
    /// Steps of 1024, named KB to TB.
    pub const BINARY: FileSize = FileSize {
        step: 1024,
        symbols: ["{n} KB", "{n} MB", "{n} GB", "{n} TB"],
        decimals: [1; 4],
        whole_from: None,
        smallest: SizeUnit::Byte,
        largest: SizeUnit::Tera,
        byte_symbol: false,
    };
    /// Steps of 1024, named KiB to TiB.
    pub const IEC: FileSize = FileSize { symbols: ["{n} KiB", "{n} MiB", "{n} GiB", "{n} TiB"], ..Self::BINARY };
    /// Steps of 1000.
    pub const DECIMAL: FileSize = FileSize { step: 1000, ..Self::BINARY };

    /// This many decimals for every unit above bytes.
    #[must_use]
    pub const fn decimals(self, n: u8) -> FileSize {
        FileSize { decimals: [n; 4], ..self }
    }

    /// This many decimals for one unit.
    #[must_use]
    pub const fn unit_decimals(self, unit: SizeUnit, n: u8) -> FileSize {
        let [mut kilo, mut mega, mut giga, mut tera] = self.decimals;
        match unit {
            SizeUnit::Byte => {}
            SizeUnit::Kilo => kilo = n,
            SizeUnit::Mega => mega = n,
            SizeUnit::Giga => giga = n,
            SizeUnit::Tera => tera = n,
        }
        FileSize { decimals: [kilo, mega, giga, tera], ..self }
    }

    /// No decimals once the number reaches `n`.
    #[must_use]
    pub const fn whole_from(self, n: u32) -> FileSize {
        FileSize { whole_from: Some(n), ..self }
    }

    /// Never a unit below this one.
    #[must_use]
    pub const fn smallest(self, unit: SizeUnit) -> FileSize {
        FileSize { smallest: unit, ..self }
    }

    /// Never a unit above this one.
    #[must_use]
    pub const fn largest(self, unit: SizeUnit) -> FileSize {
        FileSize { largest: unit, ..self }
    }

    /// Write bytes as `B` instead of in words.
    #[must_use]
    pub const fn byte_symbol(self) -> FileSize {
        FileSize { byte_symbol: true, ..self }
    }

    fn decimals_of(&self, unit: SizeUnit) -> u8 {
        let above_bytes = (unit as usize).checked_sub(1);
        above_bytes.and_then(|i| self.decimals.get(i)).copied().unwrap_or(0)
    }

    /// The unit, the number in it and how many decimals to show.
    fn scale(&self, bytes: u64) -> (SizeUnit, f64, u8) {
        let step = f64::from(self.step);
        let low = self.smallest.min(self.largest);
        let in_unit = |unit: SizeUnit| bytes as f64 / step.powi(unit as i32);
        let mut at = UNITS.iter().rposition(|&u| u >= low && u <= self.largest && in_unit(u) >= 1.0).unwrap_or(low as usize);
        loop {
            let unit = UNITS.get(at).copied().unwrap_or(SizeUnit::Tera);
            let mut decimals = self.decimals_of(unit);
            let mut value = in_unit(unit);
            if bytes > 0 && value < 1.0 {
                // Something is not nothing: round up.
                let scale = 10f64.powi(i32::from(decimals));
                if scale.is_finite() {
                    value = (value * scale).ceil() / scale;
                }
            }
            let rounded: f64 = format!("{:.*}", usize::from(decimals), value).parse().unwrap_or(value);
            if rounded >= step && unit < self.largest {
                at += 1;
                continue;
            }
            if self.whole_from.is_some_and(|whole| rounded >= f64::from(whole)) {
                decimals = 0;
            }
            return (unit, value, decimals);
        }
    }
}

impl I18n {
    /// A size in bytes in the unit that suits it.
    #[must_use]
    pub fn file_size(&self, lang: Lang, bytes: u64, style: FileSize) -> String {
        let (unit, value, decimals) = style.scale(bytes);
        let format = self.format();
        let symbol = (unit as usize).checked_sub(1).and_then(|i| style.symbols.get(i));
        let template = match symbol {
            Some(&symbol) => symbol,
            // Bytes, in words unless a smallest unit left a fraction of one.
            None if !style.byte_symbol => return self.trn(lang, bytes, "{n} byte", "{n} bytes"),
            None => "{n} B",
        };
        self.fill(lang, template, &format.number(value, usize::from(decimals).min(MAX_DECIMALS)))
    }

    /// A value with a unit, such as `{n} px`, translated by a row with context `unit`.
    #[must_use]
    pub fn measure(&self, lang: Lang, value: f64, decimals: usize, unit: &str) -> String {
        let number = self.format().number(value, decimals);
        self.fill(lang, unit, &number)
    }

    fn fill(&self, lang: Lang, unit: &str, number: &str) -> String {
        let template = if lang == Lang::PSEUDO { self.tc(lang, "unit", unit) } else { self.get(lang, "unit", unit).unwrap_or(unit) };
        fmt(template, &[("n", &ltr(number))])
    }
}
