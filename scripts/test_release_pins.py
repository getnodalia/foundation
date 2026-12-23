import contextlib
import io
import pathlib
import tempfile
import unittest

from scripts.release_pins import PATH, inspect_caller, main, patch

OLD, NEW = "a" * 40, "b" * 40
PREFIX = "    uses: getnodalia/foundation/.github/workflows/release-"
CALLER = (f"  tag:\n{PREFIX}tag.yml@{OLD} # old\n"
          f"  publish:\n{PREFIX}publish.yml@{OLD}\n"
          "    with:\n      require-assets: false\n")


class ReleasePins(unittest.TestCase):
    def test_patch_only_touches_both_calls(self):
        diff = patch(CALLER, OLD, NEW, "app")
        self.assertEqual(diff.count(NEW), 2)
        self.assertEqual(len([s for s in diff.splitlines() if s.startswith("+ ")]), 2)
        self.assertNotIn("-      require-assets", diff)
        self.assertIn("+++ b/app/" + PATH, diff)

    def test_fails_closed(self):
        for text in (CALLER * 2, CALLER.replace(OLD, NEW, 1), CALLER.replace(OLD, "main"),
                     CALLER.replace("publish.yml", "other.yml"), CALLER.replace("    uses:", "    # uses:")):
            with self.assertRaises(ValueError):
                inspect_caller(text)
        for old, new in [(NEW, OLD), (OLD, "main"), (OLD, OLD)]:
            with self.assertRaises(ValueError):
                patch(CALLER, old, new, "app")

    def test_no_partial_output_or_file_edits_on_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = pathlib.Path(tmp) / "app" / PATH
            p.parent.mkdir(parents=True)
            p.write_text(CALLER)
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                code = main(["--from-sha", OLD, "--to-sha", NEW, tmp + "/app", tmp + "/missing"])
            self.assertEqual(code, 1)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(p.read_text(), CALLER)
