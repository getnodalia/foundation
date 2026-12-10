# Engineering shared contracts

Status: revision 1, 2026-12-10. Applies to Forja, Torno, Vortia, Ábaco, Circuito, Nexo and Código.
Contracts are versioned; a breaking change bumps the major version of the contract and keeps a
verified migration. "Implemented" is stated per contract; unmarked means specified only.

## 1. Calculation trace (implemented: `nodalia-trace` 1)

Engines record, readers read. A trace holds steps, assumptions, conditions, convergence records,
warnings, limitations and checks to make.

- Every step has an id unique in the trace, a **provenance** (`analytic`, `numerical`,
  `empirical`, `experimental`, `ai_assisted`), optional formula id (`id@revision`) and method name,
  inputs and outputs as value plus SI unit expression.
- An `ai_assisted` step cannot carry numeric outputs. Values must be finite.
- A non-converged iteration adds a `must_verify` warning automatically.
- The trace is bounded (10 000 steps, dropped steps counted) and serialises to JSON (format
  version refused when newer) and Markdown for reports.
- UI rule: Learning profile shows the trace inline on demand; Expert shows it as a collapsible
  result log; reports embed the Markdown. The UI never fabricates steps.

## 2. Knowledge library (implemented: `nodalia-knowledge` 1)

A formula has: stable id `discipline.topic.name`, revision, expression, variables with coherent SI
units and validity bounds, output, sources (citation), assumptions (at least one), accuracy (required
unless analytic), deterministic implementation, reference examples with quoted tolerance.

- Evaluation outside the domain is an error, never a number.
- `Library::check` fails the build when ids repeat, units are not coherent SI, a source or example
  is missing, or an example does not reproduce. Run it in each consumer's tests.
- Changing a result or domain adds a new revision; the old one stays reachable while superseded.
- Material tables and constants stay in `nodalia-units` (CODATA) and per-app libraries; extend
  with the same record shape (id, revision, source, validity) before sharing them.
- Corporate/institutional catalogues use `Library::from` with their own formulas; they never edit
  the standard catalogue.

## 3. Experience profile (specified)

One setting, `profile ∈ {learning, standard, expert}`, stored in the app's existing preferences
(Preferences → one row) and readable by the control channel. Defaults to `standard`.

- May change: explanation panels offered, inline hints, confirmation of risky actions, density,
  default visibility of trace and units, command-palette suggestions.
- Must not change: results, file contents, command availability, solver choices, tolerances.
- Never: modal tutorials, gamification, nag dialogs, a separate "student" binary.
- A test per app asserts that the same document produces byte-identical results under the three
  profiles.
- Implementation reuses existing NDL structure (no new sidebars); lives in `nodalia-design`.

## 4. Identifiers, units and shared objects (specified)

Every cross-app object (project, part, material, parameter, requirement, result set, evidence)
has a persistent id (UUIDv7 string) and a human name. References carry `{id, revision, content
hash}`. A consumer that finds a changed hash marks the reference **stale** and asks; it never
silently reuses a result computed for a different revision. Units are SI-coherent strings
parsed by `nodalia-units`; coordinate systems are explicit (right-handed, named origin).
Geometry travels as STEP or the native format plus its hash, meshes as an explicit mesh record
with the geometry hash they came from, loads and boundary conditions as named sets.

## 5. Reproducible report (specified)

A report is a document generated from: the trace(s), the parameter set, the model/file hashes,
the engine and library versions, the solver settings and the convergence records. Export
targets: Markdown/HTML/JSON/CSV first (no dependency), then DOCX/LaTeX/XLSX/PDF through Letra,
Celdas and Lámina. Required header block: tool versions, file hashes, date, machine-independent
seed. A report must state what is analytic, numerical, empirical, experimental and AI-assisted
using the trace kinds.

## 6. Studium deep links (specified)

