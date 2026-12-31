#!/usr/bin/env python3
"""How much of Nodalia's code is still inherited from someone else's project.

A source file is read as a stream of tokens: comments and whitespace are dropped, every identifier
that is not a keyword becomes the same placeholder, and a comma before a closing bracket is removed.
A token is inherited when it sits inside a run of `tokens` tokens that also appears in a reference
(the project's base commit, a shared library it was generated from, or an external engine).
Renaming, reformatting and rewriting comments therefore leave the figure as it was.

    provenance.py report --cache DIR            measure every component, write status/provenance*
    provenance.py consumers APP/Cargo.lock ...  inspect Foundation pins and remaining 0.x callers
    provenance.py render                        rewrite the documents from the recorded figures
    provenance.py check --app NAME --repo DIR   fail if a change adds inherited code (CI)

The components are listed in status/provenance/components.toml. Nothing is downloaded into the tree and no
source from the references is stored: only counts are.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "status" / "provenance" / "components.toml"
STATUS = ROOT / "status" / "provenance" / "figures.json"
DOCUMENT = ROOT / "status" / "provenance.md"
MODULES = ROOT / "status" / "provenance" / "modules.md"
START, END = "<!-- {} -->\n", "<!-- /{} -->\n"

C_LIKE = {
    ".rs", ".c", ".h", ".cc", ".cpp", ".hpp", ".mm", ".swift", ".java", ".kt", ".cs",
    ".js", ".ts", ".vala", ".glsl", ".wgsl",
}
SOURCES = C_LIKE | {".py"}
# Third-party code kept inside a repository. An app's `include` brings back the parts of it that
# are inherited rather than general-purpose libraries.
SKIPPED_DIRS = {"vendor", "thirdparty", "third-party", "third_party", "node_modules", "target", ".git"}
GROUPED_DIRS = {"crates", "apps", "modules", "packages", "libs", "plugins", "tools", "platform", "servers", "solidcore"}

PRODUCT_NAMES = re.compile(
    "photocraft|vectorcraft|wordcraft|gridcraft|deckcraft|cadcraft|solidcraft|filmcraft|lightcraft|"
    "pdfcraft|designcraft|anicraft|effectcraft|figcraft|artcraft|storytold|slipmat|hylki|epiphany|"
    "ephy|bazaar|godot|nodalia|lienzo|pluma|letra|celdas|l[aá]mina|forja|torno|toma|luz|papel|"
    "pliego|[aá]nima|pulso|trama|orbe|buz[oó]n|br[uú]jula|tienda|vinilo|craft"
)
_STRING = r'b?r(?P<hashes>#*)".*?"(?P=hashes)|b?"(?:\\.|[^"\\])*"'
_REST = (
    r"'(?:\\.[^'\n]*|[^\\'\n])'|'[A-Za-z_]\w*|[A-Za-z_]\w*|\d[\w.]*|"
    r"::|->|=>|==|!=|<=|>=|&&|\|\||\+=|-=|\*=|/=|\.\.=|\.\.|\S"
)
C_TOKENS = re.compile(rf"//[^\n]*|/\*.*?\*/|{_STRING}|{_REST}", re.S)
PY_TOKENS = re.compile(rf"""#[^\n]*|\"\"\".*?\"\"\"|'''.*?'''|{_STRING}|'(?:\\.|[^'\\\n])*'|{_REST}""", re.S)
KEYWORDS = frozenset(
    "as async await break case catch class const continue crate def default delete do dyn elif else "
    "enum except extern false final finally fn for from func function guard if impl import in "
    "interface let loop match mod move mut namespace new None nil not null override private "
    "protected pub public ref return self Self static struct super switch template this throw throws "
    "trait true True False try type typedef typename union unsafe use using var virtual void where "
    "while yield char short int long float double bool auto sizeof lambda pass raise with and or is".split()
)
CLOSERS = frozenset(")]}")


