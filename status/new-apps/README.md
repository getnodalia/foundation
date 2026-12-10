# New apps: pre-work

Status: revision 1, 2026-12-10. Dossiers for Atlas, Onda and Relieve, written before any build, as
the 2026-12-10 expansion directive asks (section 26). They are proposals with evidence read from the
repositories; nothing here is built. All three repositories exist, **empty**, and are reused.

| App | Suite | Dossier | State |
|---|---|---|---|
| Atlas | Engineering | [atlas.md](atlas.md) | P |
| Onda | Creator | [onda.md](onda.md) | P |
| Relieve | Creator | [relieve.md](relieve.md) | P |

## Gate before major investment

An app leaves "foundations" only when its dossier is accepted by Daniel and these hold:

1. The shared crate(s) it depends on exist with a second consumer, or the dossier says why not.
2. Every dependency has its licence checked against [dependencies.md](../../standards/dependencies.md)
   and a row in [oss-reuse.md](../../standards/oss-reuse.md).
3. The first milestone is defined as a working engine, a real interface, a CLI where it applies,
   documentation and tests (acceptance list in the dossier). No empty application, demo or
   placeholder release is published as a product; the first release needs that milestone.
4. The maturity matrix (A coverage, B real work, C evidence) is created in the app repository at
   the first commit, with every cell `P` or `–`.
5. Name, portrait icon and accent: Daniel delegated the choice on 2026-12-10, so Atlas (Mercator),
   Onda (Helmholtz) and Relieve (Dürer) are the working choices; artwork and accents are made in
   `nodalia-design`.

Intensity: about 5 % of effort across the three together, Atlas first. Foundations means types,
file readers, a CLI and tests, not an interface, until the gate passes. An app thread that is
blocked on a critical defect in a main app takes priority.

## Common conventions for the three

- Rust only; egui with `nodalia-theme`; engines never depend on egui, eframe or winit; layers
  checked by `cargo xtask layers`.
- Everything is a command; the CLI, control channel and MCP dispatch by id; programmatic calls
  never open dialogs (the pattern of Forja, Torno, Pluma, Toma).
- No `unwrap`, `expect`, `panic!` or `unsafe` outside tests; all file input is hostile; bounded
  recursion and allocations; a crash fix lands with a regression test.
- Clean room, asset attribution rows, SPDX headers, 29-language i18n target from the first string,
  Spanish complete before the first release.
- Real files from `nodalia-corpus` (fixed regression set and a separate exploratory set); files
  never enter the app repositories.
- Maintenance estimates are order-of-magnitude judgements, not measurements.
