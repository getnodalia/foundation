# nodalia-sheet

Shared Rust types for Celdas and the spreadsheet import paths in Letra and Lámina.
This crate owns addresses, selections, values, formula error literals, style choices,
built-in format IDs and the indexed RGB palette. Container parsing, workbook IO,
formula evaluation and locale-specific formatting stay with their respective engines.

## References in formulas

Use `formula::Anchor::parse_prefix` to retain each dollar marker and the unconsumed
suffix. `CellRef::parse` uses the same rules for grid positions. `RefKind::shifted`
keeps the original endpoint order. Use `Shift::Copy` for fills, `Shift::Move` for
a block that has already been selected for relocation and `Shift::DefinedName`
for wrapping relative names. An invalid endpoint rejects the entire reference.
Both `push_a1` and `push_r1c1` append directly to a caller's string and keep trim
operators. The host supplies any sheet qualifier.

## Reading cells

- `xlsx::scalar` decodes worksheet values and retains invalid values for diagnostics.
  A missing Boolean stays empty and an invalid one is reported separately from false.
  Use `calendar::xlsx_date` for the date or time payload. It checks Gregorian dates
  and signed offsets, keeps wall time and respects both Excel epochs. Only XLSX in
  the 1900 system accepts the synthetic 29 February 1900. ODS stays Gregorian.
  The ST_Xstring functions process UTF-8 directly and preserve lone surrogates.
- `xlsb::Reader` consumes extracted BIFF12 parts. Use one reader per workbook.
  Read the workbook directory, resolve package relationships, load the optional
  shared string table, then call `worksheet` once per sheet. Collect events in
  a provisional sheet and commit it on success. Malformed input reports the
  byte offset within that part. Consecutive equal inline values share decoded
  text while each occurrence still counts against the workbook allowance.
  Formula records expose their saved values only.
- `biff8::Stream` reads borrowed BIFF record fragments. A chain exceeding 65,536
  fragments fails as a unit. Formula caches distinguish an empty string from a
  following STRING record. RK and BoolErr values share the same conversion rules.
- `ods::value` keeps displayed text separate from a formula's cached result.
  `ods::placements` validates repeats and spans before yielding row-major rectangles.
  Charge the application's cell, text and merge budgets before iterating.

- `formula::ods_to_a1` translates local OpenFormula arithmetic, comparisons,
  IF with both branches, AND, OR, NOT and SUM, COUNT, AVERAGE, MIN and MAX into A1 text for a host parser. Resolve the formula
  namespace before calling it. Pass offsets within a repeated block to adjust
  relative axes. The converter leaves absolute axes fixed and never opens
  external workbooks. Keep the cached result when translation returns `None`
  or the host rejects the expression. Translation alone does not recalculate cells.

- For a repeated block, parse once with `formula::OdsFormula::parse`. Before
  expansion, `reference_cost(rows, cols)` returns the total number of referenced
  cells, counting repeated accesses even across overlapping ranges. Apply the
  workbook budget before rendering a copy with `to_a1(row_offset, col_offset)`.
  When `is_invariant(rows, cols)` is true the host can share one immutable A1
  expression across cells, evaluating it separately in every position.

These functions operate on extracted content. Container handling, rich text,
date system selection and the formula evaluator remain in the file adapters.

## Migration

Pin `nodalia-sheet` to version `=1.0.0` and the same full Foundation revision in
the format workspace and the app. The [reader catalogue](../../status/sheet-libraries.json)
records the three outputs on `nodalia/libs-sheet`. Each has the corresponding
[direct snapshot](../../status/direct-libraries.json) as its first parent, so the
XML and codepage choices remain intact. Later outputs also retain the previous
output as a second parent. In a clone containing the source and output commits,
run `python3 scripts/direct_libs.py --sheet` from the repository root to verify
the manifests, unchanged trees and ordered parents.

Keep all reader dependencies on the app's output revision. In Celdas the reader re-exports the types.
Letra and Lámina also import them directly. A second source revision would create
distinct Rust types even with the same version. Inspect `cargo tree -i nodalia-sheet`
and run the reader and app tests before adopting a snapshot.

## Contract

- A1 input supports absolute markers and mixed case. Positions use zero-based
  row and column offsets. Prefix parsing leaves the remaining UTF-8 input intact.
- Whole rows and columns expand to inclusive bounds. Use `Range::new` to
  normalize a drag in any direction. Inverted public fields denote an empty area.
- An empty string remains distinct from an absent value. Non-finite numeric
  input becomes a numeric error.
- Formats 5–8, 42 and 44 are read as currency patterns and written explicitly.
  Local formats 23–36 have no universal spelling. See ECMA-376 Part 1,
  §§18.8.27 and 18.8.30, and MS-XLS §§2.4.126 and 2.4.188.

Run `cargo test --locked -p nodalia-sheet` from the crates workspace.
