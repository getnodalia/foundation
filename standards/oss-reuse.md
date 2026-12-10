# Reuse of open-source engines

Status: revision 1, 2026-12-10. Implements section 20 of the 2026-12-10 expansion directive. It
decides **how** an open-source project may be used; it does not decide to adopt any. Licences
below are written from the maintainers' published licences as known on this date and **were not
re-read from each upstream repository in this revision**: an adoption pull request must link the
upstream `LICENSE`, record the exact version and commit, and correct this table if it differs.
The other criteria of the directive (security history, performance, portability, API stability,
integration cost) were **not measured** here; they are stated as questions to answer in the
adoption PR, not as findings.

## Ways to use a project

| Mode | Meaning | Allowed when |
|---|---|---|
| Dependency | linked into the app (crate, static or dynamic library) | licence is on the [allowlist](dependencies.md), or the app's own licence is compatible and recorded; builds free on standard runners; no secret or network need |
| Optional feature | same, off by default, never needed for the first milestone | the default build and the release artefacts work without it |
| Test oracle | run by the test harness or a developer, never linked, bundled or shipped | always, if the tool is installable on free CI; outputs are compared, not copied |
| Reference reading | learning from public papers and documentation | the licence does not restrict reading; never for code under a licence we cannot comply with (copyleft code is never read while implementing the same feature: the clean-room rule of the apps) |
| Not used | | |

"No wrappers": an app feature never launches another program to do its work (Circuito, Ábaco rules).
An oracle is not a feature. Anything shipped runs without the external tool.

## Standing rules this must not contradict

These predate the directive; where an evaluation would reverse one, the row says **conflict** and
the decision belongs to Daniel, not to this document.

- Own libraries rule: nothing depends on another organisation's `craft-*` code; Nodalia's own crates first.
- Torno: own B-rep kernel `nodalia-brep`, no Open CASCADE. Vortia: Rust-only with its own mesher, no Gmsh.
- Luz and several apps: pure Rust in the product, no C/C++ dependencies. Check each app's `AGENTS.md`.
- Free CI only: a dependency needing a paid service or a self-hosted runner is out.

## Evaluation, provisional

Licence column: as known 2026-12-10, to be verified at adoption. "Compatible" means with an app that
is `MIT OR Apache-2.0`.