def tokenize(text: str, suffix: str) -> list[str]:
    pattern = PY_TOKENS if suffix == ".py" else C_TOKENS
    comment = ("#",) if suffix == ".py" else ("//", "/*")
    out: list[str] = []
    for found in pattern.finditer(text):
        token = found.group(0)
        first = token[0]
        if token.startswith(comment):
            continue
        if '"' in token or (first == "'" and token.endswith("'") and len(token) > 1):
            token = PRODUCT_NAMES.sub("§", token.lower())
        elif first.isalpha() or first == "_":
            if token not in KEYWORDS:
                token = "I"
        if token in CLOSERS and out and out[-1] == ",":
            out.pop()
        out.append(token)
    return out


def windows(tokens: list[str], size: int):
    for start in range(len(tokens) - size + 1):
        yield start, hash(tuple(tokens[start : start + size]))


def covered(tokens: list[str], known: set[int], size: int) -> int:
    total = end = 0
    for start, window in windows(tokens, size):
        if window in known:
            total += start + size - max(start, end)
            end = start + size
    return total


def is_source(name: str, include: list[str], exclude: list[str]) -> bool:
    path = Path(name)
    if path.suffix not in SOURCES:
        return False
    for prefix in exclude:
        if name == prefix or name.startswith(prefix.rstrip("/") + "/"):
            return False
    if any(name.startswith(prefix.rstrip("/") + "/") for prefix in include):
        return not (set(path.parts) & {"node_modules", "target"})
    return not (set(path.parts[:-1]) & SKIPPED_DIRS)


def module_of(name: str) -> str:
    parts = Path(name).parts
    if len(parts) == 1:
        return "(root)"
    if parts[0] == "vendor":
        return "/".join(parts[:2])
    if parts[0] in GROUPED_DIRS and len(parts) > 2:
        return "/".join(parts[:2])
    return parts[0]


def walk(root: Path, include: list[str] | None = None, exclude: list[str] | None = None):
    """Yields (relative name, text) of every source file under `root`."""
    for directory, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in {".git", "target", "node_modules", ".foundation"})
        for name in sorted(names):
            path = Path(directory, name)
            relative = path.relative_to(root).as_posix()
            if path.is_symlink() or not is_source(relative, include or [], exclude or []):
                continue
            yield relative, path.read_text(encoding="utf-8", errors="ignore")


def known_windows(wanted: set[int], references: list[Path], size: int) -> set[int]:
    """The windows of `wanted` that appear in any of the reference trees."""
    found: set[int] = set()
    for reference in references:
        for name, text in walk(reference, include=["vendor"]):
            tokens = tokenize(text, Path(name).suffix)
            found.update(w for _, w in windows(tokens, size) if w in wanted)
    return found


def measure(files: list[tuple[str, str]], references: list[Path], size: int) -> dict:
    tokenized = [(name, tokenize(text, Path(name).suffix)) for name, text in files]
    wanted = {w for _, tokens in tokenized for _, w in windows(tokens, size)}
    known = known_windows(wanted, references, size)
    modules: dict[str, list[int]] = {}
    per_file: dict[str, tuple[int, int]] = {}
    for name, tokens in tokenized:
        inherited = covered(tokens, known, size)
        per_file[name] = (len(tokens), inherited)
        entry = modules.setdefault(module_of(name), [0, 0])
        entry[0] += len(tokens)
        entry[1] += inherited
    return {
        "tokens": sum(v[0] for v in modules.values()),
        "inherited": sum(v[1] for v in modules.values()),
        "modules": {k: {"tokens": v[0], "inherited": v[1]} for k, v in sorted(modules.items())},
        "files": per_file,
    }


def percent(inherited: int, tokens: int) -> float:
    return 100.0 * inherited / tokens if tokens else 0.0


# --- fetching ---------------------------------------------------------------------------------


def run(*command: str, cwd: Path | None = None) -> str:
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    if done.returncode:
        raise SystemExit(f"{' '.join(command[:4])} failed: {done.stderr.strip()[-2000:]}")
    return done.stdout


def extract(data: bytes, into: Path) -> None:
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(into, filter="data")


