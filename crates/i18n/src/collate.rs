// SPDX-License-Identifier: MIT OR Apache-2.0
//! Sorting as a language orders its letters (UTS #10 with CLDR's tailorings).

use std::cmp::Ordering;

use icu_collator::options::CollatorOptions;
use icu_collator::preferences::CollationNumericOrdering;
use icu_collator::provider::{
    CollationDiacriticsV1, CollationJamoV1, CollationMetadataV1, CollationReorderingV1, CollationRootV1, CollationSpecialPrimariesV1,
    CollationTailoringV1,
};
use icu_collator::{CollatorBorrowed, CollatorPreferences};
use icu_locale_core::Locale;
use icu_normalizer::provider::{Baked, NormalizerNfdDataV1, NormalizerNfdTablesV1};
use icu_provider::buf::AsDeserializingBufferProvider;
use icu_provider::{DataError, DataProvider, DataRequest, DataResponse};

use crate::data;

/// The collation data is compiled in here, the decompositions in `icu_normalizer`.
struct Source(&'static data::Provider);

macro_rules! from_blob {
    ($($marker:ty),*) => {$(
        impl DataProvider<$marker> for Source {
            fn load(&self, request: DataRequest<'_>) -> Result<DataResponse<$marker>, DataError> {
                self.0.as_deserializing().load(request)
            }
        }
    )*};
}

macro_rules! from_normalizer {
    ($($marker:ty),*) => {$(
        impl DataProvider<$marker> for Source {
            fn load(&self, request: DataRequest<'_>) -> Result<DataResponse<$marker>, DataError> {
                Baked.load(request)
            }
        }
    )*};
}

from_blob!(
    CollationDiacriticsV1,
    CollationJamoV1,
    CollationMetadataV1,
    CollationReorderingV1,
    CollationRootV1,
    CollationSpecialPrimariesV1,
    CollationTailoringV1
);
from_normalizer!(NormalizerNfdDataV1, NormalizerNfdTablesV1);

/// A locale tag, BCP 47 or glibc.
fn locale_of(tag: &str) -> Locale {
    let (name, modifier) = tag.split_once('@').unwrap_or((tag, ""));
    let name = name.split_once('.').map_or(name, |(name, _)| name).replace('_', "-");
    let script = match modifier {
        "latin" => Some("Latn"),
        "cyrillic" => Some("Cyrl"),
        _ => None,
    };
    let name = match (script, name.split_once('-')) {
        (Some(script), Some((language, rest))) => format!("{language}-{script}-{rest}"),
        (Some(script), None) => format!("{name}-{script}"),
        (None, _) => name,
    };
    name.parse().unwrap_or(Locale::UNKNOWN)
}

/// Compares text in a language's order: digit runs by value, and what the language holds equal by
/// code point.
pub struct Collator {
    /// `None` if the data cannot be read, leaving code point order.
    inner: Option<icu_collator::Collator>,
}

impl std::fmt::Debug for Collator {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("Collator").finish_non_exhaustive()
    }
}

impl Collator {
    /// The order of a locale; unknown ones use the root order.
    #[must_use]
    pub fn new(locale: &str) -> Collator {
        let inner = data::collation().and_then(|provider| {
            let mut preferences = CollatorPreferences::from(&locale_of(locale));
            preferences.numeric_ordering = Some(CollationNumericOrdering::True);
            icu_collator::Collator::try_new_unstable(&Source(provider), preferences, CollatorOptions::default())
                .map_err(|error| log::error!("collation of {locale}: {error}"))
                .ok()
        });
        Collator { inner }
    }

    fn borrowed(&self) -> Option<CollatorBorrowed<'_>> {
        self.inner.as_ref().map(icu_collator::Collator::as_borrowed)
    }

    /// The order of two texts.
    #[must_use]
    pub fn compare(&self, a: &str, b: &str) -> Ordering {
        self.borrowed().map_or(Ordering::Equal, |collator| collator.compare(a, b)).then_with(|| a.cmp(b))
    }

    /// Sort `items` by their text. Items with the same text keep their order.
    pub fn sort_by_key<T>(&self, items: &mut [T], key: impl Fn(&T) -> &str) {
        let Some(collator) = self.borrowed() else {
            items.sort_by(|a, b| key(a).cmp(key(b)));
            return;
        };
        // One sort key for each item is much less work than comparing the texts again and again.
        let mut keys: Vec<u8> = Vec::new();
        let mut order: Vec<(usize, usize, usize)> = Vec::with_capacity(items.len());
        for (index, item) in items.iter().enumerate() {
            let start = keys.len();
            // Writing to a `Vec` cannot fail.
            let Ok(()) = collator.write_sort_key_to(key(item), &mut keys);
            order.push((start, keys.len(), index));
        }
        let text = |index: usize| items.get(index).map(&key);
        order.sort_by(|a, b| keys.get(a.0..a.1).cmp(&keys.get(b.0..b.1)).then_with(|| text(a.2).cmp(&text(b.2))));

        // Where each item has to go, then swap until all are there.
        let mut target = vec![0; order.len()];
        for (position, &(_, _, index)) in order.iter().enumerate() {
            if let Some(slot) = target.get_mut(index) {
                *slot = position;
            }
        }
        for index in 0..target.len() {
            while let Some(&to) = target.get(index)
                && to != index
            {
                items.swap(index, to);
                target.swap(index, to);
            }
        }
    }
}
