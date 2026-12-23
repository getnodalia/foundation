# Ecosystem map

Status: revision 1, 2026-12-10. The strategic registry of Nodalia: what each app is for, where its
limits are, what it shares, what is planned. It is a map, not a scoreboard: per-app percentages go
stale in hours and live in each app's own `docs/parity.md` and in the matrices linked below. **If
this file disagrees with a repository, the repository wins and this file is the bug.** Every row
that states a fact names where to check it; anything not read from a repository says `unverified`.

Repository state in this revision was read on 2026-12-10 from the checkouts and the GitHub API
(versions from each `Cargo.toml` on `main`; "empty" means no commit).

Companion documents: [parity-audit.md](parity-audit.md), [backlog.md](backlog.md), [dependencies.md](dependencies.md) (2026-12-17 directive), [ecosystem.md](ecosystem.md) (migration and independence per repository),
[apps.md](apps.md) (Office and Creator readiness), [engineering-strategy.md](engineering-strategy.md)
and [engineering-maturity.md](engineering-maturity.md) (Engineering), [enterprise-integration.md](enterprise-integration.md),
[new-apps/](new-apps/) (pre-work for Atlas, Onda and Relieve), [../standards/oss-reuse.md](../standards/oss-reuse.md)
(reuse of open-source engines), [../standards/shared-libraries.md](../standards/shared-libraries.md).

## State vocabulary

One scale for every module, app and integration. It is the scale of
[engineering-maturity.md](engineering-maturity.md) with the words Daniel uses; a cell never claims
more than the evidence it cites.

| Word | Code | Means | Does **not** mean |
|---|---|---|---|
| planned | P | written down, no code | a repository exists |
| experimental | E | runs, own synthetic tests only | opens real files |
| functional | F | works end to end for the common cases, tested, reachable from the interface | handles hard cases |
| verified | V | agrees with analytic solutions or published references | agrees with another tool |
| validated | A | agrees with an independent tool or experimental data on real cases | used by others |
| production-mature | M | used for real work, with a support and migration history | certified |

Never the same thing: an open PR and an integrated feature; a version in `Cargo.toml` and a published
release; an engine and a tool people can reach; a file imported and a file preserved whole; a run
that finished and a result that is right. Certification and regulatory compliance are not states and
are claimed nowhere.

## Suites

| Suite | Apps | Shared pieces (home) |
|---|---|---|
| Engineering | Ábaco, Vortia, Torno, Forja, Circuito, Nexo, Atlas (new) | `nodalia-{units,numerics,aerospace,trace,knowledge}` in `abaco`; `nodalia-theme` `engineering` feature in `nodalia-design`; contracts in [engineering-contracts.md](../standards/engineering-contracts.md) |
| Office | Letra, Celdas, Lámina, Papel | `nodalia-i18n`, `nodalia-fonts`, office Home/Preferences in `nodalia-design` |
| Creator | Lienzo, Pluma, Luz, Pliego, Trama, Ánima, Pulso, Toma, Orbe, Onda (new), Relieve (new) | `nodalia_theme::creator` in `nodalia-design` |
| Enterprise | Ágora, Hito | MLS stack, `hito-client`; see [enterprise-integration.md](enterprise-integration.md) and, for the shared-infrastructure design, [enterprise-infrastructure.md](enterprise-infrastructure.md) |
| Development | Código, Lumbre, Guardian | Lumbre is the local-inference layer other apps may use, never a requirement |
| Personal and system | Buzón, Brújula, Vinilo, Tienda, Nodalix OS, Nodalia Launcher | `nodalia-gtk`, `nodalia-update` |

Código belongs to Development and reaches every engine through CLI, API and MCP (contract below);
it is not part of Engineering.

## Apps: responsibility and limit

"Latest" is the version on `main` read on 2026-12-10, **not** a published release; published
releases and maturity for Engineering are in [engineering-maturity.md](engineering-maturity.md).
Maturity is stated per area there (15 axes); here only the headline stage.

### Engineering