def fetch_commit(repo: str, commit: str, cache: Path) -> Path:
    """The tree of `repo` at `commit` (a SHA or a branch), extracted under `cache`."""
    trees = cache / "trees" / repo.replace("/", "--")
    if re.fullmatch("[0-9a-f]{40}", commit) and (trees / commit).exists():
        return trees / commit
    mirror = cache / "git" / repo.replace("/", "--")
    # Each pinned revision gets its own shallow boundary. Fetching unrelated
    # snapshots into one shallow mirror can invalidate Git's shallow file.
    if re.fullmatch("[0-9a-f]{40}", commit):
        mirror = mirror / commit
    # A branch name uses the repository's own directory, which already exists once a pinned
    # revision of it has been fetched below it.
    if not (mirror / "HEAD").exists():
        mirror.mkdir(parents=True, exist_ok=True)
        run("git", "init", "--quiet", "--bare", str(mirror))
    url = f"https://github.com/{repo}"
    run("git", "-C", str(mirror), "fetch", "--quiet", "--depth", "1", url, commit)
    sha = run("git", "-C", str(mirror), "rev-parse", "FETCH_HEAD").strip()
    tree = trees / sha
    if not tree.exists():
        partial = tree.with_name(sha + ".partial")
        partial.mkdir(parents=True, exist_ok=True)
        # The mirror holds no LFS objects, so a machine with git-lfs installed (CI) must not run its
        # filter: LFS files stay as pointers, as they do without it. No measured source is in LFS.
        no_lfs = ["-c", "filter.lfs.smudge=", "-c", "filter.lfs.process=", "-c", "filter.lfs.required=false"]
        archive = subprocess.run(
            ["git", "-C", str(mirror), *no_lfs, "archive", "--format=tar", sha], capture_output=True, check=True
        )
        extract(archive.stdout, partial)
        partial.rename(tree)
    return tree


def fetch_crate(name: str, version: str, sha256: str, cache: Path) -> Path:
    tree = cache / "crates" / f"{name}-{version}"
    if tree.exists():
        return tree
    url = f"https://static.crates.io/crates/{name}/{name}-{version}.crate"
    request = urllib.request.Request(url, headers={"User-Agent": "nodalia-provenance"})
    with urllib.request.urlopen(request, timeout=120) as answer:
        data = answer.read()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise SystemExit(f"{name} {version}: the download does not match its recorded checksum")
    partial = tree.with_name(tree.name + ".partial")
    partial.mkdir(parents=True, exist_ok=True)
    extract(data, partial)
    partial.rename(tree)
    return tree


class Config:
    def __init__(self, path: Path = CONFIG):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        self.size: int = data["tokens"]
        self.refs: dict = data.get("refs", {})
        self.apps: dict = data.get("apps", {})
        self.libraries: dict = data.get("libraries", {})
        self.engines: dict = data.get("engines", {})
        self.own: dict = data.get("own", {})

    def reference_trees(self, names: list[str], cache: Path) -> list[Path]:
        trees: list[Path] = []
        for name in names:
            ref = self.refs[name]
            if "crates" in ref:
                trees += [fetch_crate(c["name"], ref["version"], c["sha256"], cache) for c in ref["crates"]]
                continue
            tree = fetch_commit(ref["repo"], ref["commit"], cache)
            trees += [tree / p for p in ref["paths"]] if "paths" in ref else [tree]
        return trees


def app_references(config: Config, name: str, cache: Path) -> list[Path]:
    app = config.apps[name]
    trees = [fetch_commit(app["repo"], app["base"], cache)] if "base" in app else []
    return trees + config.reference_trees(app.get("refs", []), cache)


def lock_packages(tree: Path, locks: list[str]) -> list[dict]:
    packages: list[dict] = []
    for lock in locks:
        path = tree / lock
        if path.is_file():
            packages += tomllib.loads(path.read_text(encoding="utf-8")).get("package", [])
    return packages


