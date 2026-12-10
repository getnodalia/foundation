# Engineering maturity matrix

Revision 1, 2026-12-10. One vector of 15 axes per app, not one percentage. Levels are the evidence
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

## Axes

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

- **Ábaco** (0.21.0, matrix `abaco/docs/parity.md` rev 11): ~1000 tests; engines verified against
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
