# nodalia-i18n

Translation catalogs and lookup, plural rules, placeholder filling with bidi isolation, locale
matching, region formats, number formatting and parsing, file sizes, search folding, and script and
direction of a language tag. The feature `collate` adds the `Collator`.

Catalogs follow nodalia-i18n's `docs/catalog-format.md`. The data in `src/data/` is under the
Unicode License v3 (`NOTICE`, `LICENSE-UNICODE`); `tools/generate.sh` rebuilds it from the public
CLDR and ICU releases. The `icu_*` crates are pinned to the data generator's minor version.

## Behaviour to know about

The public API is that of the previous crate. Choices made where the specification said nothing,
which may differ from it:

- A language without an entry in the table of usual scripts is taken to be written in the script
  `scripts` gives, so a tag in another script (`es-Cyrl`) matches only catalogs in that script.
- A numbering system (`-u-nu-`) the data has no symbols for keeps the locale's marks; an unknown one
  is ignored.
- `number` and `percent` write at most 1100 decimals (no `f64` has more).
- `parse` counts the space characters as one kind of grouping mark, and the two apostrophes too.
- With Turkish or Azeri rules and accents kept, `I` followed by a combining dot above folds to `i`.
- `Region::from_tag` also reads `@measure=` and `@hours=`.
- `Collator::sort_by_key` builds one sort key for each item, so it needs memory in proportion to the
  text sorted.

No longer depended on: `writeable` and `unicode-bidi`.

## Performance

`cargo bench` in `rewrites/i18n/`, 40 locales of 3000 rows. "Before" is the baseline recorded for the
previous crate on a shared 4-core Xeon at 2.10 GHz with rustc 1.97.0; it was not run again beside
this one.

| Case | Before | 1.0.0 |
|---|---|---|
| `new`, 40 locales | 690 us | 14 us |
| `new` and first lookup | 3.19 ms | 1.00 ms |
| `t` hit / miss | 160 / 154 ns | 31 / 23 ns |
| `tc`, context miss | 173 ns | 43 ns |
| `trn` | 751 ns | 227 ns |
| `fmt` ltr / rtl | 217 / 260 ns | 87 / 85 ns |
| `Format::from_tag` | 1.65 us | 1.15 us |
| `number` / `parse` | 411 / 408 ns | 146 / 146 ns |
| `match_tag` | 320 ns | 224 ns |
| `fold`, mixed text | 13.5 MB/s | 97 MB/s |
| `fold`, ASCII | 12.8 MB/s | 1287 MB/s |
| `matches` | 294 MB/s | 854 MB/s |
| `Collator::new` | 1.38 us | 1.15 us |
| sort 5000 names | 17.3 ms | 2.89 ms |

Size added to a release binary that uses the whole API (x86-64 Linux, LTO, stripped): 423 KiB, and
1.31 MiB with `collate`. The previous crate's size was not measured.