def is_own(config: Config, package: dict) -> bool:
    """Whether a locked crate is one Nodalia wrote again: listed in [own], at version 1 or later.

    The library it replaces has the same name at a 0.x version, so both conditions matter. An own
    crate is not taken on trust either: the report measures it against what it replaces.
    """
    major = package.get("version", "0").split(".")[0]
    return package["name"] in config.own.get("crates", []) and major != "0"


def pinned_to(package: dict, repo: str) -> bool:
    """A full Git revision from this repository, resolved to the same commit."""
    url = f"git+https://github.com/getnodalia/{repo}?rev="
    source = package.get("source", "")
    return source.startswith(url) and bool(re.fullmatch(r"([0-9a-f]{40})#\1", source[len(url):]))


def consumer_state(entries: list[dict], targets: list[dict], old: list[dict]) -> str:
    if len(targets) + len(old) != len(entries):
        return "unverified"
    if len(targets) > 1:
        return "mixed"
    if not targets:
        return "legacy" if all(pinned_to(p, "foundation") for p in old) else "unverified"
    if not old:
        return "foundation"
    if any(pinned_to(p, "foundation") for p in old):
        return "mixed"
    target = targets[0]
    if (len(old) == 1 and pinned_to(old[0], "nodalia-design")
            and old[0].get("dependencies") == [f"{target['name']} {target['version']}"]):
        return "via-compat"
    return "unverified"


def consumer_rows(config: Config, packages: list[dict]) -> list[dict]:
    """One row per shared crate in this lockfile. Never join packages across apps."""
    users: dict[str, set[str]] = {}
    groups: dict[str, list[dict]] = {}
    tracked = set(config.own["crates"])
    for package in packages:
        if package["name"] in tracked:
            groups.setdefault(package["name"], []).append(package)
        for dependency in package.get("dependencies", []):
            name = dependency.partition(" ")[0]
            if name in tracked:
                users.setdefault(dependency, set()).add(package["name"])

    rows = []
    for name, entries in sorted(groups.items()):
        targets = [p for p in entries if re.match(r"[1-9][0-9]*\.", p["version"]) and pinned_to(p, "foundation")]
        old = [p for p in entries if p["version"].startswith("0.")]
        # Cargo omits version and source when the shorter ID is unique.
        # Match those IDs only when they identify a single package here.
        qualified = {}
        for package in entries:
            versioned = f"{name} {package['version']}"
            full = f"{versioned} ({package.get('source', '').partition('#')[0]})"
            for key in (name, versioned, full):
                qualified.setdefault(key, []).append(package)

        callers: set[str] = set()
        pins = sorted({p["source"].partition("#")[2] for p in targets})
        by_pin: dict[str, set[str]] = {pin: set() for pin in pins}
        for key, candidates in qualified.items():
            if len(candidates) != 1 or key not in users:
                continue
            package = candidates[0]
            if package in old:
                callers.update(users[key])
            elif package in targets:
                by_pin[package["source"].partition("#")[2]].update(users[key])

        row = {
            "name": name, "state": consumer_state(entries, targets, old), "old_callers": sorted(callers),
            "pins": pins,
        }
        if len(pins) > 1:
            row["pin_callers"] = {pin: sorted(names) for pin, names in by_pin.items()}
        rows.append(row)
    return rows


def consumers(args: argparse.Namespace) -> int:
    config = Config()
    results = {}
    for path in args.locks:
        try:
            packages = tomllib.loads(path.read_text(encoding="utf-8")).get("package")
            if not isinstance(packages, list) or not packages:
                raise ValueError("no packages in lockfile")
            results[str(path)] = consumer_rows(config, packages)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            return 2
    if args.json:
        print(json.dumps(results, indent=2, sort_keys=True))
    else:
        for path, rows in results.items():
            print(path)
            for row in rows:
                callers = ", ".join(row["old_callers"]) or "-"
                pins = ", ".join(pin[:12] for pin in row["pins"]) or "-"
                print(f"  {row['name']:<25} {row['state']:<12} {pins}   0.x callers: {callers}")
                for pin, names in row.get("pin_callers", {}).items():
                    print(f"    {pin[:12]} <- {', '.join(names) or '-'}")
    if args.fail_on_split and any("pin_callers" in row for rows in results.values() for row in rows):
        return 1
    return 0


