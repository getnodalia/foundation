"""The measure must not move when code is only renamed or reformatted, and the check must catch
inherited code coming back."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import provenance  # noqa: E402


SIZE = 20
UPSTREAM = """
/// Adds up the visible rows.
pub fn visible_height(rows: &[Row], filter: &Filter) -> f32 {
    let mut total = 0.0;
    for row in rows.iter().filter(|row| filter.matches(row)) {
        total += row.height.max(MIN_ROW) + row.spacing;
    }
    if total > MAX_HEIGHT { MAX_HEIGHT } else { total }
}
"""
RENAMED_AND_REFORMATTED = """
// Entirely different words here.
pub fn alto_total(
    filas: &[Fila],
    criterio: &Criterio,
) -> f32 {
    let mut suma = 0.0;
    for fila in filas
        .iter()
        .filter(|fila| criterio.acepta(fila))
    {
        suma += fila.alto.max(MINIMO) + fila.hueco;
    }
    if suma > MAXIMO {
        MAXIMO
    } else {
        suma
    }
}
"""
INDEPENDENT = """
pub struct Ledger { entries: Vec<(u64, i64)>, closed: bool }

impl Ledger {
    pub fn post(&mut self, when: u64, cents: i64) -> Result<(), &'static str> {
        match (self.closed, cents) {
            (true, _) => Err("closed"),
            (_, 0) => Err("empty"),
            _ => Ok(self.entries.push((when, cents))),
        }
    }
}
"""


def measured(head: dict[str, str], base: dict[str, str]) -> dict:
    with tempfile.TemporaryDirectory() as scratch:
        for name, text in base.items():
            path = Path(scratch, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return provenance.measure(list(head.items()), [Path(scratch)], SIZE)


class Measure(unittest.TestCase):
    def share(self, head: str, base: str = UPSTREAM) -> float:
        result = measured({"src/a.rs": head}, {"src/lib.rs": base})
        return provenance.percent(result["inherited"], result["tokens"])

    def test_identical_code_is_all_inherited(self):
        self.assertEqual(self.share(UPSTREAM), 100.0)

    def test_renaming_reformatting_and_new_comments_change_nothing(self):
        self.assertEqual(self.share(RENAMED_AND_REFORMATTED), 100.0)

    def test_code_written_separately_is_not_inherited(self):
        self.assertEqual(self.share(INDEPENDENT), 0.0)

    def test_moving_code_into_another_file_changes_nothing(self):
        result = measured({"crates/new/src/moved.rs": INDEPENDENT + UPSTREAM}, {"a.rs": UPSTREAM})
        only = measured({"a.rs": UPSTREAM}, {"a.rs": UPSTREAM})
        self.assertEqual(result["inherited"], only["inherited"])
        self.assertEqual(list(result["modules"]), ["crates/new"])

    def test_general_vendor_code_is_skipped_unless_included(self):
        self.assertFalse(provenance.is_source("vendor/hayro/src/lib.rs", [], []))
        self.assertTrue(provenance.is_source("vendor/craft-ui/src/lib.rs", ["vendor/craft-ui"], []))
        self.assertFalse(provenance.is_source("solidcore/crates/x/src/lib.rs", [], ["solidcore"]))
        self.assertFalse(provenance.is_source("README.md", [], []))


class Libraries(unittest.TestCase):
    def test_a_crate_is_sized_at_the_commit_it_is_locked_at(self):
        config = provenance.Config()
        source = "git+https://github.com/getnodalia/foundation?rev=1#" + "a" * 40
        packages = [
            {"name": "nodalia-gone", "source": source},
            {"name": "krilla", "source": source},
            {"name": "serde", "source": "registry+https://github.com/rust-lang/crates.io-index"},
        ]
        self.assertEqual(provenance.locked_revisions(config, packages), {"nodalia-gone": "a" * 40})
        with tempfile.TemporaryDirectory() as directory:
            crate = Path(directory, "crates", "gone")
            crate.mkdir(parents=True)
            (crate / "Cargo.toml").write_text('[package]\nname = "nodalia-gone"\n')
            (crate / "lib.rs").write_text("fn one() -> u8 { 1 }\n")
            apps = {"a": {"dependencies": ["nodalia-gone"], "revisions": {"nodalia-gone": "a" * 40}}}
            with mock.patch.object(provenance, "fetch_commit", return_value=Path(directory)) as fetch:
                rows = provenance.measure_libraries(config, apps, Path(directory))
        fetch.assert_called_once_with("getnodalia/foundation", "a" * 40, Path(directory))
        self.assertEqual([(r["name"], r["used_by"], r["tokens"] > 0) for r in rows], [("nodalia-gone", ["a"], True)])


class Own(unittest.TestCase):
    SOURCE = "git+https://github.com/getnodalia/foundation?rev=abc#abc"

    def config(self):
        config = provenance.Config.__new__(provenance.Config)
        config.libraries = {"libs": {"source": "getnodalia/foundation"}}
        config.engines = {}
        config.own = {"crates": ["nodalia-docpath"]}
        return config

    def locked(self, name: str, version: str) -> list[dict]:
        return [{"name": name, "version": version, "source": self.SOURCE}]

    def test_a_crate_written_again_is_not_counted_whole(self):
        packages = self.locked("nodalia-docpath", "1.0.0")
        self.assertEqual(provenance.inherited_dependencies(self.config(), packages), set())
        self.assertEqual(provenance.own_dependencies(self.config(), packages), {"nodalia-docpath": "abc"})

    def test_the_old_crate_of_the_same_name_still_counts(self):
        packages = self.locked("nodalia-docpath", "0.1.0")
        self.assertEqual(provenance.inherited_dependencies(self.config(), packages), {"nodalia-docpath"})
        self.assertEqual(provenance.own_dependencies(self.config(), packages), {})

    def test_a_version_number_alone_does_not_make_a_crate_own(self):
        packages = self.locked("nodalia-xml", "1.0.0")
        self.assertEqual(provenance.inherited_dependencies(self.config(), packages), {"nodalia-xml"})

    def test_what_an_own_crate_still_copies_is_counted(self):
        config = self.config()
        config.size, config.own["refs"] = SIZE, []
        with tempfile.TemporaryDirectory() as scratch:
            crate, old = Path(scratch, "tree", "crates", "docpath"), Path(scratch, "old")
            (crate / "src").mkdir(parents=True)
            old.mkdir()
            (crate / "Cargo.toml").write_text('[package]\nname = "nodalia-docpath"\n', encoding="utf-8")
            (crate / "src" / "lib.rs").write_text(RENAMED_AND_REFORMATTED, encoding="utf-8")
            (old / "lib.rs").write_text(UPSTREAM, encoding="utf-8")
            apps = {"forja": {"own": {"nodalia-docpath": "abc"}}}
            with mock.patch.object(config, "reference_trees", return_value=[old]), \
                    mock.patch.object(provenance, "fetch_commit", return_value=Path(scratch, "tree")):
                [row] = provenance.measure_own_crates(config, apps, Path(scratch))
        self.assertEqual(row["inherited"], row["tokens"])
        self.assertEqual(row["used_by"], ["forja"])


class Consumers(unittest.TestCase):
    def package(self, version="1.0.0", repo="foundation", digit="a", dependencies=()):
        rev = digit * 40
        return {
            "name": "nodalia-xml", "version": version,
            "source": f"git+https://github.com/getnodalia/{repo}?rev={rev}#{rev}",
            "dependencies": list(dependencies),
        }

    def row(self, *packages):
        rows = provenance.consumer_rows(provenance.Config(), list(packages))
        self.assertEqual(len(rows), 1)
        return rows[0]

    def test_only_one_row_for_the_reexport_and_the_real_crate(self):
        bridge = self.package("0.1.0", "nodalia-design", "b", ["nodalia-xml 1.0.0"])
        old = {"name": "svg", "dependencies": ["nodalia-xml 0.1.0"]}
        new = {"name": "doc", "dependencies": ["nodalia-xml 1.0.0"]}
        row = self.row(bridge, new, self.package(), old)
        self.assertEqual(row, {
            "name": "nodalia-xml", "state": "via-compat",
            "old_callers": ["svg"], "pins": ["a" * 40],
        })

    def test_multiple_implementations_are_visible(self):
        self.assertEqual(self.row(self.package(), self.package("0.1.0"))["state"], "mixed")
        row = self.row(self.package(), self.package(digit="b"))
        self.assertEqual(row["state"], "mixed")
        self.assertEqual(row["pins"], ["a" * 40, "b" * 40])

    def test_split_sources_report_only_unambiguous_edges(self):
        a, b = self.package(), self.package(digit="b")
        def edge(p):
            return "nodalia-xml 1.0.0 (" + p["source"].partition("#")[0] + ")"
        archive = {"name": "archive", "dependencies": [edge(b)]}
        render = {"name": "render", "dependencies": [edge(a)]}
        invalid = {"name": "ambiguous", "dependencies": ["nodalia-xml", "nodalia-xml 1.0.0"]}
        row = self.row(b, a, render, archive, invalid, render)
        self.assertEqual(row["pin_callers"], {"a" * 40: ["render"], "b" * 40: ["archive"]})
        b["version"] = "1.1.0"
        row = self.row(a, b, invalid)
        self.assertEqual(row["pin_callers"], {"a" * 40: ["ambiguous"], "b" * 40: []})

    def test_split_check_is_opt_in_and_scoped_to_one_application(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp, "A.lock"), Path(tmp, "B.lock")
            for path, digit in [(a, "a"), (b, "b")]:
                source = self.package(digit=digit)["source"]
                path.write_text(f'[[package]]\nname = "nodalia-xml"\nversion = "1.0.0"\nsource = "{source}"\n', encoding="utf-8")
            args = ["consumers", "--fail-on-split", str(a), str(b)]
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(provenance.main(args), 0)
                a.write_text(a.read_text(encoding="utf-8") + b.read_text(encoding="utf-8"), encoding="utf-8")
                self.assertEqual(provenance.main(["consumers", str(a)]), 0)
                self.assertEqual(provenance.main(args), 1)
            self.assertIn("aaaaaaaaaaaa <- -", output.getvalue())

    def test_refuse_to_infer_provenance_from_the_name_or_major_version(self):
        for other in [self.package(repo="foundation-fork"), self.package(digit="z"),
                      dict(self.package(), source="registry+https://example.org"),
                      dict(self.package(), source=self.package()["source"][:-1] + "b")]:
            self.assertEqual(self.row(other)["state"], "unverified")
        wrong = self.package("0.1.0", "nodalia-design", dependencies=["nodalia-xml 2.0.0"])
        self.assertEqual(self.row(self.package(), wrong)["state"], "unverified")
        self.assertEqual(self.row(wrong)["state"], "unverified")

    def test_short_and_source_qualified_cargo_ids(self):
        first = self.package("0.1.0")
        second = self.package("0.1.0", digit="b")
        short = {"name": "image", "dependencies": ["nodalia-xml"]}
        self.assertEqual(self.row(first, short)["old_callers"], ["image"])
        source = second["source"].partition("#")[0]
        full = {"name": "audio", "dependencies": [f"nodalia-xml 0.1.0 ({source})"]}
        row = self.row(first, second, full)
        self.assertEqual((row["state"], row["old_callers"]), ("legacy", ["audio"]))

    def test_cli_separates_apps_and_rejects_empty_or_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp, "A.lock"), Path(tmp, "B.lock")
            for path, version in [(a, "0.1.0"), (b, "1.0.0")]:
                source = self.package()["source"]
                path.write_text(f'[[package]]\nname = "nodalia-xml"\nversion = "{version}"\nsource = "{source}"\n', encoding="utf-8")
            output = io.StringIO()
            args = ["consumers", "--json", str(a), str(b)]
            with contextlib.redirect_stdout(output):
                self.assertEqual(provenance.main(args), 0)
            rows = json.loads(output.getvalue())
            self.assertEqual(rows[str(a)][0]["state"], "legacy")
            self.assertEqual(rows[str(b)][0]["state"], "foundation")
            with contextlib.redirect_stderr(io.StringIO()):
                b.write_text("", encoding="utf-8")
                self.assertEqual(provenance.main(args), 2)
                b.unlink()
                self.assertEqual(provenance.main(args), 2)


class Judge(unittest.TestCase):
    def test_chance_matches_are_allowed_and_copies_are_not(self):
        self.assertTrue(provenance.judge(added=-500, growth=0, allowance=150, share=0.02))
        self.assertTrue(provenance.judge(added=120, growth=100, allowance=150, share=0.02))
        self.assertTrue(provenance.judge(added=400, growth=30_000, allowance=150, share=0.02))
        self.assertFalse(provenance.judge(added=400, growth=500, allowance=150, share=0.02))


class Check(unittest.TestCase):
    """The CI check over a real two-commit repository."""

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name, "repo")
        self.base = Path(scratch.name, "base")
        for directory in (self.repo, self.base):
            (directory / "src").mkdir(parents=True)
        (self.base / "src/lib.rs").write_text(UPSTREAM * 4, encoding="utf-8")
        self.git("init", "--quiet")
        self.commit({"src/lib.rs": UPSTREAM * 4})

    def git(self, *args: str):
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True, env=env)

    def commit(self, files: dict[str, str]):
        for name, text in files.items():
            (self.repo / name).write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", "c")

    def check(self) -> tuple[int, str]:
        config = provenance.Config()
        config.size = SIZE
        config.apps = {"demo": {"repo": "x/y", "base": "0"}}
        out = io.StringIO()
        with (
            mock.patch.object(provenance, "Config", return_value=config),
            mock.patch.object(provenance, "app_references", return_value=[self.base]),
            mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": ""}),
            contextlib.redirect_stdout(out),
        ):
            code = provenance.main(
                ["check", "--app", "demo", "--repo", str(self.repo), "--cache", str(self.base), "--allowance", "30"]
            )
        return code, out.getvalue()

    def test_adding_own_code_passes(self):
        self.commit({"src/ledger.rs": INDEPENDENT})
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_copying_inherited_code_fails_even_renamed(self):
        self.commit({"src/again.rs": RENAMED_AND_REFORMATTED * 3})
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("src/again.rs", out)

    def test_replacing_inherited_code_passes_and_the_share_drops(self):
        self.commit({"src/lib.rs": INDEPENDENT})
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("Before this change **100.00 %**, after it **0.00 %**", out)


class Configuration(unittest.TestCase):
    def test_document_readers_keep_legacy_versions_in_the_inherited_set(self):
        config = provenance.Config()
        rev = "a" * 40
        source = f"git+https://github.com/getnodalia/foundation?rev={rev}#{rev}"
        for name in ("nodalia-atomic", "nodalia-deflate", "nodalia-gzip", "nodalia-inflate", "nodalia-pluma-format", "nodalia-sheet", "nodalia-csv", "nodalia-zip", "nodalia-zlib"):
            current = {"name": name, "source": source, "version": "1.0.0"}
            legacy = {**current, "version": "0.1.0"}
            self.assertEqual(provenance.own_dependencies(config, [current]), {name: rev})
            self.assertEqual(provenance.inherited_dependencies(config, [current]), set())
            self.assertEqual(provenance.inherited_dependencies(config, [legacy, current]), {name})
        archive = {"name": "nodalia-zip", "source": source, "version": "0.1.0"}
        self.assertEqual(provenance.inherited_dependencies(config, [archive]), {"nodalia-zip"})


    def test_every_reference_an_app_names_exists(self):
        data = tomllib.loads(provenance.CONFIG.read_text(encoding="utf-8"))
        for name, app in data["apps"].items():
            for ref in app.get("refs", []):
                self.assertIn(ref, data["refs"], name)
        for name, part in {**data["libraries"], **data["engines"]}.items():
            self.assertIn(part["ref"], data["refs"], name)



class Fetch(unittest.TestCase):
    def test_a_branch_is_fetched_after_a_pinned_commit_of_the_same_repository(self):
        with tempfile.TemporaryDirectory() as scratch:
            cache = Path(scratch)
            (cache / "git" / "owner--app" / ("a" * 40)).mkdir(parents=True)
            sha = "b" * 40
            (cache / "trees" / "owner--app" / sha).mkdir(parents=True)
            with mock.patch.object(provenance, "run", return_value=sha) as run:
                provenance.fetch_commit("owner/app", "next", cache)
            self.assertEqual(run.call_args_list[0].args[:2], ("git", "init"))

    def test_lfs_filter_of_the_machine_is_not_run(self):
        # CI runners have git-lfs installed, and a reference tree may track files in LFS. The bare
        # mirror has no LFS objects, so running the filter would fail; the pointers are enough.
        with tempfile.TemporaryDirectory() as scratch:
            origin = Path(scratch, "origin", "o", "r")
            origin.mkdir(parents=True)
            git = ["git", "-C", str(origin), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
            (origin / ".gitattributes").write_text("*.png filter=lfs\n", encoding="utf-8")
            (origin / "a.png").write_text("pointer\n", encoding="utf-8")
            for command in (["init", "-q", "-b", "main"], ["add", "."], ["commit", "-qm", "x"]):
                # No machine configuration here either: an installed LFS would rewrite a.png on add.
                plain = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
                subprocess.run(git + command, check=True, env=plain)
            config = Path(scratch, "gitconfig")
            config.write_text(
                f'[url "{Path(scratch, "origin").as_uri()}/"]\n\tinsteadOf = https://github.com/\n'
                '[filter "lfs"]\n\tsmudge = false\n\tprocess = false\n\trequired = true\n',
                encoding="utf-8",
            )
            environment = {"GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
            with mock.patch.dict(os.environ, environment):
                tree = provenance.fetch_commit("o/r", "main", Path(scratch, "cache"))
            self.assertEqual((tree / "a.png").read_text(encoding="utf-8"), "pointer\n")


if __name__ == "__main__":
    unittest.main()
