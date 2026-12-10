# Engineering maturity matrix

Revision 2, 2026-12-10 (criteria version 1). Three independent matrices per app (A coverage, B readiness for real work, C evidence) plus the 15-axis lens below; never one percentage. Levels are the evidence
the repository can show today, taken from each app's own parity matrix and test results; where this
revision has no evidence the cell is `–` (not assessed), never a guess. Raising a level needs a
cited test, run or file, and a menu, an example, a translation or a partial implementation does
not count. Update a cell in the PR that moves its evidence and bump the revision.

## Levels

| Code | Level | Meaning |
|---|---|---|
| P | planned | written down, no code |
| E | experimental | runs, own synthetic tests only |
| F | functional | works end to end for the common cases, tested |
| V | verified | agrees with analytic solutions or published references (code and solution verification) |
| A | validated | agrees with an independent tool or experimental data on real cases |
| M | production-mature | used for real work with a support and migration history |

No app is at `M` on any axis. `A` is claimed only where the cell cites an independent comparison.
Certification and regulatory compliance are not levels: none is claimed anywhere.

## Method: three matrices, measured indicators

Daniel's 2026-12-10 methodology. Each app keeps three matrices **in its own repository**
(`docs/parity.md` or equivalent) and this registry holds only the cross-app indicators below, each
with a value, a date and a source. Foundation does not copy per-app percentages: they go stale in
hours. A number here without a source and a date is a bug.

- **A. Functional coverage**: which capabilities exist as engine code. Lives in the app's parity matrix.
- **B. Readiness for real work**: capabilities reachable from the interface, workflows completed
  end to end, published installers, stability. "Engine exists, no UI" counts as A, never B.
- **C. Evidence and validation**: real files opened and **kept without loss**, comparison with an
  independent tool, numerical differences, performance. Synthetic tests count as level 1 only.

Things that are never the same (each needs its own cell): an open PR and an integrated feature; a
version in `Cargo.toml` and a published release; an engine and a user-facing tool; a file imported
and a file preserved whole; a simulation that ran and one that is scientifically right; a synthetic
test and industrial validation.

### Rules for the numbers

1. **Fixed regression corpus** (versioned list of files and their sha256; never shrinks, hard cases
   stay in) and a separate **exploratory corpus** (new files; may change). Report both, separately.
2. **Criteria are versioned.** This registry is on criteria version 1. Changing what counts as
   success bumps the version and the old numbers are restated or marked incomparable; no
   retroactive redefinition to look better.
3. Menus, translations, empty classes and partial implementations never raise a cell.
4. Files needing proprietary hardware or toolboxes are counted separately from stand-alone models,
   not removed from the corpus.

### Cross-app indicators (state at 2026-12-10, from GitHub, not from memory)

| Indicator | Ábaco | Circuito | Vortia | Torno | Forja | Código |
|---|---|---|---|---|---|---|
| Latest **published** release (assets) | v0.23.0 (11) | v0.13.0 (11) | v0.24.0 (6) | v0.5.0 (47) | v0.12.0 (11) | v0.21.0 (11) |
| Newer release only a draft | v0.24.0 | – | v0.25.0 | – | – | – |
| Real-file corpus, fixed set | SLNET 264 models: 40 simulate, 41 with external scripts (last measurement, unrevalidated); MAT: 139 SciPy/pymatreader + MATIO ~70 read | not measured | solids battery (CalculiX, NASA, OpenFOAM, SU2): not tallied here | STEP ladder 170 cases pass (kernel), real STEP losses open | DXF/DWG/SVG/IFC real files, per-file results in `forja/docs` | – |
| Independent-tool comparison recorded | analytic only; Octave/SciPy not yet recorded | closed forms; ngspice per-circuit set exists in app repo, not tallied here | Sod vs exact Riemann; no OpenFOAM tally here | not yet vs Open CASCADE | ezdxf/IfcOpenShell checks | – |
| Workflows completed end to end | 0 recorded | 0 recorded | 0 recorded | 0 recorded | 0 recorded | – |
| Capabilities with UI vs engine-only | not tallied | not tallied | not tallied | not tallied | not tallied | – |
| Critical open errors, cross-platform CI | not tallied | not tallied | not tallied | not tallied | not tallied | – |

"Not tallied" means the app's own repository may hold the number but this registry has not read it
at this revision. The first job of the next revision is to replace each such cell with a value,
a date and a link from the app's matrices (A/B/C). Do not fill them from memory.

## Axes (a second lens, kept from revision 1)

