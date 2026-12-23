import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from scripts.workflow_inventory import audit, events, inventory, main


def page(nodes, total=2, more=False):
    return {"data": {"organization": {"repositories": {
        "totalCount": total, "nodes": nodes, "pageInfo": {"hasNextPage": more},
    }}}}


EMPTY = {"name": "new", "isEmpty": True}
BARE = {"name": "app", "isEmpty": False, "workflows": None}


class WorkflowInventory(unittest.TestCase):
    def test_pagination_and_missing_workflows(self):
        repos = inventory([page([EMPTY], more=True), page([BARE])])
        self.assertEqual(repos, {"new": None, "app": {}})
        self.assertEqual(audit("new", None)["issues"], ["empty-repository"])
        self.assertEqual(audit("app", {})["issues"], ["no-workflows"])

    def test_unavailable_is_not_clean(self):
        blob = {"name": "ci.yml", "type": "blob", "object": {"text": "on: push", "isTruncated": True}}
        broken = dict(BARE, workflows={"entries": [blob]})
        for pages in ([], [page([EMPTY])], [page([EMPTY, BARE], more=True)],
                      [page([EMPTY, EMPTY])], [page([EMPTY, broken])], [{"errors": [{}]}]):
            with self.assertRaises(ValueError):
                inventory(pages)

    def test_events_ignore_comments_nested_keys_and_job_text(self):
        source = """on:
  # push:
  pull_request_target:
  workflow_dispatch:
    inputs:
      pull_request:
jobs:
  push:
"""
        self.assertEqual(events(source), {"pull_request_target", "workflow_dispatch"})
        self.assertEqual(events("'on': [push, pull_request]"), {"push", "pull_request"})
        self.assertEqual(events("on: pull_request"), {"pull_request"})

    def test_checks_local_and_remote_references(self):
        text = """on: [pull_request, push]
jobs:
  test:
    uses: ./.github/workflows/missing.yml
  build:
    steps:
      - uses: actions/checkout@main
      - uses: ./actions/local
      - uses: storytold/demo@main
"""
        self.assertEqual(audit("app", {"ci.yml": text})["issues"], [
            "ci.yml:4: missing local workflow", "ci.yml:7: unpinned reference",
            "ci.yml:9: upstream pipeline dependency",
        ])

    def test_release_pair_only_for_standard_callers(self):
        base = "on: [pull_request, push]\n"
        prefix = "    uses: getnodalia/foundation/.github/workflows/release-"
        tag = prefix + "tag.yml@" + "a" * 40 + "\n"
        publish = prefix + "publish.yml@" + "a" * 40 + "\n"
        def report(body):
            return audit("app", {"release-auto.yml": base + body})
        self.assertFalse(report("jobs: {}")["issues"])
        self.assertTrue(report(tag)["issues"])
        self.assertTrue(report(tag + publish.replace("a" * 40, "b" * 40))["issues"])
        self.assertEqual(report(tag + publish)["release_revision"], "a" * 40)

    def test_local_and_remote_agree_and_check_is_opt_in(self):
        text = "on: push\n"
        blob = {"name": "ci.yml", "type": "blob", "object": {"text": text, "isTruncated": False}}
        remote = inventory([page([dict(BARE, workflows={"entries": [blob]})], total=1)])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            folder = root / ".github/workflows"
            folder.mkdir(parents=True)
            (folder / "ci.yml").write_text(text)
            for args, expected in [([], 0), (["--check"], 1)]:
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(main([*args, str(root)]), expected)
                self.assertEqual(json.loads(output.getvalue()), [audit("app", remote["app"])])

    def test_public_and_internal_registry_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            folder = root / ".github/workflows"
            folder.mkdir(parents=True)
            (folder / "ci.yml").write_text("on: [pull_request, push]\n")
            public = Path(tmp) / "public.toml"
            internal = Path(tmp) / "internal.toml"
            fields = 'next_review = "2027-01-01"\nreal_files = "pending"\n'
            public.write_text("[app.other]\n" + fields)
            internal.write_text("[app.app]\n" + fields)
            args = ["--check", str(root), "--registry", str(public)]
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(args), 1)
            self.assertEqual(json.loads(out.getvalue())[0]["issues"], ["missing-quality-entry"])
            args.extend(["--registry", str(internal)])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)
            internal.write_text("[app.app]\n")
            with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 2)
                self.assertEqual(out.getvalue(), "")
