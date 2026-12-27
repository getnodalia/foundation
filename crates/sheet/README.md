# nodalia-sheet

Shared Rust types for Celdas and the spreadsheet import paths in Letra and Lámina.
This crate owns addresses, selections, values, formula error literals, style choices,
built-in format IDs and the indexed RGB palette. Container parsing, workbook IO,
formula evaluation and locale-specific formatting stay with their respective engines.

## Migration

Pin `nodalia-sheet` to version `=1.0.0` and the same full Foundation revision in
the format workspace and the app. In the generated library catalogue, add
`nodalia-sheet` alongside the existing pins for the selected source. Keep all reader
dependencies on that output revision. In Celdas the reader re-exports the types.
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