1 Educational utility · 2 Functional coverage · 3 University readiness · 4 Professional readiness ·
5 Enterprise readiness · 6 Scientific reliability · 7 External format compatibility · 8 Performance ·
9 Accessibility · 10 User experience · 11 Automation · 12 Extensibility · 13 Integration ·
14 Security · 15 Maintenance.

## Matrix

| Axis | Ábaco | Circuito | Vortia | Torno | Forja | Nexo | Código |
|---|---|---|---|---|---|---|---|
| 1 Educational utility | E | E | E | P | P | P | P |
| 2 Functional coverage | F | F | F | E | F | E | F |
| 3 University readiness | E | E | E | P | P | P | E |
| 4 Professional readiness | E | E | E | E | E | P | E |
| 5 Enterprise readiness | P | P | P | P | P | P | P |
| 6 Scientific reliability | V | V | V | E | E | – | – |
| 7 Format compatibility | F | F | E | E | F | P | F |
| 8 Performance | – | – | – | – | – | – | F |
| 9 Accessibility | – | – | – | – | – | – | – |
| 10 User experience | F | F | F | F | F | E | F |
| 11 Automation | F | F | F | E | F | E | F |
| 12 Extensibility | E | E | E | P | P | P | F |
| 13 Integration | P | P | P | P | P | P | P |
| 14 Security | – | – | – | – | – | – | – |
| 15 Maintenance | F | F | F | F | F | E | F |

## Evidence behind the cells

- **Ábaco** (published 0.23.0; the evidence below was measured at 0.21.0 and is restated, not re-run; matrix `abaco/docs/parity.md` rev 11): ~1000 tests; engines verified against
  closed forms (control, ODE, linear algebra, orbital); real files: 139 MAT files (SciPy,
  pymatreader) and MATIO datasets read; 86 real Simulink models from the SLNET corpus parse, only 8
  simulate, 824 library-linked blocks are dropped (so Simulink import is **E**, not F; "opens" ≠
  "simulates correctly"). Notebooks and a Manipulate demo exist (educational **E**).
- **Circuito** (0.9.0, `circuito/docs/parity.md` rev 7): own SPICE engine verified against closed
  forms (`.meas`, `.tf`, `.four`, `.step`, Monte Carlo, `.pz`, `.sens`); KiCad import experimental;
  no comparison against ngspice in this registry yet, so no `A`.
- **Vortia** (`vortia/docs/PARITY.md` rev 6, `docs/VALIDATION.md`): FEM, structural dynamics, buckling,
  seismic spectra verified against closed forms; Sod tube against the exact Riemann solution; no
  industrial CFD claim (meshing robustness, turbulence, multiphase not demonstrated).
- **Torno** (`torno/docs/industrial-parity.md` v4): own B-rep kernel is early (planar booleans in
  general position only, degenerate classes refused); kernel ladder cases pass; no CAM, GD&T or
  composites. Scientific reliability **E** until the booleans pass the tier-02 ladder.
- **Forja** (0.11.0, `forja/docs/parity-matrix.md`): DXF/DWG/SVG/IFC exercised on real files with
  external checkers; SVG fills/text/use gaps open; BIM layer and BC3 exist; reliability **E**
  until the external round-trips are recorded as tests per file.
- **Nexo**: repository open, first PR in review; nothing verified.
- **Código** (0.16.0): functional IDE with LSP, terminal, AI editing; performance cell **F** from
  instant-open work, not from a published benchmark; revise when benchmarks exist.

## What blocks the next levels (shared)

- No independent-tool comparison recorded for Circuito (ngspice), Vortia (OpenFOAM), Ábaco
  (Octave/SciPy) → nothing reaches `A`. First targets: ngspice on the RC/RLC/diode circuits,
  Octave on the numerics test set, OpenFOAM on cylinder and nozzle cases.
- Accessibility, security and performance axes have **no** measurement in this revision; first
  step is a per-app checklist (keyboard-only operation, contrast, screen-reader labels; fuzz and
  hostile-file tests; reproducible benchmarks at 1k, 100k and 1M elements).
- Enterprise readiness is `P` everywhere: no managed configuration, no silent install, no
  offline package repository, no LTS. Integration is `P`: the contracts exist (see
  [engineering-contracts.md](../standards/engineering-contracts.md)), no app implements them yet.
- Education: the trace and knowledge crates exist (`abaco` PR), but no UI shows a trace yet.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 1 | 2026-12-10 | First differentiated matrix; levels from existing app matrices, no new measurements |
| 2 | 2026-12-10 | A/B/C method, fixed vs exploratory corpus, criteria versioning, published-release indicator read from GitHub |