def own_dependencies(config: Config, packages: list[dict]) -> dict[str, str]:
    """The own crates in a Cargo.lock and the commit each is locked at."""
    return {
        package["name"]: package["source"].partition("#")[2]
        for package in packages
        if is_own(config, package) and "#" in package.get("source", "")
    }


def inherited_dependencies(config: Config, packages: list[dict]) -> set[str]:
    """Names, in a Cargo.lock, of crates that are inherited code wherever they are used."""
    names: set[str] = set()
    for package in packages:
        name, source = package["name"], package.get("source", "")
        from_library = not is_own(config, package) and any(
            library["source"] in source and name not in library.get("ignore", [])
            for library in config.libraries.values()
        )
        external = any(name in engine.get("packages", []) for engine in config.engines.values())
        if from_library or external:
            names.add(name)
    return names


def locked_revisions(config: Config, packages: list[dict]) -> dict[str, str]:
    """The commit of its library repository that each inherited library crate is locked at."""
    wanted = inherited_dependencies(config, packages)
    sources = {library["source"] for library in config.libraries.values()}
    found: dict[str, str] = {}
    for package in packages:
        source = package.get("source", "")
        url, pinned, commit = source.partition("#")
        if package["name"] in wanted and pinned and any(s in url for s in sources):
            found[package["name"]] = commit
    return found


# --- check (CI) -------------------------------------------------------------------------------


def changed_files(repo: Path, before: str) -> list[str]:
    out = run("git", "-C", str(repo), "diff", "--name-only", "--no-renames", "-z", before, "HEAD")
    return [name for name in out.split("\0") if name]


def show(repo: Path, revision: str, name: str) -> str | None:
    done = subprocess.run(
        ["git", "-C", str(repo), "show", f"{revision}:{name}"], capture_output=True, check=False
    )
    return done.stdout.decode("utf-8", "ignore") if done.returncode == 0 else None


def judge(added: int, growth: int, allowance: int, share: float) -> bool:
    """Whether a change that moves `added` inherited tokens is acceptable.

    Independent code shares a few runs with any large project by chance (under 1 % of it at
    50 tokens), so a change may add `allowance` tokens, or `share` of the code it adds.
    """
    return added <= max(allowance, int(share * max(0, growth)))


def check(args: argparse.Namespace) -> int:
    config = Config()
    app = config.apps[args.app]
    repo = Path(args.repo).resolve()
    include, exclude = app.get("include", []), app.get("exclude", [])
    cache = Path(args.cache or tempfile.mkdtemp(prefix="provenance-"))
    references = app_references(config, args.app, cache)

    head = measure(list(walk(repo, include, exclude)), references, config.size)
    changed = [n for n in changed_files(repo, args.before) if is_source(n, include, exclude)]
    old_files = [(n, text) for n in changed if (text := show(repo, args.before, n)) is not None]
    old = measure(old_files, references, config.size)
    new = [head["files"].get(n, (0, 0)) for n in changed]
    added = sum(i for _, i in new) - old["inherited"]
    growth = sum(t for t, _ in new) - old["tokens"]
    before = percent(head["inherited"] - added, head["tokens"] - growth)
    after = percent(head["inherited"], head["tokens"])

    locks = app.get("locks", ["Cargo.lock"])
    old_locks = [
        package
        for lock in locks
        if (text := show(repo, args.before, lock)) is not None
        for package in tomllib.loads(text).get("package", [])
    ]
    known = set()
    if STATUS.is_file():
        apps = json.loads(STATUS.read_text(encoding="utf-8"))["apps"]
        known = {name for app_figures in apps.values() for name in app_figures["dependencies"]}
    pulled = (
        inherited_dependencies(config, lock_packages(repo, locks))
        - inherited_dependencies(config, old_locks)
        - known
    )

    lines = [
        f"## Inherited code in {args.app}",
        "",
        f"Before this change **{before:.2f} %**, after it **{after:.2f} %** "
        f"({added:+,} inherited tokens, {growth:+,} tokens in all).",
    ]
    failures = []
    if not judge(added, growth, args.allowance, args.share):
        failures.append(f"The change adds {added:,} tokens of inherited code.")
        worst = sorted(
            ((head["files"].get(n, (0, 0))[1] - old["files"].get(n, (0, 0))[1], n) for n in changed),
            reverse=True,
        )
        failures += [f"  {name}: +{delta:,}" for delta, name in worst[:15] if delta > 0]
    if pulled:
        failures.append(
            "The change adds inherited libraries that no Nodalia app used before: " + ", ".join(sorted(pulled))
        )
    if failures:
        lines += ["", "### Not accepted", ""] + [f"- {f.strip()}" for f in failures]
    report = "\n".join(lines) + "\n"
    print(report)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as out:
            out.write(report)
    return 1 if failures else 0


