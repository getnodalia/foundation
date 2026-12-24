// SPDX-License-Identifier: MIT OR Apache-2.0
//! Translations and locale behaviour for Nodalia apps.
//!
//! - [`I18n`]: catalogs compiled into the app, lookup with fallbacks, plural counts.
//! - [`fmt`]: placeholders whose values cannot reorder the sentence around them.
//! - [`Format`] and [`Region`]: numbers, percentages and file sizes as the person's region writes
//!   them, and reading them back.
//! - [`Folder`]: folding text for search, with the way back to the source.
//! - `Collator` (feature `collate`): sorting as a language orders its letters.
//!
//! ```
//! use nodalia_i18n::{Embedded, I18n};
//!
//! static CATALOGS: &Embedded = &[("es", "\tOpen\tAbrir\n", "")];
//! let (i18n, problems) = I18n::new(CATALOGS, &["es"]);
//! assert!(problems.is_empty());
//! let es = i18n.match_tag("es_ES.UTF-8").unwrap_or(nodalia_i18n::Lang::EN);
//! assert_eq!(i18n.t(es, "Open"), "Abrir");
//! ```

mod bidi;
mod catalog;
#[cfg(feature = "collate")]
mod collate;
mod data;
mod fold;
mod lookup;
mod numbers;
mod plural;
mod region;
mod size;
mod tags;

pub use bidi::{base_direction, fmt, fmt_plain, isolate, ltr, strip_isolates};
#[cfg(feature = "collate")]
pub use collate::Collator;
pub use fold::{Folded, Folder};
pub use lookup::{Embedded, I18n, Lang};
pub use numbers::{Digits, Format, NumberError, parse_number};
pub use region::{HourCycle, Measurement, Paper, Region};
pub use size::{FileSize, SizeUnit};
pub use tags::{Direction, Han, Script, direction, han, scripts};
