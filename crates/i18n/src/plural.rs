// SPDX-License-Identifier: MIT OR Apache-2.0
//! CLDR's cardinal plural rules (UTS #35), and which translated form a number takes.

use icu_plurals::{PluralCategory, PluralOperands, PluralRules};

use crate::data;

const ORDER: [PluralCategory; 6] =
    [PluralCategory::Zero, PluralCategory::One, PluralCategory::Two, PluralCategory::Few, PluralCategory::Many, PluralCategory::Other];

pub(crate) struct Plurals {
    rules: PluralRules,
    /// The categories the integers 0 to 1000 reach: the forms a translation lists.
    forms: Vec<PluralCategory>,
}

/// The language of a locale code, if CLDR has plural rules for it.
pub(crate) fn language(code: &str) -> Option<&str> {
    let language = code.split(['-', '_']).next()?;
    data::PLURAL_LANGUAGES.binary_search(&language).ok().map(|_| language)
}

impl Plurals {
    /// The rules of a lowercase locale code.
    pub(crate) fn load(code: &str) -> Option<Self> {
        let language = language(code)?;
        // CLDR's `pt` is Brazil's; elsewhere Portuguese counts as in Portugal.
        let tag = if language == "pt" && code != "pt-br" { "pt-PT" } else { language };
        let locale: icu_locale_core::Locale = tag.parse().ok()?;
        let rules = PluralRules::try_new_cardinal_with_buffer_provider(data::core()?, locale.into())
            .map_err(|error| log::error!("plural rules of {code}: {error}"))
            .ok()?;
        let mut reached = [false; ORDER.len()];
        for n in 0..=1000u32 {
            let category = rules.category_for(n);
            if let Some(slot) = ORDER.iter().position(|&c| c == category).and_then(|i| reached.get_mut(i)) {
                *slot = true;
            }
        }
        let forms = ORDER.iter().zip(reached).filter_map(|(&category, reached)| reached.then_some(category)).collect();
        Some(Self { rules, forms })
    }

    pub(crate) fn count(&self) -> usize {
        self.forms.len()
    }

    /// Which form `number` takes. A category without a form of its own takes `few` if there is
    /// one (Russian decimals), else the last (French "many").
    pub(crate) fn form(&self, number: PluralOperands) -> usize {
        self.position(self.rules.category_for(number))
    }

    /// The form for what is not a finite number.
    pub(crate) fn other(&self) -> usize {
        self.position(PluralCategory::Other)
    }

    fn position(&self, category: PluralCategory) -> usize {
        let find = |wanted| self.forms.iter().position(|&form| form == wanted);
        find(category).or_else(|| find(PluralCategory::Few)).unwrap_or(self.forms.len().saturating_sub(1))
    }
}
