# Shared libraries

A new shared repository is created only when at least two apps need the same code and that code
has no better home. Today:

| Need | Where it lives | Notes |
|---|---|---|
| Design tokens, widgets, icons, fonts | `getnodalia/nodalia-design` | packages per toolkit (see [ndl.md](ndl.md)) |
| Update check and update dialog | `nodalia-design/packages/update` (`nodalia-update` crate) | one contract for every app's updater |
| Window, UI helpers, PDF (Rust desktop apps) | `nodalia-*` crates on `nodalia/libs` in `getnodalia/foundation` | generated from the upstream mirror; see [vendor/README.md](../vendor/README.md) |
| Bitmap samples, PNG rows, image metadata and reduction | [raster](../crates/raster) | Decode supported BMP and QOI samples directly to the target buffer. For static PNG use bounded rows. Keep unsupported layouts on their tested fallback. See the [BMP comparisons](../rewrites/raster). |
| GIF stills and playback | [raster](../crates/raster/src/gif.rs) | Read the logical screen, decode a still or borrow composited RGBA frames with explicit pixel and frame budgets. |
| Embedded images, file data and font manifests | [base64](../crates/base64) | Use the standard padded codec for new formats. For wrapped clipboard input, use `decode_wrapped` with the import byte limit. Lámina commands use `decode_compat` and Forja files use `decode_legacy_file`. Ánima documents use `decode_padded_blocks`. Celdas uses `decode_workbook` for JSON blobs and command payloads. Keep MIME for mail and multipart messages. |
| File publication | [atomic](../crates/atomic) | Stage documents beside their target, detect intervening edits and publish completed writes. Use private creation for settings and recovery. |
| Downloaded gzip parts | [inflate](../crates/inflate) | Feed arbitrary chunks of a single member to `GzipFeed::push`. Set a total output budget and require `finish` before accepting the result. Optional header metadata must fit in the 128 KiB header limit. |
| Raw DEFLATE and gzip output | [deflate](../crates/deflate) and [gzip](../crates/gzip) | ZIP and gzip share the block encoder. Dense byte alphabets enable an exact negative prefix filter. Repeated-byte matches update the window in batches. Neither path changes the encoded stream. Use Gz for streamed documents. Mark already compressed ranges with packed(true) and finish the stream before publishing. |
| Ánima project envelopes | [anima-format](../crates/anima-format) | Supply the path table to the model decoder in file order. The editor selects compatible schema versions and applies the file size limit. |
| GIMP palettes | [palette](../crates/palette) | Read bounded UTF-8 GPL input. Keep colour order and literal names. Applications decide how to display unnamed colours. |
| Lámina native presentations | [lamina-format](../crates/lamina-format) | Keep the ZIP signature and JSON envelope in Foundation. The app maps media, chart and VBA parts and sets their limits. Use `read_charged` for the shared allowance. |
| Lienzo document manifests | [lienzo-format](../crates/lienzo-format) | Read the bounded JSON envelope and apply schema upgrades before decoding layers. Use the validated tile and blob names for bundle access. The editor owns ZIP, object budgets and the full-resolution composite. |
| Pluma document envelopes | [pluma-format](../crates/pluma-format) | Read and write versions 1 to 4. Use Contents to skip previews and PDFs. Share a tail budget with Entries and validate compressed input through EOF. |
| Zlib image and PDF streams | [zlib](../crates/zlib) | Encode complete resources or feed one band at a time. Bound decoded bytes and read to EOF to verify Adler-32. For embedded data use read_zlib_record with an exact size or read_zlib_bounded_record with an upper bound. Both return the following field intact. |
| Document ZIP containers | [zip](../crates/zip) | Read single-disk archives with explicit limits. Reuse the directory for lookups and borrow stored parts. Write reproducible stored or DEFLATE entries. |
| CSV and TSV records, legacy SYLK workbooks | [csv](../crates/csv) | Use the borrowed row visitor for imports. Disable the default SYLK feature for delimited text alone. |
| Spreadsheet addresses, ranges, cell values and style indices | [sheet](../crates/sheet) | Pin the same revision in readers and in applications exchanging these types. See the [migration notes](../crates/sheet/README.md). |
| Document links and text decoding | [docpath](../crates/docpath) and [codepage](../crates/codepage) | Independent 1.0 implementations. Use the [Rust starter](../templates/rust-app/) for new consumers |
| XML, localization, font builds and web integration | [xml](../crates/xml), [i18n](../crates/i18n), [fonts-build](../crates/fonts-build), [web-api](../crates/web-api), [web-host](../crates/web-host) | Check the target and feature set before migrating existing consumers |
| Fonts build input | `nodalia/fonts` in `getnodalia/foundation` (`NODALIA_FONTS_DIR`) | never committed into app repositories |
| Translations build input | `nodalia/i18n` in `getnodalia/foundation` (`NODALIA_I18N_DIR`) | pinned per app by `nodalia-i18n.rev` |
| Enterprise libraries (audit log now; identity, organizations, event schema, blob store planned) | `nodalia-*` crates on `nodalia/enterprise` in `getnodalia/foundation` | hand-written, not generated; consumed by git rev; design in [status/enterprise-infrastructure.md](../status/enterprise-infrastructure.md) |
| Engineering engines (units, numerics, aerospace, calculation trace, formula library) | `nodalia-*` crates in `getnodalia/abaco`, consumed by git rev | contracts in [engineering-contracts.md](engineering-contracts.md); move to their own repository when a maintainer creates it |
| CI/CD | this repository | reusable workflows |

