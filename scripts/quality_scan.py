#!/usr/bin/env python3
"""Deterministic first-pass quality scan of Nodalia checkouts.

Usage: quality_scan.py [--json] REPO_DIR [REPO_DIR...]

Reads files only (no network, no build, no code execution) and reports facts a reviewer can
verify with grep. It is a *lead generator*, not an audit: counts marked "heuristic" can be wrong
in either direction, and a clean scan proves nothing about behaviour. Findings that matter are
re-read in the code and recorded in status/quality/audits.md with their evidence.
"""
import json
import pathlib
import re
import subprocess
import sys

SKIP_DIRS = {".git", "target", "node_modules", "vendor", "thirdparty", "corpus", "dist", "build"}
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^'\"\s#]+)")
SHA = re.compile(r"@[0-9a-f]{40}$")
PANIC = re.compile(r'''\.unwrap\(\)|\.expect\(\s*(?:"|&?format!)|\bpanic!\(|\bunreachable!\(|\btodo!\(|\bunimplemented!\(''')
SECRET = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY-----|ghp_[A-Za-z0-9]{36}|"
    r"github_pat_[A-Za-z0-9_]{50,}|sk-ant-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{20,}"
)
ROOT_DENY = "clippy::unwrap_used"
TEST_START = re.compile(r"^\s*(?:#\[cfg\([^\n]*\btest\b[^\n]*\)\]|(?:pub )?mod tests?\b)", re.M)


def walk(root, suffixes):
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file() and p.suffix in suffixes:
            yield p


def read(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def is_test_path(rel):
    parts = rel.parts
    name = rel.name
    return (
        "tests" in parts or "benches" in parts or "examples" in parts or "testkit" in parts or "xtask" in parts
        or name.startswith("test") or "_test" in name or name.endswith("tests.rs")
    )


def scan(root):
    r = {"repo": root.name}
    try:
        r["commit"] = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        r["commit"] = ""
    cargo = root / "Cargo.toml"
    r["rust"] = cargo.exists()
    m = re.search(r'^version\s*=\s*"([^"]+)"', read(cargo), re.M) if cargo.exists() else None
    r["version"] = m.group(1) if m else None
    for name, f in [("cargo_lock", "Cargo.lock"), ("deny_toml", "deny.toml"), ("security_md", "SECURITY.md"),
                    ("agents_md", "AGENTS.md"), ("renovate", "renovate.json")]:
        r[name] = (root / f).exists() or (name == "renovate" and (root / ".github" / "renovate.json").exists())

    # workflows
    unpinned, no_perms, prt, coe = [], [], [], []
    wf_dir = root / ".github" / "workflows"
    for wf in sorted(list(wf_dir.glob("*.yml")) + list(wf_dir.glob("*.yaml"))) if wf_dir.is_dir() else []:
        text = read(wf)
        if not re.search(r"^permissions:", text, re.M) and not re.search(r"^\s+permissions:", text, re.M):
            no_perms.append(wf.name)
        if re.search(r"^\s*pull_request_target\s*:?", text, re.M):
            prt.append(wf.name)
        if re.search(r"continue-on-error:\s*true", text):
            coe.append(wf.name)
        for n, line in enumerate(text.splitlines(), 1):
            mm = USES.match(line)
            if mm and not mm.group(1).startswith("./") and not SHA.search(mm.group(1)) and "@sha256:" not in mm.group(1):
                unpinned.append(f"{wf.name}:{n}")
    r["workflows"] = {"unpinned_actions": unpinned, "without_permissions": no_perms,
                      "pull_request_target": prt, "continue_on_error": coe}

    # Rust sources
    panic_prod = unsafe_n = ignored = todo = 0
    roots_missing, big = [], []
    panic_files = {}
    for p in walk(root, {".rs"}):
        rel = p.relative_to(root)
        text = read(p)
        lines = text.count("\n") + 1
        big.append((lines, str(rel)))
        if p.name in ("lib.rs", "main.rs") and not is_test_path(rel) and ROOT_DENY not in text:
            manifest = p.parent.parent / "Cargo.toml"
            inherits = manifest.exists() and re.search(r"^\[lints\]\s*\n\s*workspace\s*=\s*true", read(manifest), re.M)
            if not inherits:
                roots_missing.append(str(rel))
        ignored += len(re.findall(r"#\[ignore", text))
        todo += len(re.findall(r"\b(?:TODO|FIXME|XXX)\b", text))
        if is_test_path(rel):
            continue
        cm = TEST_START.search(text)
        prod = text if not cm else text[: cm.start()]
        n = 0
        for line in prod.splitlines():
            s = line.strip()
            if s.startswith("//"):
                continue
            n += len(PANIC.findall(line))
        if n:
            panic_files[str(rel)] = n
        panic_prod += n
        unsafe_n += len(re.findall(r"\bunsafe\s*(?:\{|fn|impl|extern)", prod))
    r["rust_src"] = {
        "panic_shortcuts_prod_heuristic": panic_prod,
        "top_panic_files": sorted(panic_files.items(), key=lambda kv: -kv[1])[:5],
        "unsafe_blocks_prod": unsafe_n,
        "ignored_tests": ignored,
        "todo_fixme": todo,
        "crate_roots_without_panic_lints": roots_missing,
        "largest_files": sorted(big, reverse=True)[:3],
    }

    # dependencies
    git_deps = set()
    for toml in walk(root, {".toml"}):
        if toml.name != "Cargo.toml":
            continue
        t = read(toml)
        for mm in re.finditer(r'git\s*=\s*"([^"]+)"', t):
            if "getnodalia/" not in mm.group(1):
                git_deps.add(mm.group(1))
    lock = root / "Cargo.lock"
    if lock.exists():
        for mm in re.finditer(r'source = "git\+([^"#?]+)', read(lock)):
            if "getnodalia/" not in mm.group(1):
                git_deps.add(mm.group(1))
    r["non_nodalia_git_sources"] = sorted(git_deps)

    # secrets
    hits = []
    for p in walk(root, {".rs", ".toml", ".yml", ".yaml", ".json", ".md", ".sh", ".py", ".js", ".ts", ".env", ".txt"}):
        if p.stat().st_size > 2_000_000:
            continue
        for n, line in enumerate(read(p).splitlines(), 1):
            if SECRET.search(line):
                hits.append(f"{p.relative_to(root)}:{n}")
    r["secret_pattern_hits"] = hits[:10]
    return r


def render(results):
    out = ["| repo | version | commit | panic shortcuts (heuristic, noisy) | unsafe | ignored tests | roots w/o panic lints | unpinned actions | wf w/o permissions | non-nodalia git | secret hits |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        s = r["rust_src"]
        w = r["workflows"]
        out.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["repo"], r["version"] or "-", r["commit"], s["panic_shortcuts_prod_heuristic"], s["unsafe_blocks_prod"],
            s["ignored_tests"], len(s["crate_roots_without_panic_lints"]), len(w["unpinned_actions"]),
            len(w["without_permissions"]), len(r["non_nodalia_git_sources"]), len(r["secret_pattern_hits"])))
    return "\n".join(out)


def main(argv):
    as_json = "--json" in argv
    dirs = [a for a in argv if not a.startswith("--")]
    results = [scan(pathlib.Path(d).resolve()) for d in dirs if pathlib.Path(d).is_dir()]
    print(json.dumps(results, indent=1) if as_json else render(results))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