# --- report -----------------------------------------------------------------------------------


def measure_app(name: str, cache: str, head: str | None) -> tuple[str, dict]:
    config = Config()
    app = config.apps[name]
    cache_dir = Path(cache)
    tree = fetch_commit(app["repo"], head or app.get("branch", "main"), cache_dir)
    files = list(walk(tree, app.get("include", []), app.get("exclude", [])))
    result = measure(files, app_references(config, name, cache_dir), config.size)
    del result["files"]
    result["repo"] = app["repo"]
    result["commit"] = tree.name
    packages = lock_packages(tree, app.get("locks", ["Cargo.lock"]))
    result["dependencies"] = sorted(inherited_dependencies(config, packages))
    result["revisions"] = locked_revisions(config, packages)
    result["own"] = own_dependencies(config, packages)
    return name, result


def tree_tokens(tree: Path) -> int:
    return sum(len(tokenize(text, Path(name).suffix)) for name, text in walk(tree, include=["vendor"]))


def crate_directories(tree: Path) -> dict[str, Path]:
    found = {}
    for manifest in sorted(tree.glob("**/Cargo.toml"), key=lambda m: (len(m.parts), m.parts)):
        if "target" in manifest.relative_to(tree).parts:
            continue
        package = tomllib.loads(manifest.read_text(encoding="utf-8")).get("package", {})
        if "name" in package:
            found.setdefault(package["name"], manifest.parent)
    return found


def measure_libraries(config: Config, apps: dict[str, dict], cache: Path) -> list[dict]:
    """One row per library crate, sized at the revision that most apps lock."""
    engines = {name for engine in config.engines.values() for name in engine.get("packages", [])}
    users: dict[str, list[str]] = {}
    locked: dict[str, dict[str, int]] = {}
    for app, result in apps.items():
        for crate in result["dependencies"]:
            if crate not in engines:
                users.setdefault(crate, []).append(app)
        for crate, commit in result["revisions"].items():
            if crate not in engines:
                counts = locked.setdefault(crate, {})
                counts[commit] = counts.get(commit, 0) + 1
    crates: dict[str, dict[str, Path]] = {}
    rows, missing = [], []
    for name in sorted(users):
        directory = None
        for commit in sorted(locked.get(name, {}), key=lambda c: (-locked[name][c], c)):
            if commit not in crates:
                crates[commit] = crate_directories(fetch_commit("getnodalia/foundation", commit, cache))
            if directory := crates[commit].get(name):
                break
        if directory is None:
            missing.append(name)
            continue
        tokens = tree_tokens(directory)
        rows.append({"name": name, "tokens": tokens, "inherited": tokens, "used_by": sorted(users[name])})
    if missing:
        raise SystemExit("library crates not found at their locked revision: " + ", ".join(missing))
    return sorted(rows, key=lambda r: (-len(r["used_by"]), -r["tokens"], r["name"]))


