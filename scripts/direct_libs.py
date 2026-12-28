#!/usr/bin/env python3
"""Build or verify a library snapshot with explicit Foundation workspace dependencies.

The original snapshot remains the first parent. An optional second parent retains
the preceding output. This tool writes Git objects only, never refs or worktrees.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/getnodalia/foundation"
NAMES = {"nodalia-atomic", "nodalia-fonts-build", "nodalia-i18n", "nodalia-xml", "nodalia-codepage", "nodalia-sheet"}


def revision(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError(f"expected a full commit ID, got {value!r}")
    return value


def validate_target(name: str, workspace: bytes, manifest: bytes) -> None:
    root = tomllib.loads(workspace.decode())["workspace"]
    package = tomllib.loads(manifest.decode())["package"]
    if (name not in NAMES or name.removeprefix("nodalia-") not in root["members"]
            or package["name"] != name or package["version"] != {"workspace": True}
            or root["package"]["version"] != "1.0.0"):
        raise ValueError(f"{name} is not a Foundation 1.0 workspace package")


def render(source: bytes, pins: dict[str, str]) -> bytes:
    """Replace only the selected plain workspace paths, keeping all other bytes."""
    if not pins or pins.keys() - NAMES:
        raise ValueError("expected at least one supported package")
    text = source.decode()
    expected = tomllib.loads(text)
    deps = expected["workspace"]["dependencies"]
    for name, commit in sorted(pins.items()):
        path = "crates/" + name.removeprefix("nodalia-")
        old = f'{name} = {{ path = "{path}" }}'
        if deps.get(name) != {"path": path} or text.splitlines().count(old) != 1:
            raise ValueError(f"expected exactly one plain workspace path for {name}")
        deps[name] = {"git": REPO, "rev": revision(commit), "version": "=1.0.0"}
        new = f'{name} = {{ git = "{REPO}", rev = "{commit}", version = "=1.0.0" }}'
        text = re.sub("^" + re.escape(old) + r"(?=\r?$)", new, text, flags=re.MULTILINE)
    if tomllib.loads(text) != expected:
        raise ValueError("unrelated manifest changes")
    return text.encode()


def git(repo: Path, *args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(["git", *args], cwd=repo, input=data, stdout=subprocess.PIPE,
                          check=True).stdout


def snapshot(repo: Path, source: str, pins: dict[str, str], previous: str | None = None,
             verify: str | None = None) -> str:
    """No checkout or index. Verification compares the complete tree and parent list."""
    parents = [revision(source)]
    if previous is not None:
        parents.append(revision(previous))
    if pins.keys() - NAMES:
        raise ValueError("unsupported package")
    for name, commit in pins.items():
        prefix = revision(commit) + ":crates/"
        validate_target(name, git(repo, "show", prefix + "Cargo.toml"),
                        git(repo, "show", prefix + name.removeprefix("nodalia-") + "/Cargo.toml"))
    manifest = render(git(repo, "show", source + ":Cargo.toml"), pins)
    entries = git(repo, "ls-tree", "-z", source).split(b"\0")
    root = next(entry for entry in entries if entry.endswith(b"\tCargo.toml"))
    if not root.startswith(b"100644 blob "):
        raise ValueError("expected a regular root manifest")
    if verify is not None:
        obj = revision(verify)
        actual = git(repo, "show", "-s", "--format=%P", obj).decode().split()
        if actual != parents or git(repo, "diff", "--name-only", "-z", source, obj) != b"Cargo.toml\0":
            raise ValueError("unexpected parents or changes outside the root manifest")
        if (git(repo, "show", obj + ":Cargo.toml") != manifest
                or not git(repo, "ls-tree", obj, "Cargo.toml").startswith(b"100644 blob ")):
            raise ValueError("unexpected manifest contents or mode")
        return obj
    blob = git(repo, "hash-object", "-w", "--stdin", data=manifest).strip()
    entries[entries.index(root)] = b"100644 blob " + blob + b"\tCargo.toml"
    tree = git(repo, "mktree", "-z", data=b"\0".join(entries)).decode().strip()
    changes = "\n".join(f"{key}: {value}" for key, value in sorted(pins.items()))
    args = [arg for parent in parents for arg in ("-p", parent)]
    message = f"Direct Foundation dependencies for {source[:12]}\n\nSource: {source}\n{changes}\n"
    return git(repo, "commit-tree", tree, *args, "-m", message).decode().strip()


def catalog(repo: Path, *, sheet: bool = False) -> list[dict]:
    """The input is always the tracked file in this checkout."""
    folder = repo / "status"
    path = folder / ("sheet-libraries.json" if sheet else "direct-libraries.json")
    if folder.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError(f"expected a regular status/{path.name} in this checkout")
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty snapshot list")
    return rows


def verify_catalog(repo: Path, rows: list[dict]) -> str | None:
    """Verify all trees, including the chain keeping older app pins reachable."""
    previous = None
    for row in rows:
        commit = revision(row["commit"])
        previous = snapshot(repo, row["source"], row["pins"], previous, commit)
    return previous


def generate_last(repo: Path, rows: list[dict]) -> str:
    """Only consent to creating an object for an explicitly unpinned final row."""
    if rows[-1].get("commit", "") is not None:
        raise ValueError("the last row must contain an explicit null commit")
    previous = verify_catalog(repo, rows[:-1])
    return snapshot(repo, rows[-1]["source"], rows[-1]["pins"], previous)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate-last", action="store_true", help="build the pending final row")
    parser.add_argument("--sheet", action="store_true", help="use the separate nodalia/libs-sheet chain")
    args = parser.parse_args()
    try:
        rows = catalog(ROOT, sheet=args.sheet)
        if args.generate_last:
            print(generate_last(ROOT, rows))
        else:
            tip = verify_catalog(ROOT, rows)
            print(f"{len(rows)} snapshots verified up to {tip}")
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
