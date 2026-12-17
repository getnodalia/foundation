# App readiness registry

Status: revision 1, 2026-12-09. One row per app. Every number is the app's own estimate from its
`ROADMAP.md` and `docs/target-app-parity.md` on `main`; it has **not** been re-checked against the
competitor, and "ready for real work" is a weighted estimate, not a measurement. Update a row in the
same PR that moves its evidence, and bump the revision. No row says anything is externally validated
unless the Evidence column cites a test or a reproducible run.

Levels for the evidence column: 0 none, 1 own synthetic tests only, 2 round trip of files we authored,
3 files from the reference software or an open corpus, 4 reviewed by a person using the reference
product. Every app below is at 1 or 2 unless its row says otherwise.

> **2026-12-17:** these estimates come from matrices last reviewed in October and November and are
> inherited from upstream projects; treat them as `legacy (not re-evaluated)` until each app re-scores
> under [parity-matrix-schema.md](../standards/parity-matrix-schema.md). See [parity-audit.md](parity-audit.md).

## Office and Creator (priority apps)

| App | Competitors | Version | Stage | Ready for real work (est.) | To beta (est. agent hours) | Evidence level | Main blockers | Last verified change |
|---|---|---|---|---|---|---|---|---|
| [letra](https://github.com/getnodalia/letra) | Word, Writer | 0.8.0 | alpha | ~60% | 150–230 | 2 | Real Word corpus; crashes and layout fidelity (gaps 1-3) | 2026-12-04 `main` |
| [celdas](https://github.com/getnodalia/celdas) | Excel, Calc | 0.9.0 | alpha | ~50% | 160–240 | 2 | XLSX never checked in Excel; large workbooks; slicers, timelines and data model dropped on save | 2026-12-09: skipped slicers named in the open warning (celdas#84) |
| [lamina](https://github.com/getnodalia/lamina) | PowerPoint, Keynote | 0.6.2 | alpha | ~55% | 120–210 | 2 | No PowerPoint reference corpus; localization; presenter on second display | 2026-12-09: media playback options written back to PPTX (lamina#77) |
| [pluma](https://github.com/getnodalia/pluma) | Illustrator, Affinity Designer | 0.2.4 | alpha | ~62% | 170–270 | 2 | Reliable `.ai` exchange (public specs only, no Adobe software used) | 2026-12-04 `master` |
| [trama](https://github.com/getnodalia/trama) | Figma, Sketch | 0.7.0 | alpha | ~53% | 155–280 | 2 | Multiplayer, localization, plugins, `.fig` import tail | 2026-12-09 `main` (29 languages, trama#43) |

## How to read it

- Not recorded here yet: CI state, distribution state and dependencies. Add them per row when they
  are read from the repositories, not from memory.
- Engineering and Enterprise apps keep their own matrices (see `enterprise-integration.md` and each
  repository's `docs/parity.md`); link them here when this registry grows to cover them.
- The 2026-12-09 audit found stale gap entries (Lámina #60 was already fixed), so a gap list that is
  not dated with a commit is a lead, not a fact. Re-verify against the code before working from it.
