# Parity matrix schema

Status: revision 1, 2026-12-17. Common schema for every app's parity matrix. It does not rename
existing files: each repository keeps its file (`docs/target-app-parity.md`, `docs/parity.md`,
`docs/PARITY.md`, `docs/industrial-parity.md`, `docs/parity-matrix.md`, plus per-format or per-area
matrices) and adopts these sections and fields when it next touches the file. Policy:
[parity-directive.md](parity-directive.md).

## Header (first lines of the matrix)

```text
Matrix revision: N · Reviewed: YYYY-MM-DD · App version at review: X.Y.Z (commit abcdef0)
Method version: M (see Method) · Targets: <product and version, with the documentation read>
Platforms verified: <list or "none">
```

`Reviewed` is the date someone compared the matrix with code and tests, not the date of the last
edit. A matrix whose `Reviewed` is older than the last two published releases is **stale**:
[../status/parity-audit.md](../status/parity-audit.md) lists it as such and its absences are leads,
not facts.

## Method section (versioned)

States criteria and weights for each of the three dimensions. A change of criteria or weights
raises the method version and adds a line to the revision history; figures from different method
versions are never compared. Percentages inherited from an upstream project are labelled
`legacy (not re-evaluated)` and are not used in summaries.

| Dimension | Question | Typical evidence |
|---|---|---|
| A. Functional coverage | what share of the reference capabilities exist, reachable and tested | feature rows with a command id and a test |
| B. Readiness for real work | what share of professional end-to-end flows can be finished reliably | named flows run on real files |
| C. Quality of evidence | what supports the claims | evidence level 0 to 4 below |

Evidence level: 0 none; 1 own synthetic tests; 2 round trip of files we authored; 3 files from the
reference product or an open corpus (named, pinned in nodalia-corpus); 4 independent oracle,
reference product or reviewer. A row cites the level and the test or run.

Every figure is tagged **measured** (counted by a script or test, command given), **estimated**
(judgement, basis given) or **not evaluated**. Hours-to-beta figures are always estimated.

## Row fields

Each feature row has: id and name; reference behaviour (with source URL or document); state in
the common vocabulary of [../status/ecosystem-map.md](../status/ecosystem-map.md) (planned,
experimental, functional, verified, validated, production-mature); reachability (command id,
interface path, CLI/MCP tool); depth notes; fidelity note when it is a file feature (see Fidelity
in [cross-cutting-contracts.md](cross-cutting-contracts.md)); evidence level and test name;
limitations; platforms verified; last-changed PR or commit.

## Mandatory update in the same PR

A PR that implements, fixes, extends or validates a feature edits the affected rows and appends
one line to the revision history with: date, matrix revision, PR or commit, feature, previous
state, new state, evidence, tests run, remaining limitations, platforms verified, compatibility
checked. It also updates ROADMAP, the gap list, feature docs and release notes where they mention
the feature, and the app's row in Foundation's status registries. A reviewer rejects a feature PR
without this.

## Competitive differentiation section

One table per app, one row per proposal: problem; current workflow; competitors' solution
(with source); Nodalia's proposal; expected benefit and the measured aspect (time, actions,
precision, reliability, reproducibility, privacy, interoperability, cost, learnability, quality);
complexity; dependencies; implementation state; evidence; limits; **class** (Proposed,
Experimental, Functional, Verified, Comparatively demonstrated). "Exclusive" is claimed only after
the competitors were checked and the check is cited.

## Historical material

Upstream capability counts, hours, model versions and dates that no longer describe Nodalia move
to a "History" section, labelled as such, and are not summed into current indicators.

## What Foundation holds

Foundation never copies matrix figures. [../status/parity-audit.md](../status/parity-audit.md)
records per app: matrix file, `Reviewed` date, method version if declared, staleness, and a link.
It is refreshed by `scripts/parity_audit.py` (read-only, uses the GitHub API) and edited by hand only
for judgement columns.
