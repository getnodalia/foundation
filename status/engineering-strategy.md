# Nodalia Engineering: from the university to industry

Status: revision 1, 2026-12-10. Permanent extension of the Engineering strategy; it does not
replace the industrial-parity programs already running per app. Contracts are in
[standards/engineering-contracts.md](../standards/engineering-contracts.md); maturity is measured in
[engineering-maturity.md](engineering-maturity.md). Nothing here is claimed as shipped unless a
row cites a merged PR or a test.

## Mission

The most complete free, native, scriptable engineering suite for students, researchers and
companies. A student starts in the first year and keeps the same tools, files and engines in
industry. Education is the entry door; industrial excellence is the destination. No "educational
edition": same engines, same formats, same commands.

## Principles (binding on every Engineering app)

1. **One engine, three profiles.** Learning, Standard and Expert change presentation, assistance
   and defaults only. They never change a result, a file, a command or the set of available
   features. Contract: *experience profile* in the contracts standard.
2. **Explain from engine data.** Any explanation (steps, equations, hypotheses, convergence) is
   read from a recorded trace. An explanation cannot contain an intermediate result the engine did
   not calculate. AI interpretation is a separate, labelled kind and never carries numbers.
3. **One implementation per relation.** A formula used by two apps lives once, with an id,
   units, sources, assumptions, domain, tests and reference examples. Small focused crates, not a
   monolith.
4. **Evidence before claims.** Maturity is a vector of 15 axes with evidence levels, never one
   percentage. Menus, examples, translations and partial implementations do not raise a level.
5. **Independence.** Apps work alone; integration is explicit, optional and never overwrites or
   silently reuses an invalidated result. No mandatory central service, account or telemetry.
6. **No certification claims.** We distinguish code verification, solution verification, physical
   validation, external comparison, experimental validation, fitness for purpose, regulatory
   compliance and certification. Only the first five can appear in our docs, and only with
   evidence. Safety-critical use needs qualification we have not done.
7. **Privacy.** No data leaves the machine without explicit authorisation, including to AI
   providers. AI can be switched off entirely; local models through Lumbre when available.

## Who owns what

Per-app parity and industrial depth stay with the running app threads (Torno modules and parity,
Vortia, Ábaco, Circuito, Código, Engineering NDL redesign). This effort owns the cross-cutting
pieces below and must not duplicate app work; app-specific items found here are routed to those
threads through the coordinator.

| Cross-cutting piece | Home | State (2026-12-10) |
|---|---|---|
| Calculation trace contract | `nodalia-trace` crate in getnodalia/abaco (the engineering core home, with `nodalia-units`, `nodalia-numerics`) | landed (abaco #62); `nodalia-numerics::traced` records bisection and Newton (abaco #64); no other engine and no UI yet |
| Knowledge library (formulas) | `nodalia-knowledge` crate, same home | 15 formulas with sources, domains and reference examples; units/materials/constants stay in `nodalia-units` |
| Experience profiles | contract in the standards; widget and state in `nodalia-design` | **specified, not implemented** |
| Reproducible report contract | standards + `nodalia-trace` Markdown/JSON; export through Letra/Celdas/Lámina | **specified, not implemented** |
| Studium deep links | contract in the standards | **specified, not implemented**; Studium has no hook yet |
| Example project library | manifest in the standards; files live in `nodalia-corpus` (checked) | **specified, empty** |
| Cross-app contracts (ids, parameters, results, evidence) | standards, versioned | **specified**; Nexo is the intended registry |
| Maturity matrices | [engineering-maturity.md](engineering-maturity.md) | revision 1, 7 apps, conservative |

Why `abaco` and not a new repository: the units and numerics engines already live there and have
three consumers; creating a repository needs Daniel (threads can only create private ones). When a
fourth crate family appears, move `nodalia-{units,numerics,trace,knowledge,aerospace}` to their own
repository in one PR; consumers pin by git rev so the move is mechanical. Foundation has no Cargo
workspace and `standards/shared-libraries.md` forbids cycles, so crates cannot live here.

## Effort distribution (guideline, adapted to blockers)

45 % functional depth and industrial capability · 25 % verification, validation, interoperability,
real files · 15 % education, explainability, examples · 10 % integration and shared components ·
5 % institutional and enterprise adoption. Education must not delay the scientific and geometric
engines; prefer work that serves both audiences (traces, units, scientific plots, reports,
reproducibility).

## Order of work

1. **Done this cycle:** strategy, matrices, contracts; `nodalia-trace`; `nodalia-knowledge`.
2. **Next (shared, high value for both audiences):** make Ábaco's Newton, bisection, Runge-Kutta,
   LU and eigenvalue routines record `Convergence` and steps into `nodalia-trace`, then show the
   trace in the notebook under the Learning profile; Vortia beam/FEM assembly steps next.
3. Experience-profile state in `nodalia-design` (one enum, one preference, no new panels, per the
   NDL rule: reuse existing structure).
4. Report export: trace → Markdown/JSON now, DOCX/LaTeX through Letra later.
5. Example library seeded with Fundamentals problems that have analytic solutions (beam, truss,
   Hohmann, RC, Sod tube, NACA), each with a reference result the engines are tested against.
6. Studium deep links once Studium defines how a chapter references a project.
7. Enterprise: controlled update channels and LTS only when the release infrastructure exists
   (see Release channels below).

## Release channels

Today: one channel, automatic release on merge of a version bump with notes. Nightly, alpha, beta,
stable and LTS are **not published** until each has a pipeline, retention and a support promise.
Required before the first LTS: versioned file formats with verified migrations, versioned solver
and physical-model identifiers recorded in every result (the trace already records engine and
formula revisions), frozen knowledge-library revisions, and a policy that a stable channel never
changes a numerical result without a revision bump.

## Adoption

Universities: offline operation, scripted install, shared configuration, material in open formats,
reproducible grading from a trace and a seed; no accounts, no tracking of students. Companies: no
mandatory servers, CLI and API for automation, own formula/material libraries as extra catalogues
(`Library::from`), managed configuration, own update channel, extension isolation with explicit
permissions. Each of these is a requirement, not a feature that exists; the matrix tracks it.
