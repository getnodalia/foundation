# Quality state

Live state of the [maintenance and quality policy](../../standards/maintenance.md). Small on purpose:

| File | Holds |
|---|---|
| [`registry.toml`](registry.toml) | One block per active repository: last scan and audit (commit and date), iterations since the audit, verified open findings by severity, next review, CI, tests, security and benchmark evidence. Read by `scripts/quality_due.py`. |
| [`audits.md`](audits.md) | The audit log and the findings register (technical debt). One entry per completed audit; one row per finding, with evidence, status and the regression test. |
| [`real-files.md`](real-files.md) | Latest result of trying each app with real files, and what has not been tried. |
| [`real-files.toml`](real-files.toml) | Where those files come from (commit, licence) and how each app opens, saves and compares them. Read by `scripts/real_files.py`. |

## How it stays current

- `.github/workflows/quality-due.yml` runs every Monday (standard runner, a few seconds, no secrets) and
  keeps a single open issue titled "Quality reviews due" in this repository. It closes itself when nothing
  is due. A review is due when `next_review` is reached, when `iterations_since_audit` reaches
  `max_iterations_without_audit`, when an app has an open P0 or P1, or when it has not been
  tried with real files (`real_files_on`) in the last `real_files_every_days`. Level 3 (31 days) and level 4
  (92 days) cycles are tracked in `[policy]`.
- `scripts/quality_due.py --check` validates the registry (unknown fields, bad dates, negative counts) in
  `self-check.yml`, so a typo cannot silently disable a review.
- Whoever merges a functional iteration for an app adds one to its `iterations_since_audit`; whoever
  finishes an audit sets `audited_commit`, `audited_on`, resets the counter, writes the counts of
  verified open findings, sets the next date and adds the entry in `audits.md`, in the same pull request.
- To try an app with real files: download the sources of its formats, then
  `python3 -I scripts/real_files.py --plan status/quality/real-files.toml --app letra --bin LETRA-CLI
  --corpus FOLDER --out REPORT --damaged 20`. Look at every file that is not `ok`, write the result in
  `real-files.md`, the findings in `audits.md` and the date in the registry.
- Indicators that need other repositories (CI state, release, open issues) are **not** fetched by the
  scheduled job: its token only reads this repository, and a number that cannot be read reliably is
  not shown. Read them when you audit and write what you saw with the date.
- `scripts/quality_scan.py REPO...` is the deterministic first pass an audit starts from. It reads
  files only, never builds or runs anything, and prints facts that can be re-checked with grep. Its
  counts are leads, not findings.

## Notes

- The initial `next_review` dates are scheduling choices (security-sensitive and infrastructure repos
  first, then the apps with active parity programs), not measurements. The app's thread may move its own
  date with a reason.
- Repositories that are empty or have no stated purpose (`balance`, `empuje`, `ensamble`, `lazo`,
  `malla`, `mecanismo`, `orbita`, `perfil`, `rumbo`, `bitacora`) are not in the registry until they get
  code and an owner. Keep internal repositories in a separate private registry. Check coverage
  locally with the [workflow inventory](../../standards/workflow-inventory.md) and both registries.
