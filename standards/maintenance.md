# Maintenance and quality policy

Permanent policy for every Nodalia repository, current and future (apps, Nodalix OS, Launcher, Web,
Foundation, NDL, Corpus, Guardian, shared libraries and engines). Quality is a property kept during
the whole life of a product, not a phase at the end. Features and parity keep moving; this policy
makes sure the code behind them stays reliable, understandable, modular, efficient and maintainable
by people who never met the agent that wrote it.

It adapts to what a project is: a scientific app is checked for numerical reliability, a media app for
timing and memory, a server for authorization, an OS for upgrades. Do not add a check just to fill
a list; write down why a check does not apply.

This file says **what and when**. The state lives in [`status/quality/`](../status/quality/README.md).
Repositories link here from their `AGENTS.md` ("General rules") and do not copy it.

## Honesty rules

- Say what ran. Separate **measured**, **estimated** and **not evaluated**. No invented numbers, scores,
  benchmarks or findings.
- A review by agents or by the developers is an **internal review**. Never write "independently audited"
  unless an outside party did it and the report is linked.
- A finding is **fixed** only after the fix is merged and the regression test or check was run. Until
  then it stays open in the registry.
- A round trip with our own reader and writer is not interoperability. Say which tool opened the file.
- "Builds" is not "runs" is not "tested" is not "used by people". Name which one a platform has.
- No absolute claims ("secure", "crash-free").

## Review levels

| Level | When | Who | What |
|---|---|---|---|
| 1. Change | every pull request | author, CI, Guardian | tests for the change and regressions, format and static analysis, security and architecture impact, compatibility, affected docs |
| 2. App | every 4-5 functional iterations of that app, or earlier on a P0/P1 | the app's thread | full audit of that app; maintenance beats new features until it is done; maintenance release when verified improvements justify it |
| 3. Cross-app | monthly | Foundation | shared infrastructure, common problems, outdated dependencies, duplication, incompatibilities, regressions |
| 4. Deep | quarterly | Foundation | architecture, security, scalability, sustainability, professional readiness; are the technical decisions still right |

Frequencies are guidance. A vulnerability, serious regression, data-loss bug, stability problem or big
architectural change brings the review forward; a critical problem never waits for its cycle.
An "iteration" is a merged functional PR set that ends in a release or a milestone line in the app's
roadmap; the registry counts them.

### Level 1 checklist (every change)

- The change is read by someone other than the writer (human or reviewer agent) and CI is green.
- A test that fails without the change exists (bugs) or the behaviour is covered (features), including
  hostile input and failure paths.
- `cargo fmt`, clippy `-D warnings` and the repository gate; no warning silenced to pass, exceptions
  justified in the code.
- Security: untrusted input validated, no secrets, no new network or file-system reach without a reason.
- Architecture: dependency direction kept, domain logic out of the UI, no parallel implementation of an
  existing concept.
- Compatibility: file formats, settings, saved projects, public API, MCP and CLI contracts.
- Docs and release notes that describe the behaviour are updated.

### Level 2 audit cycle (per app)

1. Recover the state: version, commit, open issues and PRs, Guardian reports, CI on the default branch.
2. List what changed since the last audit (`audited_commit` in the registry).
3. Run the applicable checks: `quality_scan.py`, the repository gate, `cargo audit`/`cargo deny` where the
   repo has them, fuzzers and perf checks it owns.
