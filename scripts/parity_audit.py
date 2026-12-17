#!/usr/bin/env python3
"""Read-only report of each app's matrix freshness, version, release and open PRs.

Usage: parity_audit.py [--repos a,b,c] [--owner getnodalia]   (needs an authenticated `gh`)

For each repository it prints one Markdown row: default branch, matrix files found, the date on
the first dated line in the head of each matrix (`Reviewed`/`Last reviewed`/`Revision ... date`),
latest published release and its date, and the number of open pull requests. It only reads facts;
whether a matrix is stale is a judgement the caller makes (a matrix is stale when its review date
is older than the latest release). Nothing is written to any repository.
"""
import argparse
import json
import re
import subprocess
import urllib.parse

MATRICES = ("docs/target-app-parity.md", "docs/parity.md", "docs/PARITY.md",
            "docs/industrial-parity.md", "docs/parity-matrix.md")
REVISION = re.compile(r"(?:revisi[oó]n|revision|matrix version|version)\b[^\n]{0,40}?(20\d\d-\d\d-\d\d)", re.I)
REVIEWED = re.compile(r"(?:last )?reviewed:?\**\s*(20\d\d-\d\d-\d\d)", re.I)
DEFAULT = ("letra,celdas,lamina,papel,lienzo,pluma,luz,toma,pulso,pliego,anima,trama,vortia,torno,"
           "forja,abaco,circuito,agora,hito,codigo,orbe,lumbre,guardian")


NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
API_PATH = re.compile(r"repos/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+(/[A-Za-z0-9._/?&=-]*)?")


def gh(path, raw=False):
    if not API_PATH.fullmatch(path) or ".." in path:
        raise ValueError(f"refusing unexpected API path: {path!r}")
    cmd = ["gh", "api", path] + (["-H", "Accept: application/vnd.github.raw"] if raw else [])
    done = subprocess.run(cmd, capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


def review_date(text):
    head = "\n".join(text.splitlines()[:14])
    found = REVIEWED.search(head) or REVISION.search(head)
    return found.group(1) if found else "undated"


def count_open_prs(owner, repo):
    total = 0
    for page in range(1, 51):
        data = gh(f"repos/{owner}/{repo}/pulls?state=open&per_page=100&page={page}")
        if data is None:
            return "?"
        count = len(json.loads(data))
        total += count
        if count < 100:
            return total
    return f">{total}"


def row(owner, repo):
    info = gh(f"repos/{owner}/{repo}")
    if info is None:
        return f"| {repo} | no access | | | | |"
    branch = json.loads(info)["default_branch"]
    ref = urllib.parse.quote(branch, safe="")
    mats = []
    for path in MATRICES:
        text = gh(f"repos/{owner}/{repo}/contents/{path}?ref={ref}", raw=True)
        if text is not None:
            mats.append(f"`{path.split('/')[-1]}` {review_date(text)}")
    rel = gh(f"repos/{owner}/{repo}/releases/latest")
    release = "none"
    if rel:
        data = json.loads(rel)
        release = f"{data['tag_name']} ({data['published_at'][:10]})"
    open_prs = count_open_prs(owner, repo)
    return f"| {repo} | {branch} | {'; '.join(mats) or 'none found'} | {release} | {open_prs} |"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repos", default=DEFAULT)
    ap.add_argument("--owner", default="getnodalia")
    args = ap.parse_args()
    print("| Repo | Branch | Matrix files (review date) | Latest release | Open PRs |")
    print("|---|---|---|---|---|")
    if not NAME.fullmatch(args.owner):
        raise SystemExit(f"invalid owner: {args.owner!r}")
    for repo in filter(None, (r.strip() for r in args.repos.split(","))):
        if not NAME.fullmatch(repo):
            raise SystemExit(f"invalid repository name: {repo!r}")
        print(row(args.owner, repo))


if __name__ == "__main__":
    main()
