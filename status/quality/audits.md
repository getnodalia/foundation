# Audit log and findings register

Policy: [maintenance.md](../../standards/maintenance.md). Severity P0-P3 is by impact and evidence. A
finding is **fixed** only after the fix is merged and its test or check was run; until then it is
**open**. "Measured" means a command produced it; everything else is stated as not evaluated.

## Findings register

| ID | App | Sev | Finding and evidence | Status | Regression check |
|---|---|---|---|---|---|
| Q-001 | brujula, luz, pliego, pluma, pulso, studium, toma, trama, vortia | P2 | `.github/workflows/deterministic-quality.yml` uses `actions/checkout@v4` and `dtolnay/rust-toolchain@stable` by tag/branch, not by commit SHA, against [ci.md](../../standards/ci.md) and each repo's AGENTS.md ("pin every action to a full commit SHA"). A moved tag runs new third-party code in a job that can read the repository. Seen in the checkouts on 2026-12-10 (`quality_scan.py`). | open | `scripts/check_pins.py .github/workflows` in each repo |
| Q-002 | torno (25 uses), vortia (11), nodalia-design (4), brujula (3), buzon (2), studium (2), tienda (1) | P2 | Other unpinned `uses:` references in workflows (list: `quality_scan.py --json`, `workflows.unpinned_actions`). | open | `check_pins.py` |
| Q-003 | studium | P2 | `ci.yml` has no `permissions:` block, so the job runs with the repository's default token permissions. | open | `quality_scan.py` field `without_permissions` |
| Q-004 | brujula, buzon, nodalix-os, vinilo, vortia (`vortia-core`, `vortia-lang`), nodalia-design shared crates (`egui`, `gtk`, `secrets`, `update`), torno tool crates | P3 | Crate roots carry neither the panic-shortcut `deny` attribute nor `[lints] workspace = true`, while the repositories' rules forbid `unwrap`/`expect`/`panic!` outside tests. Checked in `nodalia-design`'s four shared crates: 0 such calls in production code today, so the gap is missing enforcement, not a live panic. Not checked in the other repos. | open | `quality_scan.py` field `crate_roots_without_panic_lints`; clippy on the crate |
| Q-005 | anima, buzon, nodalia-launcher, orbe, studium | P3 | No `SECURITY.md` in the repository ([security.md](../../standards/security.md) requires the template). An organisation-level fallback was not checked. | open | file exists |
| Q-006 | 21 Rust repos (abaco, agora, brujula, buzon, celdas, circuito, codigo, forja, hito, lamina, letra, lienzo, luz, nodalia-launcher, orbe, pliego, pluma, pulso, toma, vinilo, bitacora) | P3 | No `deny.toml`. Licence and advisory checks may run elsewhere (Foundation's reusable workflows, Renovate, Guardian); not verified in this pass. | open, needs a decision on which tool is the standard (see below) | `cargo deny check` |

Checked and **not** findings (kept so the next pass does not repeat them):

- Secret-shaped strings in `codigo` (`crates/codigo-quality/src/lines.rs`), `papel`
  (`crates/sign/tests/it/crypto.rs`) and `guardian` tests are fixtures for secret detectors; no live
  credential pattern was found in any of the 37 checkouts.
- `torno` runs `pull_request_target` in `claim.yml` and `triage.yml`; `claim.yml` checks out only
  `scripts/claim` from the base branch and never PR code.
- `continue-on-error: true` in `torno` (sccache download) and `nodalia-design` (an informational Keychain
  control step) is commented with its reason and is not on a gate.
- The raw count of `unwrap`/`expect`/`panic!` in non-test code is too noisy to use: parser helpers named
  `expect(...)` and test-only files outside `tests/` inflate it. Real enforcement is clippy with the
  panic lints denied (Q-004).

## Audit entries

### 2026-12-10: first cross-app pass (level 3, static only)

- **Scope.** 37 local checkouts of active repositories at their default branch (commits in
  `registry.toml`). Method: `scripts/quality_scan.py` over files, then re-reading every candidate in the
  code. Nothing was built, run or fuzzed; no network tool was used.
- **Found.** Q-001 to Q-006 above. No P0 and no P1 was found by this pass.
- **Fixed.** Nothing yet in this entry; fixes land in their own PRs and are recorded here when merged.
- **Dependencies.** Not reviewed in this pass (see "Not evaluated").
- **Performance.** Not evaluated. No benchmark was run; budgets are not defined by this entry.
- **Not evaluated.** Runtime behaviour, clippy, tests, fuzzing, advisories (`cargo audit`), licences,
  real-file interoperability, installers, platform runs, UI, accessibility, scientific accuracy, the
  repos with no local checkout (`nexo`, `nodalia-corpus`, `atlas`, `onda`, `relieve`).
- **Reuse.** The 2026-12-03 gap audit (`audit/brechas-apps-2026-12-03.md`, functional gaps) and the app
  threads' own parity matrices were not repeated; this pass is about internal quality.
- **Limits.** An internal, automated first pass by an AI agent. It is not an independent audit and
  proves nothing about the absence of bugs.
- **Next.** Level 2 audits follow `next_review` in the registry, security-sensitive and infrastructure
  repos first; level 3 again by 2027-01-10.