Not created, and why:

- **Preferences/configuration, logging, error handling**: each app already has a working model
  that fits its toolkit (GTK `KeyFile`, egui serde state, Qt settings). A common crate would wrap
  them without removing any code. Revisit when two apps share the same storage format.
- **Telemetry**: Nodalia apps collect none. Local diagnostics stay in each app's log.
- **Installer/app store integration**: `getnodalia/tienda` is the store; apps expose standard
  AppStream metadata rather than a library.
- **Inter-component messaging**: Vinilo's NDJSON sidecar protocol and the egui apps' control
  channel are app-specific contracts; keep them in their apps.

Shared code never depends on an app, and no two shared repositories depend on each other in a
cycle.

## Moving a consumer

A package name alone cannot identify its implementation. Check the version and Git revision in
`Cargo.lock`. The 0.x packages on `nodalia/libs` and the 1.0 workspace in `crates/` can share a name.
Use the full commit from the reviewed Foundation tree. Keep unrelated pins in place.

Run `cargo tree --workspace --target all -i nodalia-docpath` (or the package being moved).
If multiple versions appear, inspect each with its own package ID. A workspace dependency changes
only consumers inheriting that entry. A library pinned elsewhere may still introduce the old
implementation, and types from the two versions are distinct. Check the graph again after the
change, review the lockfile diff and run the app's gate and the relevant
[contract tests](../rewrites/). Report both versions if both remain.

### Check a group of applications offline

Run `python3 scripts/provenance.py consumers ../letra/Cargo.lock ../pluma/Cargo.lock`
from Foundation. Add `--json` for full Foundation commit IDs. The command reads each file
separately. It needs no downloads and does not change the published provenance figures.

Each row represents one crate listed under `[own]` in the provenance configuration.
The last column names packages that still request the 0.x interface. Follow those callers
before removing a compatibility patch. The inventory includes all locked targets and optional
dependencies. It cannot tell which packages a given binary linked.

| State | Meaning |
|---|---|
| `foundation` | One pinned Foundation implementation at version 1 or later |
| `via-compat` | That implementation plus a pinned 0.x Nodalia Design package whose only dependency is that exact name and version |
| `legacy` | Only 0.x packages from Foundation |
| `mixed` | Several Foundation targets or both generations from Foundation |
| `unverified` | A source, revision or dependency edge needs manual review |

The inventory reports the shape of the dependency graph. Inspect the compatibility package
at its pinned revision to verify the re-export. Check the source and tests before switching.

### Reconciling parallel migrations

Use the [next inventory](../status/provenance/next-2026-12-31.md) to find the affected consumers.
Check the current heads before editing. When two branches move the same crate, resolve the
manifest and its adapters first, then regenerate the lockfile. Compare before and after with

```sh
python3 scripts/provenance.py consumers --fail-on-split ../trama/Cargo.lock ../lamina/Cargo.lock
```

A split means the same application locks more than one Foundation revision of a tracked
1.x or newer crate. The extra lines show direct callers per revision. In JSON this is
`pin_callers`, keyed by full commit. Unqualified edges appear only when unambiguous. A dash
means there is no uniquely identified direct caller in the lockfile. Use Cargo to check
features and individual targets. The opt-in flag returns 1 for a split and 2 for an input
error. Different pins across separate applications are fine. Keep the existing default
report for repositories still aligning adapters.

### Retiring a forwarding package

Applications can move a library that still requests a 0.x path dependency onto
Foundation 1.0 without changing its code or replacing its neighbours. The
[direct library catalogue](../status/direct-libraries.json) records the source snapshot,
the exact Foundation commits for the dependencies in use, and the resulting commit.
Each application chooses a full commit ID. `nodalia/libs-direct` retains those commits.
The original generated branches and the weekly mirror process stay untouched.

Each derived tree differs from its first parent only in the selected paths in
`[workspace.dependencies]` in the root Cargo.toml. The optional second parent retains
the preceding snapshot. The application still compiles the original UI and format
libraries, which count as inherited. Only the selected dependencies use the new
implementation. Preserve the same Foundation revisions as the old forwarding packages.
Letra uses a separate XML revision for Strict OOXML.

From a Foundation clone with the source, target and derived objects available, verify the
tree, parent order and pins of every snapshot without a checkout or index changes.

```sh
python3 scripts/direct_libs.py
```

For another library, append a row to the tracked catalogue with full source and
dependency commit IDs and a null output commit. Run `python3 scripts/direct_libs.py --generate-last`
in that checkout. It verifies all older rows before building an object. Record the
printed commit ID and run verification again. The script does not move any branch.
Keep the chain fast-forward only.

Move each connected group of packages from the same Git source together to preserve
type identity. Keep unrelated pins, including PDF backends. Remove a compatibility
patch only when its last caller moves. Check all targets in the lockfile with
`provenance.py consumers` and run the application's normal CI before merging. Reverting
the consumer PR restores the previous graph.
