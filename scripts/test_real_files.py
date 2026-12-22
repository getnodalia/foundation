import contextlib
import io
import json
import pathlib
import stat
import sys
import tempfile
import textwrap
import tomllib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import real_files as r

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAN = ROOT / "status" / "quality" / "real-files.toml"

# A stand-in for an app: what it does depends on what the file says.
APP = """
    import os, pathlib, sys, time
    verb, source = sys.argv[1], pathlib.Path(sys.argv[2])
    text = source.read_text(errors="replace")
    if verb == "show":
        if "abort" in text: os.abort()
        if "panic" in text: sys.exit("thread 'main' panicked at src/main.rs")
        if "hang" in text: time.sleep(60)
        if "bad" in text or "unopenable" in text and source.parent.name == "b": sys.exit("cannot read this file")
        print(text)
    else:
        pathlib.Path(sys.argv[3]).write_text(text.replace("fragile", ""))
"""
PLAN_TEXT = """
    [app.demo]
    [[app.demo.jobs]]
    files = ["*.txt"]
    content = ["show", "{in}"]
    save = ["save", "{in}", "{out}"]
    save_as = ".txt"
"""


class RunTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = pathlib.Path(folder.name)
        self.app = self.dir / "app"
        self.app.write_text(f"#!{sys.executable}\n" + textwrap.dedent(APP))
        self.app.chmod(self.app.stat().st_mode | stat.S_IXUSR)
        (self.dir / "plan.toml").write_text(textwrap.dedent(PLAN_TEXT))
        self.corpus = self.dir / "corpus"
        self.corpus.mkdir()

    def run_app(self, files, *more):
        for name, text in files.items():
            (self.corpus / f"{name}.txt").write_text(text)
        with contextlib.redirect_stdout(io.StringIO()):
            code = r.main(["--plan", str(self.dir / "plan.toml"), "--app", "demo", "--bin", str(self.app), "--corpus",
                           str(self.corpus), "--out", str(self.dir / "out"), "--timeout", "3", *more])
        return code, json.loads((self.dir / "out" / "report.json").read_text())["results"]

    def test_every_state_is_told_apart(self):
        code, results = self.run_app({"ok": "plain", "changed": "fragile", "refused": "bad", "unreadable": "unopenable",
                                      "crash": "abort", "panic": "panic", "timeout": "hang"}, "--jobs", "4")
        states = {x["file"].removesuffix(".txt"): x["state"] for x in results}
        self.assertEqual(states.pop("panic"), "crash")
        self.assertEqual(states, {name: name for name in states})
        self.assertEqual(code, 1)

    def test_changes_and_refusals_alone_do_not_fail_the_run_and_the_corpus_is_untouched(self):
        code, results = self.run_app({"a": "fragile", "b": "bad"})
        self.assertEqual(code, 0)
        self.assertIn("-fragile", next(x["detail"] for x in results if x["file"] == "a.txt"))
        self.assertEqual((self.corpus / "a.txt").read_text(), "fragile")

    def test_what_the_budget_leaves_out_is_not_a_pass(self):
        _, results = self.run_app({"a": "plain"}, "--budget", "0")
        self.assertEqual(results[0]["state"], "not run")

    def test_damaged_copies_are_repeatable_and_marked(self):
        _, first = self.run_app({"a": "plain " * 50}, "--damaged", "1")
        _, second = self.run_app({"a": "plain " * 50}, "--damaged", "1")
        self.assertEqual([x["damaged"] for x in first], [False, True])
        self.assertEqual(first[1]["sha256"], second[1]["sha256"])
        self.assertNotEqual(first[0]["sha256"], first[1]["sha256"])


class PieceTests(unittest.TestCase):
    def test_size_tiers(self):
        self.assertEqual([r.tier(n) for n in (0, 102399, 102400, 10485759, 10485760)],
                         ["small", "small", "medium", "medium", "large"])

    def test_every_kind_of_damage_changes_the_file(self):
        data = bytes(range(1, 256)) * 40
        for seed in range(30):
            self.assertNotEqual(r.damage(data, seed), data)

    def test_ignored_keys_and_rounding_do_not_count_as_a_change(self):
        job = {"ignore_keys": ["id", "media.name"], "unordered_keys": ["media"]}
        a = b'{"id": 1, "x": 0.1, "name": "n", "media": [{"name": "a", "w": 1}, {"name": "b", "w": 2}]}'
        b = b'{"id": 2, "x": 0.10000001, "name": "n", "media": [{"name": "c", "w": 2}, {"name": "d", "w": 1}]}'
        self.assertEqual(r.content(a, job), r.content(b, job))
        self.assertNotEqual(r.content(a, job), r.content(a.replace(b'"n"', b'"m"'), job))

    def test_a_sample_keeps_the_smallest_and_the_largest(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            for n in range(40):
                (root / f"{n:02}.txt").write_bytes(b"x" * (n + 1))
            sizes = [p.stat().st_size for p in r.pick(root, ["*.txt"], 10, 1)]
        self.assertEqual(len(sizes), 10)
        self.assertEqual((min(sizes), max(sizes)), (1, 40))

    def test_the_shipped_plan_is_complete(self):
        plan = tomllib.loads(PLAN.read_text(encoding="utf-8"))
        for name, source in plan["source"].items():
            self.assertEqual({"url", "pin", "licence", "files"}, set(source), name)
        known = {"files", "content", "content_as", "content_copy", "save", "save_as", "accept", "accept_copy", "compare",
                 "ignore_keys", "unordered_keys", "ignore_lines", "skip_bytes", "in_place"}
        for name, app in plan["app"].items():
            for job in app["jobs"]:
                self.assertLessEqual(set(job), known, name)
                self.assertTrue(any("{in}" in part for part in job["content"]), name)


if __name__ == "__main__":
    unittest.main()
