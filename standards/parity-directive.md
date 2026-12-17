# Parity and competitive-superiority directive

Status: revision 1, 2026-12-17. Permanent strategic policy, issued by the maintainer on
2026-12-17 and summarised here. Where this summary and the maintainer's message differ, the
maintainer's message wins and this file is the bug. Companion documents:
[parity-matrix-schema.md](parity-matrix-schema.md) (how matrices are written),
[cross-cutting-contracts.md](cross-cutting-contracts.md) (Link, History, Verify, Flow, Assistant,
Search, Project, Compute, Learn, Fidelity, cloud), [maintenance.md](maintenance.md) (quality
cycle), [../status/parity-audit.md](../status/parity-audit.md) (state of every repository),
[../status/backlog.md](../status/backlog.md) and [../status/dependencies.md](../status/dependencies.md).

## Goal

Every app can progressively replace its reference tools **and** gives an objective reason to prefer
it over them. Nodalia is not a collection of free alternatives. Free software, open source, free of
charge in every feature, no mandatory accounts, private, self-hostable, automatable, maintainable by
people. No paid tier, no artificial restriction, no telemetry.

## Scope

In: Office (Letra, Celdas, Lámina, Papel); Creator (Lienzo, Pluma, Luz, Toma, Pulso, Pliego, Ánima,
Trama, Onda, Relieve); Engineering (Vortia, Torno, Forja, Ábaco, Circuito, Nexo, Atlas); Enterprise
(Ágora, Hito); Development and Intelligence (Código, Orbe, Lumbre, Guardian); shared infrastructure
(Foundation, NDL, shared libraries, Nodalia Corpus, assistants, storage and integration, automation
contracts, Studium integrations).

Out (another thread owns them): home automation, Nodalix OS, Brújula, Vinilo, Buzón, Tienda,
Archivador, Monitor, Ajustes, Launcher and its desktop interface, other system apps. When a shared
technology must reach Launcher or Nodalix, this thread defines and documents the contract only.

## Method (summary of sections 3 to 7)

1. **Recover the real state first**: branches, open PRs, pending integrations, latest published
   versions, matrices, roadmaps, issues, maintenance reports, dependencies, shared contracts, tests
   and benchmarks, upstream changes. Finish nearly-integrated work before starting new work. Never
   repeat an existing implementation.
2. **A matrix older than the code is a lead, not proof of absence.** Check code, tests and behaviour.
3. **Fifteen comparison axes** per app: functional coverage, depth, interoperability, file fidelity,
   performance, stability, security, user experience, accessibility, automation, extensibility,
   cross-platform support, professional integration, collaboration, readiness for real work. Use the
   competitors' current official documentation; compare with real files and flows when possible.
4. **Never confuse** a command with a complete feature; an engine with a reachable tool; syntactic
   compatibility with semantic fidelity; a run that finished with a correct result; compiling with
   stability; our own test with independent validation; an open PR with an integrated feature; an
   integrated version with a published installer.
5. **Same-PR matrix updates (permanent).** Any PR that implements, fixes, extends or validates a
   feature updates the matching rows of the repository's matrix in that PR, with the fields in
   [parity-matrix-schema.md](parity-matrix-schema.md), and also the ROADMAP, the gap list, feature
   docs, release notes and Foundation's indicators when applicable. The repository's matrix is the
   single source of truth; Foundation indexes and summarises, never keeps a contradicting copy.
6. **Three dimensions, never inflated by adding a function:** A functional coverage, B readiness for
   real work, C quality of evidence. Reproducible method with versioned criteria and weights; a
   method change is logged and old and new figures are not compared directly. Every indicator is
   **measured**, **estimated** or **not evaluated**. Percentages inherited from upstream projects are
   not reused without independent re-evaluation; obsolete references to AI model versions,
   development times or upstream capabilities are removed or kept only as history.
7. **Competitive differentiation** per app: problem, current workflow, competitors' answer,
   Nodalia's proposal, expected benefit, complexity, dependencies, state, evidence, limits; state
   Proposed, Experimental, Functional, Verified or Comparatively demonstrated. An advantage must
   measurably improve time, number of actions, precision, reliability, reproducibility, privacy,
   interoperability, cost, learnability or result quality. Research competitors before calling
   anything exclusive. Doing an existing thing considerably better is valid.

