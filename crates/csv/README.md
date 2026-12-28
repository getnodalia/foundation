# Delimited text and SYLK

Contract based on the documented record and field interfaces, the independent Celdas
CSV and SYLK fixtures and Lámina's chart tests. The previous library source is not an
input to this implementation. The model, numeric inference and date order belong to the app.

* Accept UTF-8 with or without a signature and both byte orders of marked UTF-16.
  Other input uses Foundation code pages. Detection of Windows-1256 versus Windows-1252
  is heuristic. Very short or mixed text can be ambiguous.
* Inspect at most twenty nonblank logical rows to choose a comma, semicolon or tab.
  A field may open with a quote and contain line breaks and doubled quotes. Preserve
  quotes in unquoted text. Accept CR, LF and CRLF, including an unterminated final row.
* Visit at most the requested number of fields per row. Keep scanning the rest for
  quoted newlines without allocating their values. Returning false stops before the
  next record. A visit borrows unchanged input, including a quoted field without escapes.
* Quote fields for export only when required. The byte count includes doubled quotes.
* With the default feature, import SYLK values, basic formats, widths and cached or
  shared formulas. Convert R1C1 from the destination cell with checked coordinates.
  Respect the 512 MiB input cap, grid dimensions and 1024 width records. Formula text
  is data. The reader neither evaluates expressions nor runs macros.

Run `cargo test -p nodalia-csv` and `cargo test -p nodalia-csv --no-default-features`
in the crates workspace. Consumers pin the same Foundation revision for the participating
code-page and sheet libraries. Keep the 0.x packages classified as inherited.
