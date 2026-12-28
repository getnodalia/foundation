"""Contract tests for opt-in Foundation library snapshots."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts import direct_libs as dl

BASE = b"""# keep this line
[workspace.dependencies]
nodalia-xml = { path = "crates/xml" }
nodalia-i18n = { path = "crates/i18n" }
"""
ROOT = b'[workspace]\nmembers = ["xml"]\n[workspace.package]\nversion = "1.0.0"\n'
XML = b'[package]\nname = "nodalia-xml"\nversion.workspace = true\n'


class DirectTests(unittest.TestCase):
    def test_file_publication_preserves_other_workspace_pins(self):
        source = BASE + b'nodalia-atomic = { path = "crates/atomic" }\n'
        previous = dl.render(source, {"nodalia-i18n": "2" * 40})
        updated = dl.render(previous, {"nodalia-atomic": "3" * 40})
        self.assertEqual(previous.splitlines()[:-1], updated.splitlines()[:-1])
        self.assertIn(b'nodalia-atomic = { git = "', updated)
        dl.validate_target("nodalia-atomic", ROOT.replace(b"xml", b"atomic"), XML.replace(b"xml", b"atomic"))
        with self.assertRaises(ValueError):
            dl.render(updated, {"nodalia-atomic": "4" * 40})

    def test_format_readers_share_the_same_sheet_types(self):
        manifest = BASE + b'nodalia-sheet = { path = "crates/sheet" }\n'
        pins = {"nodalia-sheet": "f" * 40, "nodalia-xml": "1" * 40}
        rendered = dl.render(manifest, pins)
        self.assertIn(b'nodalia-sheet = { git = "', rendered)
        self.assertIn(b'nodalia-i18n = { path = "crates/i18n" }', rendered)
        for name, revision in pins.items():
            self.assertIn(f'rev = "{revision}", version = "=1.0.0"'.encode(), rendered)
            dl.validate_target(name, ROOT.replace(b'["xml"]', b'["xml", "sheet"]'),
                               XML.replace(b"nodalia-xml", name.encode()))

    def test_only_selected_paths_change(self):
        for newline in (b"\n", b"\r\n"):
            source = BASE.replace(b"\n", newline)
            output = dl.render(source, {"nodalia-xml": "1" * 40})
            self.assertEqual(source.splitlines(True)[:2], output.splitlines(True)[:2])
            self.assertEqual(source.splitlines(True)[3:], output.splitlines(True)[3:])
            self.assertIn(b'version = "=1.0.0"', output)
            self.assertEqual(source.count(newline), output.count(newline))

    def test_rejects_bad_pins_and_unrelated_packages(self):
        for pins in ({}, {"nodalia-xml": "next"}, {"nodalia-pdf": "a" * 40},
                     {"nodalia-fonts-build": "a" * 40}):
            with self.assertRaises(ValueError):
                dl.render(BASE, pins)

    def test_does_not_drop_features_or_rewrite_a_second_table(self):
        for data in (BASE.replace(b'"crates/xml"', b'"crates/xml", optional = true'),
                     BASE + b'[dependencies]\nnodalia-xml = { path = "crates/xml" }\n'):
            with self.assertRaises(ValueError):
                dl.render(data, {"nodalia-xml": "2" * 40})

    def test_rejects_wrong_target(self):
        for root, xml in ((ROOT.replace(b"1.0.0", b"0.1.0"), XML),
                          (ROOT, XML.replace(b"xml", b"i18n"))):
            with self.assertRaises(ValueError):
                dl.validate_target("nodalia-xml", root, xml)

    def test_catalog_rejects_directory_and_file_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "data"
            data.mkdir()
            (data / "direct-libraries.json").write_text("[{}]")
            status = root / "status"
            status.symlink_to(data, target_is_directory=True)
            with self.assertRaises(ValueError):
                dl.catalog(root)
            status.unlink()
            status.mkdir()
            (status / "direct-libraries.json").symlink_to(data / "direct-libraries.json")
            with self.assertRaises(ValueError):
                dl.catalog(root)

    def test_sheet_snapshots_extend_their_own_reader_and_share_one_type_source(self):
        readers = {(row["app"], row["commit"]) for row in dl.catalog(dl.ROOT)}
        sheets = dl.catalog(dl.ROOT, sheet=True)
        self.assertTrue({"celdas", "letra", "lamina"} <= {row["app"] for row in sheets})
        outputs = set()
        targets = set()
        for row in sheets:
            with self.subTest(app=row["app"]):
                source = dl.revision(row["source"])
                self.assertIn((row["app"], source), readers)
                self.assertEqual(set(row["pins"]), {"nodalia-sheet"})
                targets.add(dl.revision(row["pins"]["nodalia-sheet"]))
                commit = dl.revision(row["commit"])
                self.assertNotEqual(commit, source)
                self.assertNotIn(commit, outputs)
                outputs.add(commit)
        self.assertEqual(len(targets), 1)
        self.assertTrue(targets.isdisjoint(outputs))

    def test_tracked_catalog_contains_only_pinned_snapshots(self):
        rows = dl.catalog(dl.ROOT)
        outputs = set()
        consumers = set()
        for row in rows:
            with self.subTest(app=row.get("app"), source=row.get("source")):
                self.assertEqual(set(row), {"app", "source", "pins", "commit"})
                self.assertRegex(row["app"], r"^[a-z0-9][a-z0-9-]*\Z")
                source = dl.revision(row["source"])
                commit = dl.revision(row["commit"])
                self.assertNotEqual(source, commit)
                self.assertNotIn(commit, outputs)
                outputs.add(commit)
                key = (row["app"], source)
                self.assertNotIn(key, consumers)
                consumers.add(key)
                self.assertIsInstance(row["pins"], dict)
                self.assertTrue(row["pins"])
                self.assertLessEqual(row["pins"].keys(), dl.NAMES)
                for pin in row["pins"].values():
                    self.assertNotEqual(dl.revision(pin), commit)

    def test_input_ids_are_full_revisions_only(self):
        for value in (None, "", "HEAD", "--help", "a" * 40 + "\n", "../other"):
            with self.assertRaises(ValueError):
                dl.revision(value)

    def test_snapshot_chain_preserves_tree_index_and_working_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            def git(*args):
                return dl.git(repo, *args).decode().strip()
            git("init", "-q")
            git("config", "user.email", "test@example.org")
            git("config", "user.name", "Test")
            (repo / "Cargo.toml").write_bytes(BASE)
            (repo / "NOTICE").write_text("credits")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            (repo / "crates/xml").mkdir(parents=True)
            (repo / "crates/Cargo.toml").write_bytes(ROOT)
            (repo / "crates/xml/Cargo.toml").write_bytes(XML)
            git("add", ".")
            git("commit", "-qm", "target")
            pins = {"nodalia-xml": git("rev-parse", "HEAD")}
            (repo / "NOTICE").write_text("staged")
            git("add", "NOTICE")
            (repo / "NOTICE").write_text("unstaged")
            first = dl.snapshot(repo, base, pins)
            second = dl.snapshot(repo, base, pins, first)
            self.assertEqual(dl.snapshot(repo, base, pins, first, second), second)
            (repo / "status").mkdir()
            catalog = repo / "status/direct-libraries.json"
            rows = [dict(source=base, pins=pins, commit=c) for c in (first, second)]
            catalog.write_text(json.dumps(rows))
            self.assertEqual(dl.verify_catalog(repo, dl.catalog(repo)), second)
            with self.assertRaises(ValueError):
                dl.generate_last(repo, rows)
            rows[-1]["commit"] = None
            rows[-1]["commit"] = dl.generate_last(repo, rows)
            self.assertEqual(dl.verify_catalog(repo, rows), rows[-1]["commit"])
            catalog.write_text(json.dumps(rows[::-1]))
            with self.assertRaises(ValueError):
                dl.verify_catalog(repo, dl.catalog(repo))
            self.assertEqual(git("show", second + ":NOTICE"), "credits")
            self.assertEqual(git("show", ":NOTICE"), "staged")
            self.assertEqual((repo / "NOTICE").read_text(), "unstaged")
            self.assertEqual(git("rev-parse", "HEAD"), pins["nodalia-xml"])
            with self.assertRaises(ValueError):
                dl.snapshot(repo, base, pins, verify=second)
            bad = git("commit-tree", "HEAD^{tree}", "-p", base, "-m", "unrelated changes")
            with self.assertRaises(ValueError):
                dl.snapshot(repo, base, pins, verify=bad)
