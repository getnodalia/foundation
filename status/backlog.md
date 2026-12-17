# Multidisciplinary backlog

Status: revision 1, 2026-12-17. The permanent cross-app backlog under the
[parity directive](../standards/parity-directive.md). It lists **cross-app** work and, per app, only
the next verifiable batch plus the differentiators that are *proposed* (class Proposed: nothing
here is built or claimed). Detailed per-app gap lists stay in each repository (`docs/gaps.md`) and
matrices; if this file disagrees with them, they win. Facts about PRs and versions come from
[parity-audit.md](parity-audit.md). Batches are small and parallelisable; one owner thread per row.

Priority key: P1 unblocks several apps or fixes a real-work blocker; P2 high impact; P3 later.

## A. Cross-app (this thread)

| # | Batch | Priority | Depends on | State |
|---|---|---|---|---|
| X1 | Directive, matrix schema, cross-cutting contracts, audit, backlog, dependency register in Foundation | P1 | none | this PR |
| X2 | Sequence and merge the Office assistant and chrome PRs (letra#93/#94, celdas#99, lamina#89/#90) so versions do not collide | P1 | owners of the Office threads | open |
| X3 | Rewrite each stale Office/Creator matrix under the schema (re-score A/B/C, tag measured/estimated, History section) | P1 | app threads, via coordinator | not started |
| X4 | Nodalia Link v1 in `nodalia-design` (record, stale detection, snapshot) and Celdas to Letra/Lámina first flow | P1 | X2, contract | specified |
| X5 | nodalia-cloud against a real Nextcloud/WebDAV server; browser UI (#136) | P1 | cloud thread, container for the server | open |
| X6 | Fidelity report record and first adopter (Celdas open warnings, Pluma .ai) | P2 | schema | specified |
| X7 | Verify finding record shared by `review.*` commands and Nexo/Guardian readers | P2 | X2 | specified |
| X8 | Flow runner with three real flows over existing CLI/MCP | P2 | none | specified |
| X9 | Assistant conformance list and real-provider test (keys supplied by Daniel, never in CI) | P2 | X2 | open |
| X10 | Project manifest generalised from the engineering one; History store | P3 | X4 | specified |
| X11 | Close or route dependency-bot PRs (papel 4, lienzo 2, anima 3, vortia 2, lumbre 8) and the CI pin PRs (trama#44, torno#95) | P2 | app owners | open |
| X12 | Resolve Código default-branch anomaly | P1 | Daniel | open |

## B. Office

| App | Next verifiable batch | Differentiators proposed (class Proposed) |
|---|---|---|
| Letra | re-score matrix; Word corpus run (see `office-real-corpus` recipe) and DOCX fidelity report | academic and editorial auditor on top of `review.design` and the academic mode; linked results; semantic version compare |
| Celdas | re-score; XLSX round trip against an independent reader; dropped features (slicers, timelines, data model) named on open | formula explanation and dependency graph; dimensional validation via nodalia-units; spreadsheet tests |
| Lámina | re-score; PPTX corpus; presenter on a second display | visual deck auditor from `review.design`; Letra report to deck |
| Papel | matrix review (last 2026-10-28); merge dependency PRs; PDF/A, PDF/UA conformance evidence | redaction verifier, privacy inspector, PDF inspector |

## C. Creator

| App | Next verifiable batch | Differentiators proposed |
|---|---|---|
| Lienzo | re-score; PSD corpus floor; open colour-chip PR #115 | branching history via History, editing recipes |
| Pluma | merge 0.5.0 PRs (#86 to #88); `.ai` leftovers | parametric vector, tolerance-verified simplification |
| Luz | re-score; camera calibration and CR3 per `docs/raw-parity.md` | similar-photo grouping, recoverable-detail inspector (local, optional AI) |
| Toma, Pulso, Pliego, Ánima, Trama | re-score; Ánima needs a matrix at all | per the directive sections 15 to 19, each as a row in its matrix |
| Onda, Relieve | no repository access; dossiers in [new-apps](new-apps/) govern; no empty releases | none before the engine exists |

## D. Engineering

| App | Next verifiable batch | Differentiators proposed |
|---|---|---|
| Vortia | merge sequence for #329, #365 and bots; matrix to three dimensions; Verify checks list; nozzle case as regression if files and permission are confirmed | Vortia Verify (conservation, residuals, mesh independence/GCI, sensitivity, reproducible reports) |
| Torno | matrix already versioned (13); fabricability and constraint diagnostics as batches; CAM stays experimental | design-intent inspector, geometric version compare |
| Forja | retire the older `target-app-parity.md` or re-score it; fidelity report for DWG/DXF/IFC import | drawing auditor, rule checks with standard, version and jurisdiction |
| Ábaco | learning/standard/expert identity test across profiles | explainable notebooks, uncertainty propagation, method selector |
| Circuito | keep simulation apart from equipment-capable functions in the matrix | explainable ERC/DRC, tolerance simulation |
| Nexo, Atlas | no access from this session; dossiers govern | Nexo graph and impact analysis after Link exists; Atlas first open-view-analyse-export on real data |

## E. Enterprise, Development, Intelligence

| App | Next verifiable batch | Differentiators proposed |
|---|---|---|
| Ágora | merge #67 and #75 or close; matrix revision 3 stays current | local summaries only with explicit consent; decision log |
| Hito | matrix revision 4 stays; Monte Carlo planning design | probabilistic planning (labelled as forecast, not commitment) |
| Código | fix branch state (X12); create a matrix | live architecture map, verifiable refactoring |
| Orbe | matrix dated 2026-12-03; favour runnable games | deterministic rewind debugging when the engine allows |
| Lumbre | write a matrix; first release decision | adaptive routing exists in code (`lumbre-router`): measure before claiming |
| Guardian | write a matrix; keep configured budget; deterministic checks first | cross-repository impact detection |

## Rules for editing this file

Add a row only for work that has an owner and a verifiable end. Remove a row when merged and
verified, and say so in the PR. Never write a percentage here.