def measure_own_crates(config: Config, apps: dict[str, dict], cache: Path) -> list[dict]:
    """One row per own crate some app uses, with whatever in it still matches the old libraries."""
    locked: dict[str, dict[str, list[str]]] = {}
    for app, result in apps.items():
        for crate, commit in result.get("own", {}).items():
            locked.setdefault(crate, {}).setdefault(commit, []).append(app)
    references = config.reference_trees(config.own.get("refs", []), cache) if locked else []
    rows = []
    for name, commits in sorted(locked.items()):
        commit = min(commits, key=lambda c: (-len(commits[c]), c))
        directory = crate_directories(fetch_commit("getnodalia/foundation", commit, cache)).get(name)
        if directory is None:
            raise SystemExit(f"{name}: not found at its locked revision {commit}")
        figures = measure(list(walk(directory, include=["vendor"])), references, config.size)
        rows.append({
            "name": name,
            "tokens": figures["tokens"],
            "inherited": figures["inherited"],
            "used_by": sorted(app for users in commits.values() for app in users),
        })
    return rows


def measure_engines(config: Config, apps: dict[str, dict], cache: Path) -> list[dict]:
    rows = []
    for name, engine in config.engines.items():
        used_by = sorted(
            app for app, result in apps.items() if set(engine.get("packages", [])) & set(result["dependencies"])
        )
        tokens = 0
        if used_by:
            tokens = sum(tree_tokens(t) for t in config.reference_trees([engine["ref"]], cache))
        rows.append({"name": name, "tokens": tokens, "inherited": tokens, "used_by": used_by})
    return rows


def totals(data: dict) -> dict[str, tuple[int, int]]:
    groups = {}
    for key, rows in (
        ("apps", [a for a in data["apps"].values() if a["counted"]]),
        ("libraries", data["libraries"]),
        ("engines", data["engines"]),
    ):
        groups[key] = (sum(r["tokens"] for r in rows), sum(r["inherited"] for r in rows))
    groups["all"] = tuple(sum(g[i] for g in groups.values()) for i in (0, 1))
    return groups


def es(number: float, decimals: int = 0) -> str:
    """A number as the Spanish documents write it: 1.234.567 and 97,1."""
    return f"{number:,.{decimals}f}".translate(str.maketrans(",.", ".,"))


def render_summary(data: dict) -> str:
    names = {"apps": "Apps (bases e interfaz)", "libraries": "Librerías compartidas", "engines": "Motores externos", "all": "**Total**"}
    lines = ["| Grupo | Tokens | Heredados | % heredado |", "|---|--:|--:|--:|"]
    for key, (tokens, inherited) in totals(data).items():
        lines.append(f"| {names[key]} | {es(tokens)} | {es(inherited)} | {es(percent(inherited, tokens), 1)} % |")
    lines += ["", "| App | Tokens | Heredados | % heredado | Commit |", "|---|--:|--:|--:|---|"]
    for name, app in sorted(data["apps"].items(), key=lambda a: -a[1]["inherited"]):
        lines.append(
            f"| {name} | {es(app['tokens'])} | {es(app['inherited'])} | "
            f"{es(percent(app['inherited'], app['tokens']), 1)} % | `{app['commit'][:8]}` |"
        )
    lines += ["", "| Motor | Tokens | Usado por |", "|---|--:|---|"]
    for row in data["engines"]:
        lines.append(f"| {row['name']} | {es(row['tokens'])} | {', '.join(row['used_by']) or 'nadie'} |")
    return "\n".join(lines) + "\n"


def render_libraries(data: dict) -> str:
    lines = ["| Librería | Apps que la usan | Tokens | Heredados |", "|---|---|--:|--:|"]
    for row in data["libraries"]:
        lines.append(
            f"| {row['name']} | {len(row['used_by'])}: {', '.join(row['used_by'])} | "
            f"{es(row['tokens'])} | {es(row['inherited'])} |"
        )
    return "\n".join(lines) + "\n"


