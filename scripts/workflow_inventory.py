"""Read-only inventory of workflow declarations. Run as python3 -m scripts.workflow_inventory."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

from scripts.check_pins import SHA, USES
from scripts.quality_due import validate
from scripts.release_pins import inspect_caller

QUERY = """
query($endCursor: String) {
  organization(login: "getnodalia") {
    repositories(first: 10, after: $endCursor, orderBy: {field: NAME, direction: ASC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name isEmpty
        workflows: object(expression: "HEAD:.github/workflows") {
          ... on Tree {
            entries { name type object { ... on Blob { isTruncated text } } }
          }
        }
      }
    }
  }
}
"""


def github():
    output = subprocess.check_output(
        ["gh", "api", "graphql", "--paginate", "--slurp", "-f", "query=" + QUERY],
        timeout=180,
    )
    return inventory(json.loads(output))


def inventory(pages):
    """Reject partial API results, even if a prior page was usable."""
    repos = {}
    total = None
    more = True
    for page in pages:
        if page.get("errors") or not more:
            raise ValueError("unexpected GraphQL response")
        batch = page["data"]["organization"]["repositories"]
        if total is not None and batch["totalCount"] != total:
            raise ValueError("repository count changed during scan")
        total = batch["totalCount"]
        more = batch["pageInfo"]["hasNextPage"]
        for node in batch["nodes"]:
            name = node["name"]
            if name in repos:
                raise ValueError(f"{name}: duplicate repository")
            if node["isEmpty"]:
                repos[name] = None
                continue
            tree = node["workflows"]
            files = {}
            for entry in tree["entries"] if tree is not None else ():
                path = entry["name"]
                if not path.endswith((".yml", ".yaml")):
                    continue
                blob = entry["object"]
                if entry["type"] != "blob" or blob["isTruncated"] or blob["text"] is None:
                    raise ValueError(f"{name}/{path}: unreadable workflow")
                files[path] = blob["text"]
            repos[name] = files
    if more or not repos or len(repos) != total:
        raise ValueError("incomplete repository inventory")
    return repos


def local(roots):
    repos = {}
    for root in roots:
        name = root.resolve().name
        if not root.is_dir() or name in repos:
            raise ValueError(f"{root}: missing directory or duplicate name")
        folder = root / ".github/workflows"
        files = {}
        if folder.is_dir():
            for path in folder.iterdir():
                if path.suffix in (".yml", ".yaml"):
                    if path.is_symlink() or not path.is_file():
                        raise ValueError(f"{path}: expected a workflow file")
                    files[path.name] = path.read_text(encoding="utf-8")
        repos[name] = files
    return repos


def events(source):
    """Recognize conventional block keys and short lists. Never infer events from job bodies."""
    match = re.search(r"""^(?:on|'on'|"on"):[ \t]*([^\n]*)""", source, re.M)
    if not match:
        return set()
    inline = match[1].partition("#")[0].strip()
    if inline:
        return {part.strip(" '\"") for part in inline.strip("[]").split(",")}
    result = set()
    indent = None
    for line in source[match.end():].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            break
        spaces = len(line) - len(line.lstrip())
        if indent is None:
            indent = spaces
        if spaces == indent:
            result.add(line.strip().partition(":")[0].strip("'\""))
    return result


def audit(name, files):
    row = {"repo": name, "workflows": len(files or {}), "pr": [], "push": [], "issues": []}
    issues = row["issues"]
    if not files:
        issues.append("empty-repository" if files is None else "no-workflows")
        return row
    for path, source in sorted(files.items()):
        triggers = events(source)
        if "pull_request" in triggers:
            row["pr"].append(path)
        if "push" in triggers:
            row["push"].append(path)
        if path in ("release-auto.yml", "release-auto.yaml") and any(
            (call := USES.match(line)) and call[1].startswith("getnodalia/foundation/.github/workflows/release-")
            for line in source.splitlines()
        ):
            try:
                row["release_revision"] = inspect_caller(source)
            except ValueError:
                issues.append(f"{path}: review release pair")
        for number, line in enumerate(source.splitlines(), 1):
            match = USES.match(line)
            if not match:
                continue
            ref = match[1]
            location = f"{path}:{number}"
            if ref.startswith("./.github/workflows/"):
                if ref.removeprefix("./.github/workflows/") not in files:
                    issues.append(f"{location}: missing local workflow")
            elif ref.startswith("storytold/"):
                issues.append(f"{location}: upstream pipeline dependency")
            elif not ref.startswith("./") and not SHA.search(ref) and not re.fullmatch(
                r"docker://.+@sha256:[0-9a-f]{64}", ref
            ):
                issues.append(f"{location}: unpinned reference")
    for key in ("pr", "push"):
        if not row[key]:
            issues.append(f"no-{key}-declaration")
    return row


def registered(paths):
    """Allow separate internal and public registries without writing either."""
    names = set()
    for path in paths:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
        if not isinstance(data.get("app"), dict) or not data["app"]:
            raise ValueError(f"{path}: missing app tables")
        errors = validate(data)
        if errors:
            raise ValueError(f"{path}: {errors[0]}")
        names.update(data["app"])
    return names


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--github", action="store_true", help="use gh to read visible getnodalia repos")
    cli.add_argument("--check", action="store_true", help="return 1 on any finding, including empty repos")
    cli.add_argument("--registry", type=Path, action="append", help="compare against a quality registry (repeatable)")
    cli.add_argument("repos", nargs="*", type=Path, help="local checkout directories")
    opt = cli.parse_args(args)
    if opt.github == bool(opt.repos):
        cli.error("choose either --github or one or more local checkouts")
    try:
        repos = github() if opt.github else local(opt.repos)
        rows = [audit(name, files) for name, files in sorted(repos.items())]
        if opt.registry:
            names = registered(opt.registry)
            for row in rows:
                if repos[row["repo"]] is not None and row["repo"] not in names:
                    row["issues"].append("missing-quality-entry")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as error:
        print(f"Inventory incomplete: {error}", file=sys.stderr)
        return 2
    print(json.dumps(rows, indent=2))
    return int(opt.check and any(row["issues"] for row in rows))


if __name__ == "__main__":
    sys.exit(main())
