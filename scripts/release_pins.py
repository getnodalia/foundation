"""Audit reusable release pins, or emit a reviewable patch for an explicit cohort.

Run from the directory containing the app checkouts:
  python3 foundation/scripts/release_pins.py brujula celdas
  python3 foundation/scripts/release_pins.py --from-sha OLD --to-sha REVIEWED brujula > rollout.diff

Use full commits. This never edits a checkout, fetches code, tags or publishes.
Check the target workflow inputs and outputs first. Pilot one app, review the
diff, then apply with git apply -p2 inside the app and submit through its CI.
"""
import argparse
import difflib
import pathlib
import re
import sys

SHA = re.compile(r"[0-9a-f]{40}")
PATH = ".github/workflows/release-auto.yml"
CALL = re.compile(
    r"^    uses:[ \t]+getnodalia/foundation/\.github/workflows/"
    r"release-(tag|publish)\.yml@([0-9a-f]{40})[ \t]*(?:#.*)?$", re.MULTILINE
)


def inspect_caller(text):
    calls = list(CALL.finditer(text))
    if sorted(m[1] for m in calls) != ["publish", "tag"]:
        raise ValueError("expected exactly one pinned tag and publish job (standard indentation)")
    if calls[0][2] != calls[1][2]:
        raise ValueError("mixed revisions, review manually")
    return calls[0][2]


def patch(text, old, target, name):
    if not SHA.fullmatch(old) or not SHA.fullmatch(target) or old == target:
        raise ValueError("need two distinct full lowercase commit SHAs")
    if inspect_caller(text) != old:
        raise ValueError("unexpected source revision")
    if not text.endswith("\n") or "\r" in text:
        raise ValueError("expected LF with final newline")
    updated = CALL.sub(lambda m: m[0].split("@")[0] + "@" + target + " # foundation " + target[:12], text)
    if inspect_caller(updated) != target:
        raise ValueError("post-check failed")
    return "".join(difflib.unified_diff(text.splitlines(True), updated.splitlines(True),
                                        f"a/{name}/{PATH}", f"b/{name}/{PATH}"))


def main(args=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("repos", nargs="+", type=pathlib.Path)
    cli.add_argument("--from-sha")
    cli.add_argument("--to-sha")
    opt = cli.parse_args(args)
    if (opt.from_sha is None) != (opt.to_sha is None):
        cli.error("--from-sha and --to-sha go together")
    results = []
    seen = set()
    for repo in opt.repos:
        try:
            name = repo.resolve().name
            if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", name) or name in seen:
                raise ValueError("invalid or duplicate repository name")
            seen.add(name)
            content = (repo / PATH).read_bytes().decode("utf-8")
            if opt.to_sha is None:
                results.append(f"{name}\t{inspect_caller(content)}\n")
            else:
                results.append(patch(content, opt.from_sha, opt.to_sha, name))
        except (ValueError, OSError) as exc:
            print(f"{repo}: {exc}", file=sys.stderr)
            return 1
    sys.stdout.writelines(results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