def render_modules(data: dict) -> str:
    lines = [
        "# Código heredado por módulo",
        "",
        "Generado por `scripts/provenance.py report`. No editar.",
    ]
    for name, app in sorted(data["apps"].items()):
        lines += ["", f"## {name}", "", "| Módulo | Tokens | Heredados | % |", "|---|--:|--:|--:|"]
        for module, row in sorted(app["modules"].items(), key=lambda m: (-m[1]["inherited"], m[0])):
            lines.append(
                f"| {module} | {es(row['tokens'])} | {es(row['inherited'])} | "
                f"{es(percent(row['inherited'], row['tokens']), 1)} |"
            )
    return "\n".join(lines) + "\n"


def replace_block(text: str, tag: str, body: str) -> str:
    start, end = START.format(tag), END.format(tag)
    head, found, rest = text.partition(start)
    _, closed, tail = rest.partition(end)
    if not found or not closed:
        raise SystemExit(f"{DOCUMENT.name} lacks the {tag} markers")
    return head + start + body + end + tail


def write_report(data: dict) -> None:
    STATUS.write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    MODULES.write_text(render_modules(data), encoding="utf-8")
    if DOCUMENT.is_file():
        text = DOCUMENT.read_text(encoding="utf-8")
        text = replace_block(text, "summary", render_summary(data))
        text = replace_block(text, "libraries", render_libraries(data))
        DOCUMENT.write_text(text, encoding="utf-8")


def report(args: argparse.Namespace) -> int:
    config = Config()
    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    heads = dict(h.split("=", 1) for h in args.head)
    # Everything is fetched here, one at a time: the workers only read the cache.
    for name in config.refs:
        config.reference_trees([name], cache)
    for name, app in config.apps.items():
        if "base" in app:
            fetch_commit(app["repo"], app["base"], cache)
        heads[name] = fetch_commit(app["repo"], heads.get(name, app.get("branch", "main")), cache).name
    apps: dict[str, dict] = {}
    with concurrent.futures.ProcessPoolExecutor(args.jobs) as pool:
        work = [pool.submit(measure_app, n, str(cache), heads.get(n)) for n in config.apps]
        for done in concurrent.futures.as_completed(work):
            name, result = done.result()
            result["counted"] = config.apps[name].get("counted", "base" in config.apps[name])
            apps[name] = result
            print(f"{name}: {percent(result['inherited'], result['tokens']):.3f} % ({result['inherited']}/{result['tokens']})", file=sys.stderr, flush=True)
    data = {
        "tokens_window": config.size,
        "apps": apps,
        "libraries": measure_libraries(config, apps, cache) + measure_own_crates(config, apps, cache),
        "engines": measure_engines(config, apps, cache),
    }
    write_report(data)
    for key, (tokens, inherited) in totals(data).items():
        print(f"{key}: {inherited:,} of {tokens:,} inherited ({percent(inherited, tokens):.2f} %)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("check", help="fail when a change adds inherited code")
    one.add_argument("--app", required=True)
    one.add_argument("--repo", default=".")
    one.add_argument("--before", default="HEAD^1", help="revision to compare with")
    one.add_argument("--cache")
    one.add_argument("--allowance", type=int, default=150)
    one.add_argument("--share", type=float, default=0.02)
    one.set_defaults(run=check)
    inventory = commands.add_parser("consumers", help="inspect shared crate versions and 0.x callers offline")
    inventory.add_argument("locks", nargs="+", type=Path, metavar="Cargo.lock")
    inventory.add_argument("--json", action="store_true", help="include full Foundation commit IDs")
    inventory.add_argument("--fail-on-split", action="store_true",
                           help="exit 1 for multiple Foundation revisions of the same crate inside one lockfile")
    inventory.set_defaults(run=consumers)
    every = commands.add_parser("report", help="measure every component and write status/")
    every.add_argument("--cache", required=True)
    every.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    every.add_argument("--head", action="append", default=[], metavar="APP=REV")
    every.set_defaults(run=report)
    again = commands.add_parser("render", help="write the documents again from the recorded figures")
    again.set_defaults(run=lambda _: write_report(json.loads(STATUS.read_text(encoding="utf-8"))) or 0)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
