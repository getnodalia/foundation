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

REPO = "https://github.com/getnodalia/foundation"
NAMES = {"nodalia-fonts-build", "nodalia-i18n", "nodalia-xml", "nodalia-codepage"}


def revision(value: str) -> str:
    if not re.fullmatch("[0-9a-f]{40}", value):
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
    return subprocess.run(["git", "-C", str(repo), *args], input=data, stdout=subprocess.PIPE,
                          check=True).stdout


def snapshot(repo: Path, source: str, pins: dict[str, str], previous: str | None = None,
             verify: str | None = None) -> str:
    """No checkout or index. Verification compares the complete tree and parent list."""
    parents = [revision(source)]
    if previous:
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
    if verify:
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


def verify_catalog(repo: Path, path: Path) -> int:
    """Verify all trees, including the chain keeping older app pins reachable."""
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty snapshot list")
    previous = None
    for row in rows:
        commit = revision(row["commit"])
        previous = snapshot(repo, row["source"], row["pins"], previous, commit)
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?")
    parser.add_argument("--check-catalog", type=Path)
    parser.add_argument("pins", nargs="*", metavar="NAME=SHA")
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--previous")
    parser.add_argument("--verify", help="check this existing snapshot instead of creating one")
    args = parser.parse_args()
    try:
        if args.check_catalog:
            if args.source or args.pins or args.previous or args.verify:
                parser.error("--check-catalog takes only --repo")
            print(f"{verify_catalog(args.repo, args.check_catalog)} snapshots verified")
            return
        if not args.source or not args.pins:
            parser.error("provide a source and at least one package pin")
        pins = dict(pair.split("=", 1) for pair in args.pins)
        if len(pins) != len(args.pins):
            parser.error("duplicate dependency")
        print(snapshot(args.repo, args.source, pins, args.previous, args.verify))
    except (ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