| App | Owns | Does not own (goes to) | Version on main | Stage / matrix |
|---|---|---|---|---|
| Ábaco | maths, units, numerics, symbolic, scripting, block diagrams, aerospace, reproducible calculation | physical-field solvers (Vortia), geometry (Torno, Forja) | see [engineering-maturity.md](engineering-maturity.md) | E–V by area; `abaco/docs/parity.md` |
| Vortia | multiphysics CAE: CFD, FEM, thermal, structures, post-processing | CAD authoring (Torno, Forja), circuit solving (Circuito) | same | E–V; `vortia/docs` |
| Torno | 3D parametric CAD, B-rep kernel `nodalia-brep`, sketch solver, CAM and printing as workspaces | artistic meshes (Relieve), 2D drafting and BIM (Forja) | same | E–F; `torno/docs/industrial-parity.md` |
| Forja | 2D CAD, DWG/DXF, BIM (`forja-bim`), civil (`forja-civil`), budgets (BC3) | territory data and coordinate systems (Atlas), parametric solids (Torno) | same | E–F; `forja/docs/parity-matrix.md` |
| Circuito | schematics, SPICE, PCB, electrical engineering, power systems, PLC, HDL (planned) | field-level electromagnetics (Vortia, planned) | same | E–F; `circuito/docs/parity.md` |
| Nexo | systems engineering, requirements, PDM/PLM, risk and quality records, evidence; the registry for cross-app references | calculation (Ábaco), communication (Ágora), tasks (Hito); not an ERP | 0.1.0-dev | E |
| Atlas | geographic information: layers, coordinate systems, geoprocessing, terrain | civil design (Forja), simulation (Vortia) | repository empty | **P** — [dossier](new-apps/atlas.md) |

### Creator

| App | Owns | Does not own (goes to) | Version on main |
|---|---|---|---|
| Lienzo | raster editing | texture authoring in 3D (Relieve consumes it) | 0.6.0 |
| Pluma | vector illustration | | see `pluma` |
| Luz | photo library and raw development | | 0.4.0 |
| Pliego | page layout | | 0.3.2 |
| Trama | interface design, diagrams, whiteboards, prototypes (planned modules) | technical drawing (Forja) | see `trama` |
| Ánima | 2D animation | 3D animation (Relieve) | 0.3.1 |
| Pulso | motion graphics and compositing | 3D modelling (Relieve), editing (Toma) | 0.4.1 |
| Toma | video editing, live production (planned) | audio production (Onda) | 0.7.0 |
| Orbe | game engine, Rust engine in phases R0–R9, C++ editor kept until parity | general 3D art (Relieve) | 0.4.0-dev |
| Onda | audio workstation | video (Toma), playback of a catalogue (Vinilo) | repository empty; **P** — [dossier](new-apps/onda.md) |
| Relieve | 3D artistic creation | industrial CAD (Torno), game runtime (Orbe) | 0.1.0 released 2026-12-23 (scenes, materials, path tracer, glTF/GLB/OBJ/STL/PLY); dossier [relieve.md](new-apps/relieve.md) predates it |

### Office, Enterprise, Development, personal

| App | Owns | Version on main |
|---|---|---|
| Letra, Celdas, Lámina, Papel | documents, workbooks (BI/ETL planned), presentations, PDF | see [apps.md](apps.md) |
| Ágora, Hito | encrypted chat and basic calls (level 2, tested on loopback only), projects and planning | 0.13.0, 0.11.0 |
| Código | editor and IDE | see `codigo` |
| Lumbre | local AI runtime | 0.1.0 |
| Guardian | review bot | Python, see `guardian` |
| Buzón | mail (calendar and contacts planned) | 0.1.12 |
| Vinilo, Brújula, Tienda, Nodalix OS, Launcher | music client, browser, store, OS, installer | Vinilo 0.3.0 |
| Studium | Daniel's personal repository outside the organisation; optional deep links from Engineering only | – |

## Module or app

Decided per the test in the 2026-12-10 directive: document nature, engine, workflow, audience,
shared components, interface needs, maintenance and independence. Decisions taken so far:

| Capability | Decision | Why |
|---|---|---|
| Modelica, FMI/FMU, acausal networks | module of Ábaco | same documents and solvers as Blocks; FMU is an interchange format, not an app |
| CAM, additive manufacturing, sheet metal, weldments, piping, moulds, generative design | modules (workspaces) of Torno | share B-rep, features and parameters with the part being made |
| Algorithmic (node) modelling | module of Torno that calls Ábaco through the script contract | no second maths engine |
| Electromagnetics, acoustics, geotechnics, hydraulics | modules of Vortia | share meshes, materials, solvers and post-processing |
| BIM, MEP, civil, budgets | modules of Forja | one drawing database; BIM geometry reuses Torno kernel through a contract, not a copy |
| PLC (IEC 61131-3), HMI/SCADA, FPGA, firmware | modules of Circuito, with Código for the editors | same project, same simulation clock |
| Chemical processes, robotics, instrumentation, statistics | workspaces of Ábaco | same notebook, units and trace |
| GIS | **new app: Atlas** | different documents (layers, CRS), different canvas, a library other apps consume |
| Audio workstation | **new app: Onda** | real-time engine and document model unlike any existing app |
| 3D artistic creation | **new app: Relieve**, on infrastructure shared with Orbe | different audience and data from Torno; must not become a second engine |
| BI, dashboards, ETL, visual databases | modules of Celdas | |
| Notebooks, wikis, knowledge base | modules of Letra | |
| Calendar, contacts, tasks | modules of Buzón, with Hito for tasks | |

## Shared libraries and where duplication was found

Read from the repositories on 2026-12-10. "Shared" means one implementation consumed by more than
one app; "duplicated" means the same problem solved separately.

| Domain | State | Action |
|---|---|---|
| Units, numerics, aerospace frames, trace, formula library | shared (`abaco/crates/nodalia-*`) | keep; move to their own repository when a maintainer creates it |
| Mesh file formats | **duplicated**: STL in `forja-mesh`, `vortia-mesh` and `torno-io`; OBJ, PLY and glTF reading in `torno-io`, Pulso has 3D model layers with its own tests (`pulso-engine`) | candidate: one `nodalia-mesh-io` crate (indexed mesh, STL/OBJ/PLY/glTF), prerequisite for Relieve and Atlas terrain export; see [relieve.md](new-apps/relieve.md) |
| Geodesy | **fragmentary**: WGS 84 constants, geodetic ↔ ECEF and look angles in `nodalia-aerospace::frames`; GeoJSON and Shapefile reading without any projection in `forja-io::gis` | Atlas defines the CRS engine; `forja-io::gis` and aerospace frames then consume it ([atlas.md](new-apps/atlas.md)) |
| Audio output | `cpal` used separately by Toma, Pulso, Lámina, Ágora, Ánima (versions 0.16 and 0.18) and by Orbe's mixer design | one output-device layer inside Onda's engine, reused by the others when it exists |
| Audio DSP | `toma-audio-dsp` (loudness BS.1770, FFT, resampling, biquads, time stretch, effects), Orbe's software mixer, `pulso-media` WAV markers | candidate: promote the DSP core to a shared crate **after** checking its provenance in Toma's `NOTICE` (Toma began from FilmCraft); see [onda.md](new-apps/onda.md) |
| 3D scene, materials, animation, import | `orbe-scene`, `orbe-render3d`, `orbe-anim`, `orbe-import`; Torno tessellation; Pulso 3D layers | decide the shared scene/material contract before Relieve writes its own ([relieve.md](new-apps/relieve.md)) |
| Meshing for simulation | `vortia-mesh`, `forja-mesh` | different problem (FEM/CFD grids); keep separate, share the data type only |
| Updates, window, theme, secrets, i18n, fonts, icons | shared (`nodalia-design`, `nodalia-libs`, build inputs) | keep |
| Commands, automation, CLI/MCP | same *pattern* in every app (command registry, control channel, MCP), implemented per app | keep per app; the contract is [engineering-contracts.md](../standards/engineering-contracts.md); a shared crate only if two apps would delete code |
| Documents, undo, extension host | per app | no action |

