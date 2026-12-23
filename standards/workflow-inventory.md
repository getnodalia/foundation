# Workflow inventory

Run these commands from a trusted Foundation checkout. They read workflow text without running any jobs, fetching external actions or changing branches.

```sh
python3 -m scripts.workflow_inventory ../app ../library
python3 -m scripts.workflow_inventory --github --registry status/quality/registry.toml > inventory.json
python3 -m scripts.workflow_inventory --check ../app
```

Local mode examines the specified directories as they are on disk. A missing workflow directory is a finding. GitHub mode needs an authenticated GitHub CLI with read access to the repositories being assessed and support for paginated GraphQL with `--slurp`. It reads the default branch of every visible getnodalia repository, including archived projects. Compare the returned names with the expected inventory. Repositories hidden from the account cannot be discovered. Keep the report private when it includes internal names. There is no need to give a public workflow organization credentials.

The JSON array records workflow counts, filenames declaring pull requests or pushes, and review items. Empty repositories remain visible. Review remote references without a full commit or Docker digest, upstream pipeline references and missing local reusable workflows. A standard release caller must use the same Foundation commit for tagging and publishing. Custom release pipelines without those calls are outside the pairing check. Compare reported revisions before using `scripts/release_pins.py` on a reviewed group.

The scanner recognizes conventional block event keys, inline event names and short lists, plus line-oriented `uses` entries. It does not interpret YAML aliases, job conditions, path filters, branch protections or execution results. Verify the actual runs for the proposed commit and use actionlint before merging. For code-level checks on local projects, run `scripts/quality_scan.py` separately.

By default findings are informational. With `--check`, findings return 1. Incomplete inventories or invalid inputs return 2. A failed collection emits no partial JSON. Review applicability per repository before enabling any required check.

Pass `--registry` to check quality review coverage using Python 3.11 or newer. Repeat the flag to include an internal registry kept outside the public repository. Each file must pass the existing quality registry validator. A nonempty repository whose exact name is absent from all supplied registries receives `missing-quality-entry`. Check for renames and aliases before adding a record. The inventory never writes review dates or registers private projects in a public file.