| Project | Licence | Compatible as dependency | Candidate use | Provisional verdict |
|---|---|---|---|---|
| GDAL | MIT-style (X/MIT) | yes | Atlas formats | oracle first; optional feature if pure-Rust readers prove insufficient; C++ build and system libraries are a portability cost |
| PROJ | MIT | yes | Atlas coordinate transforms | oracle first; `proj4rs` or own code as default; datum-grid data has its own licences to check |
| GEOS | LGPL-2.1 | not by static linking | Atlas geometry ops | not used; `geo` crates (MIT or Apache-2.0) and own code; oracle only |
| `geo`, `geo-types`, `geozero`, `shapefile`, `las`, `tiff` (Rust crates) | MIT and/or Apache-2.0 | yes | Atlas | preferred path; each needs a fuzz/hostile-input review |
| Open CASCADE | LGPL-2.1 with exception | needs review | Torno/Forja kernels | **conflict** with Torno's own-kernel decision; not used; oracle only if ever installable on CI |
| Gmsh | GPL-2.0-or-later (with linking exception for some uses) | no | Vortia meshing | **conflict** with Vortia's no-Gmsh decision; not used; oracle only |
| OpenModelica | OSMC-PL / GPL-3 family | no (compiler) | Ábaco Modelica | not used as code; read the Modelica **language specification** (open) and implement; the Modelica Standard Library is BSD-3 and may be vendored after a check; OpenModelica may serve as an oracle |
| FMI standard (FMI 2.0/3.0) | headers BSD-2; specification CC-BY-SA | yes (headers) | Ábaco FMU import/export | implement from the specification; a Rust FMU host is Nodalia's own code |
| DWSIM | GPL-3 | no | Ábaco process engineering | oracle only; thermodynamic data from published sources with provenance |
| ngspice | BSD-3 (core) | yes | Circuito | already an oracle; not linked |
| OpenFOAM | GPL-3 | no | Vortia | oracle only (already used so) |
| CalculiX | GPL-2 | no | Vortia structures | oracle only (already used so) |
| OpenColorIO | BSD-3 | yes | Lienzo, Luz, Toma, Relieve colour | optional feature or oracle; Toma and Luz have own colour code, no replacement |
| FFmpeg | LGPL-2.1+ / GPL-2+ depending on build | no by default | Toma | oracle and fixture generator only (Toma's rule); never shipped; the directive's OBS comparison is about architecture, not code |
| OBS Studio | GPL-2+ | no | Toma live | reference reading of public documentation only |
| OpenUSD | modified Apache 2.0 (Tomorrow Open Source Technology License) | needs review | Relieve | not first milestone; decide between a Rust reader/writer and an optional binding later |
| CLAP, LV2 | MIT, ISC | yes | Onda hosting | candidate; first plug-in formats |
| VST3 SDK | relicensed to MIT in 2025 per the publisher; earlier GPL-3/proprietary dual | verify date and version | Onda hosting | **verify** before any decision; not first milestone |
| `cpal`, `symphonia`, `rubato`, `hound`, `midly` (Rust crates) | Apache-2.0 / MIT / MPL-2.0 (symphonia, unmodified) | yes | Onda, shared audio | candidates; already partly in the tree (`cpal`) |
| JACK, ALSA libraries | LGPL-2.1 | dynamic linking only | Onda Linux backends | reach through `cpal` or system loading; never bundled statically |
| PipeWire | MIT | yes | Onda Linux backend | via `cpal` or a safe wrapper |
| Cura / CuraEngine, PrusaSlicer, OrcaSlicer, Slic3r | LGPL-3, AGPL-3 | no for MIT/Apache apps | Torno additive manufacturing | none can be embedded without relicensing the app; reference reading of public documentation only; planar slicing and path planning are tractable as Nodalia's own code in `torno` (decision belongs to the Torno CAM thread, which owns `nodalia-cam`) |
| Blender, Ardour, Audacity, LMMS | GPL | no | Relieve, Onda | never read or copied |
| Slicer-adjacent, solver and meshing libraries not listed | – | – | – | evaluated when a need appears |

## What an adoption PR contains

1. Upstream licence file link, version and commit, SPDX id, and the app's licence compatibility.
2. The mode from the table above and why the pure-Rust or own alternative is rejected, with
   evidence (a file the alternative cannot read, a measured number), not a preference.
3. Security: advisories on the dependency, how hostile input is bounded (fuzz or size caps).
4. Portability: builds on Linux, macOS, Windows and wasm where the app promises them, on free runners.
5. Binary size and build time delta.
6. A row in `NOTICE` and `deny.toml`/`cargo deny` clean; third-party code kept with its notice.
7. The exit plan: what replaces it if it is abandoned.

## Decisions

Daniel delegated these on 2026-12-10 ("que haga todo lo que crea mejor"); the recommendations were
applied. Reopen any of them with evidence.

1. **Atlas** starts with pure-Rust code and permissive crates. GDAL, PROJ and GEOS are test oracles
   only; an optional GDAL feature needs its own adoption PR showing a format the Rust path cannot read.
2. **Torno additive manufacturing** gets Nodalia's own slicer inside the Torno CAM work; no slicer
   is embedded or launched.
3. **Modelica** is implemented from the language specification; OpenModelica stays an oracle.
4. **VST3** is not touched until the SDK licence is read from the SDK itself and recorded here.

Names and portraits of the new apps follow the same delegation: Atlas (Mercator), Onda (Helmholtz),
Relieve (Dürer) are adopted as working choices; the portrait artwork and the accent colours still go
through `nodalia-design`.

Revision history: 1 (2026-12-10) first version, licences unverified; 2 (2026-12-10) decisions recorded.