Rule for this table: a duplication is listed only after it was found in the code; a "candidate" is
not scheduled work until an app thread accepts it, and a shared crate lands only when it lets at
least two apps delete code ([shared-libraries.md](../standards/shared-libraries.md)).

## Integrations

An integration is **P** until a file, contract or API carries data between two apps and a test or a
reproducible run shows it. None of the reference projects below can be presented as a complete flow
yet; the Evidence column says what exists.

| Flow | Carrier | State | Evidence |
|---|---|---|---|
| Ábaco → any (calculation with units, trace, formula library) | `nodalia-units`, `nodalia-trace`, `nodalia-knowledge` | E | crates merged; no engine records a trace yet ([engineering-strategy.md](engineering-strategy.md)) |
| Forja → Letra/Celdas (reports, budgets) | BC3, LandXML, files | E | `forja/docs/parity-matrix.md` |
| Ágora ↔ Hito | signed webhook, `hito-client` | F | [enterprise-integration.md](enterprise-integration.md) |
| Nexo → Ábaco → Torno → Vortia → Forja/Letra → Nexo | persistent references (ids, stale-ref states) | P | contract in [engineering-contracts.md](../standards/engineering-contracts.md); no end-to-end run |
| Atlas → Forja, Vortia, Ábaco, Torno, Nexo | GeoPackage/GeoJSON/GeoTIFF/LandXML, CRS contract | P | [atlas.md](new-apps/atlas.md) |
| Relieve ↔ Orbe, Pulso, Toma, Lienzo, Pluma | glTF/GLB, PNG/EXR; tiers and conventions in [app-exchange.md](../standards/app-exchange.md) | P (Orbe glTF loader in progress) | [relieve.md](new-apps/relieve.md) |
| Onda ↔ Toma, Pulso, Vinilo | WAV/BWF/AAF-lite, shared audio core | P | [onda.md](new-apps/onda.md) |

### Reference projects (section 21 of the directive)

Aerospace, infrastructure, audiovisual and industrial reference projects are **planned**, none runs.
A reference project is promoted to "demonstrable" only when a script or a documented sequence
reproduces it end to end from files in `nodalia-corpus`, and the register cites the run. Today the
only multi-app flow with evidence is Ágora/Hito.

## Next blockers (from the repositories, 2026-12-10)

1. No published workflow joins two Engineering apps; the contract exists, the carrier does not
   (traces, references). First candidate: Ábaco's Newton and RK routines recording into `nodalia-trace`.
2. Atlas, Onda and Relieve are empty repositories; none starts a build before its dossier gate in
   [new-apps/README.md](new-apps/README.md) passes. The directive caps this at about 5 % of effort.
3. Ten more private repositories (`balance`, `bitacora`, `empuje`, `ensamble`, `lazo`, `malla`,
   `mecanismo`, `orbita`, `perfil`, `rumbo`) were created empty on 2026-11-14 with no description;
   their intended purpose is not recorded anywhere this audit could read. They are untouched until
   Daniel says what they were for. `malla` (mesh) and `lazo` (loop) might overlap shared mesh and
   control work above; that is a guess, not a record.
4. Quality gates from the previous cycle still apply: an app is not "mature" while its matrix B
   and C cells are `–`.

## Reserved and empty repositories

| Repository | State | Note |
|---|---|---|
| atlas | empty, public | reused for the Engineering GIS app |
| onda | empty | reused for the audio workstation |
| relieve | empty | reused for 3D creation |
| balance, bitacora, empuje, ensamble, lazo, malla, mecanismo, orbita, perfil, rumbo | empty, private, created 2026-11-14, no description (`bitacora` answered the GitHub API with a renamed-or-transferred redirect error, so it may have moved) | purpose unrecorded; ask before using or renaming |

Revision history: 1 (2026-12-10) first version; 2 (2026-12-10) Enterprise row: versions and the state of calls, link to enterprise-infrastructure.md.
