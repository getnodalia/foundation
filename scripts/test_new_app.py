from contextlib import chdir
import tempfile
import tomllib
import unittest
from pathlib import Path

from scripts import new_app


class StarterTests(unittest.TestCase):
    def test_profiles(self):
        for documents in (False, True):
            with self.subTest(documents=documents), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "mapa-local"
                with chdir(tmp):
                    new_app.create(root.name, documents)

                def manifest(member):
                    return tomllib.loads((root / member / "Cargo.toml").read_text(encoding="utf-8"))

                workspace = manifest(".")["workspace"]
                dependencies = workspace["dependencies"]
                core = manifest("crates/core")
                self.assertEqual(dependencies["app-core"]["package"], core["package"]["name"])
                self.assertEqual(manifest("apps/cli")["dependencies"], {"app-core": {"workspace": True}})
                expected = {"nodalia-codepage", "nodalia-docpath"} if documents else set()
                self.assertEqual(set(core.get("dependencies", {})), expected)
                self.assertEqual(set(dependencies), expected | {"app-core"})
                for name in expected:
                    self.assertRegex(dependencies[name]["rev"], "^[a-f0-9]{40}$")
                    self.assertEqual(dependencies[name]["version"], "=1.0.0")
                cli_test = (root / "apps/cli/tests/cli.rs").read_text(encoding="utf-8")
                self.assertIn("CARGO_BIN_EXE_mapa-local", cli_test)
                self.assertTrue((root / "crates/core/src/lib.rs").is_file())
                self.assertTrue((root / "apps/cli/src/main.rs").is_file())

    def test_rejects_invalid_names(self):
        for name in ("", "aux", "lpt1", "3rd", "a--b", "a/b", 'a"b', "é", "a" * 49):
            with self.subTest(name=name), self.assertRaises(ValueError):
                new_app.project(name, False)

    def test_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "mapa"
            root.mkdir()
            marker = root / "Cargo.toml"
            marker.write_bytes(b"keep")
            with chdir(tmp), self.assertRaises(FileExistsError):
                new_app.create(root.name, True)
            self.assertEqual(list(root.iterdir()), [marker])
            self.assertEqual(marker.read_bytes(), b"keep")

    def test_only_accepts_a_direct_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            sandbox = Path(tmp) / "projects"
            sandbox.mkdir()
            with chdir(sandbox):
                for invalid in ("../outside", "./nested", "a/b", r"a\b", str(sandbox / "absolute")):
                    with self.subTest(name=invalid), self.assertRaises(ValueError):
                        new_app.create(invalid)
            self.assertEqual(list(sandbox.iterdir()), [])
            self.assertFalse((Path(tmp) / "outside").exists())
