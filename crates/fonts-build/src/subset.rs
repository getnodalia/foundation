// SPDX-License-Identifier: MIT OR Apache-2.0
//! Cutting an interface face down to the characters the app's catalogs use.

use std::collections::BTreeSet;
use std::panic::{AssertUnwindSafe, catch_unwind};

use skera::{DEFAULT_DROP_TABLES, Plan, SubsetFlags, subset_font};
use skrifa::raw::TableProvider;
use skrifa::raw::collections::IntSet;
use skrifa::string::StringId;
use skrifa::{FontRef, Tag};

/// Kept whether the catalogs use them or not: CJK punctuation, kana and full-width forms.
const ALWAYS: [(u32, u32); 4] = [(0x3000, 0x303f), (0x3040, 0x30ff), (0x31f0, 0x31ff), (0xff00, 0xffef)];

pub(crate) enum CutError {
    NotTrueType,
    Failed(String),
}

/// A font holding the glyphs of `characters` from face `index` of `font`.
pub(crate) fn cut(font: &[u8], index: u32, characters: &BTreeSet<char>) -> Result<Vec<u8>, CutError> {
    // The subsetter is not written for hostile fonts, so a panic in it is an error here.
    catch_unwind(AssertUnwindSafe(|| cut_unguarded(font, index, characters)))
        .unwrap_or_else(|_| Err(CutError::Failed("the subsetter stopped on this font".to_owned())))
}

fn cut_unguarded(font: &[u8], index: u32, characters: &BTreeSet<char>) -> Result<Vec<u8>, CutError> {
    let failed = |error: &dyn std::fmt::Display| CutError::Failed(error.to_string());
    let index = if font.starts_with(b"ttcf") { index } else { 0 };
    let font = FontRef::from_index(font, index).map_err(|error| failed(&error))?;
    if font.table_data(Tag::new(b"glyf")).is_none() || font.head().is_err() {
        return Err(CutError::NotTrueType);
    }
    let mut unicodes = IntSet::<u32>::empty();
    unicodes.extend(characters.iter().map(|&c| u32::from(c)));
    for (first, last) in ALWAYS {
        unicodes.insert_range(first..=last);
    }
    let mut drop_tables = IntSet::<Tag>::empty();
    drop_tables.extend(DEFAULT_DROP_TABLES.iter().copied());
    let mut name_ids = IntSet::<StringId>::empty();
    name_ids.extend((0..=6).map(StringId::new));
    let plan = Plan::new(
        &IntSet::empty(),
        &unicodes,
        &font,
        SubsetFlags::default(),
        &drop_tables,
        &IntSet::all(),
        &IntSet::all(),
        &name_ids,
        &IntSet::all(),
    );
    subset_font(&font, &plan).map_err(|error| failed(&format_args!("{error:?}")))
}
