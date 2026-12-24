// SPDX-License-Identifier: MIT OR Apache-2.0
//! The CLDR data compiled in, and the providers that read it.

use std::sync::OnceLock;

use icu_locale_fallback::LocaleFallbacker;
use icu_provider_adapters::fallback::LocaleFallbackProvider;
use icu_provider_blob::BlobDataProvider;

mod tables;

pub(crate) use tables::{PERCENT_LATIN, PERCENT_NATIVE, PLURAL_LANGUAGES};

pub(crate) type Provider = LocaleFallbackProvider<BlobDataProvider>;

fn provider(blob: &'static [u8]) -> Option<Provider> {
    let blob = BlobDataProvider::try_new_from_static_blob(blob).map_err(|error| log::error!("locale data: {error}")).ok()?;
    Some(LocaleFallbackProvider::new(blob, LocaleFallbacker::new().static_to_owned()))
}

/// Decimal symbols, digits and cardinal plural rules of every CLDR locale.
pub(crate) fn core() -> Option<&'static Provider> {
    static CORE: OnceLock<Option<Provider>> = OnceLock::new();
    CORE.get_or_init(|| provider(include_bytes!("data/core.postcard"))).as_ref()
}

/// Collation: the root order and the tailorings.
#[cfg(feature = "collate")]
pub(crate) fn collation() -> Option<&'static Provider> {
    static COLLATION: OnceLock<Option<Provider>> = OnceLock::new();
    COLLATION.get_or_init(|| provider(include_bytes!("data/collation.postcard"))).as_ref()
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Both kinds of table are searched by bisection.
    #[test]
    fn tables_are_sorted() {
        assert!(PLURAL_LANGUAGES.is_sorted());
        assert!(PERCENT_LATIN.is_sorted_by_key(|&(tag, _, _)| tag));
        assert!(PERCENT_NATIVE.is_sorted_by_key(|&(tag, _, _)| tag));
    }
}