## Per-app priorities

Sections 8 to 34 of the directive set per-app parity and differentiation lists. They are routed to
each app's own thread and live in that app's matrix, not here. The lists are inputs to each
matrix's differentiation section; this file does not copy them. Cross-app rules they contain:

- AI never silently replaces a deterministic calculation (Celdas, Ábaco); never invents citations
  or claims without sources (Letra); is optional and preserves originals (Luz, Lienzo); never
  weakens encryption or leaves the device without explicit consent (Ágora).
- Learning, Standard and Expert profiles give identical results for identical inputs and settings.
- Safety statements: building-code and standards checks state standard, version, jurisdiction and
  assumptions and are not a professional certification (Forja); experimental simulation is kept
  apart from functions that may control real equipment, and no industrial conformity is claimed
  without evidence (Circuito); CAM toolpaths stay experimental until simulated and validated and the
  production kernel is not replaced before the own kernel passes equivalent, broad tests (Torno);
  a finished run is not evidence of convergence and unreliable numbers are not presented as reliable
  (Vortia); statistical predictions are not commitments (Hito).
- Nexo connects applications and is never a mandatory dependency. Lumbre and Guardian are extended,
  not duplicated; Guardian keeps its configured budget and prefers deterministic checks before
  expensive models. Onda favours a stable engine over many instruments; Relieve reuses existing
  scene, material, geometry and render infrastructure; Atlas first completes open, view, analyse,
  export on real data; Orbe favours complete runnable games over class-catalogue breadth.

## Execution rules

- All families advance together, in small, verifiable, parallelisable batches, never dozens of
  incompatible changes. A permanent backlog per app and a dependency register
  ([../status/backlog.md](../status/backlog.md), [../status/dependencies.md](../status/dependencies.md)).
- Priorities: changes that unblock several apps; gaps that block real workflows; high impact; PRs
  close to done; security fixes; integrations that remove duplicated code.
- One branch or worktree per agent; no two agents on the same critical files.
- Effort split: 40 % functional parity, 20 % differentiators, 15 % integration and shared
  infrastructure, 15 % security, stability, architecture and performance, 10 % validation, UX and
  documentation. Do not starve Creator, Office or Enterprise for Engineering. Atlas, Onda and
  Relieve advance without taking disproportionate resources.
- Four-month horizon to April 2027 (month 1: matrix refresh, close pending PRs, NDL, assistant,
  cloud, first integrations; month 2: depth, real files, first Verify features; month 3:
  multidisciplinary integration, performance, automation, reproducibility; month 4: consolidation,
  audits, maintenance releases, demonstrable end-to-end flows, docs). Dates are targets, not
  promises of parity.
- Quality: [maintenance.md](maintenance.md) applies. Every four or five functional iterations of an
  app stop feature work, audit, and release a maintenance version if justified. Critical findings
  are fixed at once. No weakening of CI, Guardian or gates.
- Design: new features fit NDL, light and dark, localisation, keyboard navigation, accessibility;
  check the running app visually. Professional ergonomics are not sacrificed to uniform style.
- Reuse: review upstream and other source projects periodically, respecting licences,
  attribution, architecture, identity and security. Prefer mature open libraries when they speed
  things up; do not reinvent whole engines without objective justification
  ([oss-reuse.md](oss-reuse.md)).
- Budget: Sonnet medium by default; higher effort only for complex architecture, geometry,
  solvers, critical security, concurrency, hard optimisation and interoperability; efficient models
  for mechanical work; agents only for independent work; incremental audits.
- A feature is **complete** only when it has a real implementation, is reachable in the workflow,
  has pertinent tests, handles errors, preserves data, meets quality gates, is documented, has its
  matrix updated, states its limits and is merged into the branch. No stubs, decorative buttons or
  synthetic demos as proof of parity. No invented benchmarks or maturity estimates.
- Report per batch: apps worked, features completed, gaps closed, differentiators implemented,
  matrices updated, evidence, open PRs, merged changes, published versions, open problems, next
  priority. Local changes are never reported as published.

## Referencing from repositories

Each affected repository's `AGENTS.md` links to this file in one line, under Rules, and does not
copy it. The `agents-check` workflow does not require it; the link is a convention.