Studium links to a project with `nodalia://open?app=<app>&project=<id>&rev=<n>&exercise=<id>&profile=learning`.
The project is resolved from the example library or a file the user holds; Studium never requires
an account for it and never embeds solutions. An exercise bundle contains parameterised inputs,
the reference result **sealed** (hash only, revealed on request after an attempt) and automatic
checks written as trace comparisons with tolerances. Apps register the `nodalia://` scheme and
ignore unknown parameters.

## 7. Example project manifest (specified)

`manifest.toml` per example: id, title, discipline, level (`fundamentals`, `university`,
`professional`), competencies, estimated minutes, methods, files with sha256, assumptions, tools
and versions, expected results with tolerance and **evidence kind** (`analytic`, `published`,
`external-tool:<name>`, `experimental`, `none`), limitations, and `validated_industrially: bool`
(true only with cited evidence). Educational projects never claim industrial validation. Files
live in `getnodalia/nodalia-corpus` with provenance and licence.

## 8. Versioning

Version separately: file formats, algorithms, physical models, solvers, scientific libraries,
materials, configurations, APIs. Every saved result records the versions that produced it. Format
migrations are tested on fixtures from every prior version; an engine refuses a newer format
rather than half-read it.

## 9. AI assistant

Modes: tutor (Socratic, progressive hints, no direct solution inside a guided activity), engineer
(automation through authorised commands), researcher (parametric studies, reproducibility).
Rules: the assistant acts only through commands/tools the user authorised and every action is
logged in the trace as `ai_assisted` or as the command it ran; it never produces a scientific
result itself; it can be disabled globally; providers are configurable, local models allowed;
no confidential geometry, code or results are sent to a provider without per-session consent.

## 10. Extensions

Plugins, importers, exporters, solvers and post-processors declare permissions (files, network,
other apps) and run isolated (WebAssembly or a separate process). The API is documented per app and
versioned; an extension never edits core crates.

## 11. Module admission: education, research and enterprise from the architecture

Status: added 2026-12-10 (Daniel's expansion directive, section 22). Applies to every new module
or workspace in an Engineering app, and to a new application before it is announced. A module is
**not** called complete because it compiles or shows results; the pull request that adds it
fills this table in its description, each row with a link (test, file, run) or the word "none":

| Dimension | What must exist | Evidence to link |
|---|---|---|
| Same engine | Students and professionals use the one implementation; no reduced "educational" solver, format or option set | the engine test run under all three experience profiles with identical output |
| Explainability | Calculations record into `nodalia-trace` (steps, method, convergence, warnings, limits) and cite formulas from `nodalia-knowledge` where one exists | a test that reads the trace of a reference case |
| Progressive examples | At least one Fundamentals example with an analytic solution and one University example, in the example manifest format (section 7) | manifest files in `nodalia-corpus` |
| Validation | Which kind is claimed (code verification, solution verification, external tool, experiment) and a reference result with tolerance; corpus split fixed vs exploratory | reference test, corpus list with sha256 |
| Research use | Deterministic with a seed, parameters and versions recorded, batch/parametric execution possible, results exportable without the GUI | CLI or API call and its recorded output |
| Automation | Every user action is a command reachable from CLI, API and MCP | command list / parity test |
| Professional use | Real files from outside our tools, kept without silent loss, and what a format will not keep is told before saving | per-file results (fixed corpus), save report |
| Enterprise | Works offline with no mandatory server, configurable by managed settings, extensions isolated, no data leaves without consent | settings file, permission test |

Rules that follow:

- A row without evidence is written "planned" or "experimental" in the module's own matrix; the
  module is not described as complete anywhere (README, website, release notes).
- The explanation layer reads the engine's own trace. A module whose engine records nothing offers
  no "Explain" affordance; it never reconstructs steps afterwards.
- A new dependency on external software (GDAL, OCCT, FFmpeg, OpenModelica…) follows the
  dependency standard (licence, maintenance, security, API stability, integration cost) and is
  recorded in the module's matrix as a dependency, not as a Nodalia engine.
- Learning-oriented material (examples, guided exercises) is built on the shipping engine and
  checked by the same CI; sealed reference results follow section 6.