4. Hunt bugs and regressions (see below), analyse architecture and dependencies, review security,
   measure performance, run the real-file pass ([Real files](#real-files)).
5. Classify findings P0-P3, fix the priority ones with regression tests, re-run the checks, compare
   benchmarks, let Guardian review the fixes.
6. Update the registry and the audit log, prepare a maintenance release if justified, check the
   published artifacts, then go back to parity work.

Effort guide: general 55 % features and parity, 20 % maintenance and stability, 15 % security,
performance and architecture, 10 % tests, validation and docs. A maintenance iteration: 30 % bugs and
regressions, 25 % security and dependencies, 20 % performance, 15 % architecture and debt, 10 % UX and
docs. A critical vulnerability or data corruption outranks any feature.

## Severity (P0-P3)

Classify by impact and evidence, never by how easy the fix is.

| Level | Meaning | Consequence |
|---|---|---|
| **P0 critical** | exploitable serious vulnerability; data loss or corruption; scientific result wrong **without warning**; widespread failure; infrastructure compromise; serious privilege escalation | blocks the release or urgent fix; security details are not public before a fix (private advisory) |
| **P1 high** | reproducible crash; important regression; serious performance problem; relevant vulnerability; professional workflow blocked; important incompatibility | fix in the current or next iteration |
| **P2 medium** | non-critical bug; significant technical debt; inefficiency; accessibility problem; improvable architecture; partial incompatibility | scheduled in a maintenance iteration |
| **P3 low** | minor improvement, cleanup, docs, visual inconsistency, simplification, non-urgent optimization | when convenient |

A simulation that returns a wrong result silently is worse than one that refuses an unsupported model.

## What a review looks at

Pick what applies to the project; record what was not evaluated.

**Bugs and stability.** Panics, crashes, unhandled errors, deadlocks, races, data corruption or loss,
inconsistent state, half-finished operations, undo/redo, sync, recovery, import/export, updates,
platform-specific failures, invalid input. Try adverse conditions: corrupt files, huge documents, low
memory, full disk, lost connection, kill during save, missing permissions, Unicode paths,
incompatible files, old settings, other OS versions. Every fixed bug gets a regression test that fails
before the fix.

**Architecture and maintainability.** Separation of domain model, engine, persistence, import/export,
UI, platform, CLI, API, MCP and automation; coupling, cycles, module boundaries, dead code, duplication,
unjustified dependencies, inconsistent APIs, error handling, undocumented invariants, logic in the UI.
No arbitrary line limits; do not split cohesive files; no sweeping refactor without a concrete reason
and regression tests. Do not extract a shared abstraction because two snippets look alike: wait for a
real second consumer, then fix the problem at the source and propagate to every consumer.

**Rust.** Ownership and needless clones, avoidable allocation, `Result` over panics, `unwrap`/`expect`,
`unsafe`, lock contention, blocking in async code, cancellation, unbounded collections, numeric
overflow and casts, validation of external data. Tools by project: `cargo fmt`, `clippy`, `test`,
`nextest`, `audit`, `deny`, `machete`, `fuzz`, Miri, sanitizers, coverage, profilers, benchmarks and
the repository's own `xtask` checks. Evaluate cost and usefulness before adding a tool to CI; justify
and document every lint exception.

**Performance.** Measure first. Startup, idle and peak memory, CPU, GPU, interaction latency,
open/save/import/export, render, simulation, scale, disk and network, energy, installer and binary
size. A benchmark record names hardware, version, configuration, input size and method, and compares
equivalent conditions before and after. Budgets come from measurements, with statistical tolerance for
noisy CI; a new feature does not silently degrade existing operations.

**Security.** Input validation, unsafe deserialization, path traversal, symlinks, command/SQL injection,
XSS, CSRF, SSRF, authentication, authorization, sessions, secrets and tokens, temp files, plugins,
extensions, MCP, updates, installers, supply chain, resource exhaustion, hostile files. Keep a threat
model for Ágora, Hito, Nexo, Código, Lumbre, Brújula, Buzón, Guardian, Launcher, Nodalix OS, the update
infrastructure and home-automation services. No home-made cryptography where a reviewed implementation
exists. See [security.md](security.md).

**AI assistants and MCP.** Instructions are separate from external content; document, repo, web or
imported-file text never gains authority to call tools; least privilege; scoped file access; command
execution and sensitive or destructive actions confirmed; secrets unreachable; limits, cancellation,
action history; external providers and confidential data handled explicitly. Every app works with AI off.

**Dependencies and supply chain.** Inventory of direct and transitive crates; known vulnerabilities,
abandoned or duplicated crates, licences, unneeded features, git dependencies, integrity, provenance,
reproducible builds. Renovate and Guardian do the routine work. Do not auto-update a critical dependency
that can change behaviour; for Engineering, a math, geometry or science library update can change
results, so compare against references and benchmarks first. Evaluate SBOM, provenance and integrity
checks for distributed releases.

**Engineering science.** In Ábaco, Vortia, Circuito, Torno, Forja, Nexo and Atlas check, as applicable:
accuracy, numerical stability, units, conservation, convergence, boundary conditions, error propagation,
geometric tolerances, topological robustness, assumptions and validity domains, reproducibility, and
compatibility with external models. Keep versioned analytic cases and real corpora; compare against
independent references. When a scientific algorithm changes, record the reason, version, numerical
differences, affected cases, new tests, compatibility and limits. Review false positives **and** false
negatives of geometric and scientific checks.

**Files and data preservation.** Open, interpret, edit, save, reopen, semantic preservation and
compatibility with external tools, with real files (DOCX, XLSX, PPTX, PDF, PSD/PSB, SVG, STEP, IGES,
DWG, DXF, IFC, SLX/MDL, MAT, KiCad, SPICE, Gerber, Nastran, Abaqus, OpenFOAM, media, native formats as
they apply). Report any important loss. Protect the original file; never corrupt it.

The [Real files](#real-files) section says how this is tested.

**UX and NDL.** Consistency with NDL, scaling, small windows, high density, light and dark, contrast,
keyboard, screen readers, shortcuts, focus, menus, dialogs, loading and error states, translations, RTL,
clipped text, mouse/trackpad/pen. Use screenshots of the running app. Fix inconsistencies through shared
components where that is right; do not force one UI on different workflows.

**Platforms.** Linux, Windows, macOS, Nodalix OS, ARM64, x86-64, WebAssembly, X11, Wayland as each app
officially supports. Build, install, start, permissions, system integration, file dialogs, menus,
shortcuts, fonts, rendering, updates, uninstall, recovery. State which level each platform reached:
**builds / automated test / real run / validated by users**.

**Errors and recovery.** Useful messages, atomic saves, document recovery, backups, autosave, verified
migrations, protecting originals, cancellation, diagnostics, voluntary and reviewable crash reports.
No mandatory telemetry. Logs carry no secrets or private data.

**Tests.** Judge test quality, not coverage percentage. Unit, integration, end-to-end, property,
fuzz, differential, regression, visual, concurrency, stress, long-run, migration, recovery and
benchmark tests as fit. Review ignored, flaky and slow tests regularly. Never delete or weaken a test
because new code fails it: first decide whether it is a regression or the expected behaviour changed.

**AI-generated debt.** Review for duplicated implementations, needless abstractions, over-complex
solutions, redundant comments, dead code, half-built functions, stubs, temporary workarounds, TODOs
with no tracking, tests that assert nothing, docs that contradict code, parallel implementations of one
concept and APIs that differ between sessions. Follow the repository's and Foundation's conventions; an
outside developer must be able to maintain the code without an agent.

## Real files

Every app is tested, for as long as it exists, with files that people and other programs really made, not
only with files its own tests write. This applies to every app that opens, imports, syncs or shows somebody
else's data, including a mailbox, a repository, a music library or a web page.

**What the set must hold.** For each format the app announces:

- **All sizes.** Small (under 100 KB), medium (100 KB to 10 MB) and large (over 10 MB, up to what a
  professional really opens in that field). A tier with no file is written down as a gap.
- **All kinds of content.** Files from several programs and versions, old and new; several languages, with
  right-to-left and East Asian text; the features people use together (tables, images, equations, comments,
  tracked changes, macros, layers, effects, references, embedded objects); and ordinary dull files too.
- **Damaged copies.** Cut short, with changed bytes and with zeroed blocks. The app may refuse them with a
  message a person understands; it may not crash, hang or use memory without limit.

**What is done with each file.** Open it, use it (edit, render, calculate, play or simulate), save it,
reopen the copy, compare the content with the original and export it where the app exports. Record time and
peak memory. Then open the app's own window with a few of them and look at the result: a command line that
reads a file does not prove that the screen shows it well.

**When.**

- In every level 2 audit, and at least once every `real_files_every_days` (registry, 92 days).
- Before a release that changes how a format is read or written: that format's files.
- A bug found with a real file gets a small regression test in the app's repository, written from
  scratch or reduced from a file whose licence allows it.

**How a result counts.** `refused` is right only for a damaged file or for something the app says it does not
support. A crash or a hang on a file somebody could really have is P1. Content lost on saving without a warning
is P1 when a person would miss it and P2 when it is a detail; it is P0 when it destroys the original or gives a
wrong scientific result without saying so. A difference between
the original and the copy is a lead until somebody looks at the file itself.

**Where files come from.** Openly licensed sources, pinned by commit, listed with their licence in
[`status/quality/real-files.toml`](../status/quality/real-files.toml). They are downloaded to a scratch
folder and never committed to an app's repository; a shared one goes to
[nodalia-corpus](https://github.com/getnodalia/nodalia-corpus) with its provenance. Files that belong to a
person are never committed, uploaded or quoted. The clean-room rules of each repository come first.

`scripts/real_files.py` does the repeatable part through each app's command line, and
[`status/quality/real-files.md`](../status/quality/real-files.md) holds the latest result per app and what
has not been tried. An app with no command line is tried in its window and recorded in the same table.

## Guardian

Guardian is a continuous check, not an approver. It separates deterministic checks (format, pins,
permissions, lockfiles, forbidden patterns) from AI observations and labels them. It groups related
findings, classifies severity, skips unchanged diffs, respects its budget, and never approves a critical
change on an AI judgement alone. Branch protection and required checks stay as they are.

## Release gate

A release does not ship if it contains a known P0; an unresolved serious regression; file corruption
or silent loss found by the [real-file pass](#real-files) in a format it changed;
an unwarned wrong scientific result; a failing mandatory check; a secret; an unmitigated critical
vulnerability; a broken relevant migration; or lacks the installer for a platform it announces.
Document justified exceptions; do not weaken a control to hit a date. An unfinished feature may ship
experimental and off if it cannot affect the rest.

A maintenance release (SemVer, patch for fixes only) is considered after every level 2 audit when
verified improvements exist. Never publish an empty one. Notes list: fixed problems, measured
performance gains, security fixes, compatibility, relevant internal changes, known limits, pending
problems, upgrade requirements. Before publishing: CI, regressions, installers, migrations,
dependencies, a real install where feasible, and that Launcher and Web show the real version.

## Upstream

For code that began upstream, review the source projects periodically for fixes, vulnerabilities,
performance, formats and tests. Port what helps Nodalia, with licences and attribution intact; no
blind sync that overwrites our changes, identity or architecture. Contribute general fixes back where
possible. (Apps already declared independent keep only the legally required notices; see
[ecosystem.md](../status/ecosystem.md).)

## Reporting an audit

Each completed audit adds an entry to [`status/quality/audits.md`](../status/quality/audits.md) with:
app, version and commit; findings and severity; fixes and the tests added; vulnerabilities fixed;
architectural changes; the real-file pass (files, sizes, states, what was lost); performance before and after (measured, with method); dependencies reviewed;
limits of the audit; pending problems; maintenance release if any; next review date. The registry in
[`registry.toml`](../status/quality/registry.toml) is updated in the same pull request. Critical
security findings are handled with private advisories and published after the fix.

## Quality dimensions

Each is assessed on its own, with evidence or `not evaluated`: stability, security, performance,
architecture, maintainability, coverage of critical behaviours, file compatibility, platform
compatibility, accessibility, user experience, reproducibility, scientific reliability, distribution,
dependency quality, documentation. Functional maturity (see [apps.md](../status/apps.md)) is not
internal quality; track both.
