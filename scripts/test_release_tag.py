"""Runs the "Tag and draft the release" step of release-tag.yml against a fake `gh`."""
import os
import pathlib
import subprocess
import tempfile
import textwrap
import unittest

WORKFLOW = pathlib.Path(__file__).resolve().parent.parent / ".github" / "workflows" / "release-tag.yml"

# State is files in $FAKE: `tag` (its commit), `release` (exists), `create-fails` (how many creates
# still answer 500), `ghost` (a failing create makes the draft all the same), `down` (no answers).
FAKE_GH = r"""#!/bin/bash
echo "$*" >>"$FAKE/calls"
case "$1 $2" in
  "release view")
    if [ -e "$FAKE/down" ]; then echo "HTTP 503" >&2; exit 1; fi
    if [ -e "$FAKE/release" ]; then cat "$FAKE/release"; else echo "release not found" >&2; exit 1; fi ;;
  "release edit") cp "$FAKE/notes/v1.2.0.md" "$FAKE/release" ;;
  "release create")
    left=$(cat "$FAKE/create-fails" 2>/dev/null || echo 0)
    if [ "$left" -gt 0 ]; then
      echo $((left - 1)) >"$FAKE/create-fails"
      if [ -e "$FAKE/ghost" ]; then echo notes >"$FAKE/release"; fi
      echo "HTTP 500" >&2; exit 1
    fi
    echo notes >"$FAKE/release" ;;
  "api -X") echo "${8#sha=}" >"$FAKE/tag" ;;
  "api repos/o/r/git/ref/tags/v1.2.0") [ -e "$FAKE/tag" ] ;;
  "api repos/o/r/commits/v1.2.0") cat "$FAKE/tag" ;;
  *) echo "unexpected: $*" >&2; exit 9 ;;
esac
"""


def step_script():
    text = WORKFLOW.read_text(encoding="utf-8")
    body = text.split("- name: Tag and draft the release", 1)[1].split("        run: |\n", 1)[1]
    return textwrap.dedent(body)


class ReleaseTag(unittest.TestCase):
    def run_step(self, **state):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            for name, content in {"gh": FAKE_GH, "sleep": "#!/bin/bash\n"}.items():
                (root / name).write_text(content)
                (root / name).chmod(0o755)
            for name, content in state.items():
                (root / name.replace("_", "-")).write_text(content + "\n")
            (root / "notes").mkdir()
            (root / "notes" / "v1.2.0.md").write_text("notes\n")
            (root / "out").touch()
            env = {**os.environ, "PATH": f"{root}:{os.environ['PATH']}", "FAKE": tmp, "GITHUB_OUTPUT": str(root / "out"),
                   "GITHUB_STEP_SUMMARY": str(root / "summary"), "RUNNER_TEMP": tmp, "REPO": "o/r", "SHA": "aaa",
                   "NAME": "App", "TAG": "v1.2.0", "VERSION": "1.2.0", "PRERELEASE": "false", "NOTES_DIR": "notes",
                   "NOTES_CHECK": "", "NOTES_COMMAND": "", "RETAG_DRAFT": "false"}
            done = subprocess.run(["bash", "-c", step_script()], cwd=tmp, env=env, capture_output=True, text=True)
            calls = (root / "calls").read_text()
            self.calls = calls.splitlines()
            created = (root / "out").read_text().split()[-1] == "created=true"
            return done.returncode, created, calls.count("release create"), done.stdout + done.stderr

    def test_a_new_version_is_tagged_and_drafted(self):
        self.assertEqual(self.run_step()[:3], (0, True, 1))

    def test_a_passing_failure_is_tried_again(self):
        self.assertEqual(self.run_step(create_fails="2")[:3], (0, True, 3))

    def test_a_draft_made_by_a_failing_answer_is_not_made_twice(self):
        self.assertEqual(self.run_step(create_fails="1", ghost="")[:3], (0, True, 1))

    def test_a_lasting_failure_is_an_error(self):
        code, created, _, output = self.run_step(create_fails="9")
        self.assertEqual((code, created), (1, False), output)
        self.assertIn("Run this job again", output)

    def test_a_second_run_carries_on_from_the_tag(self):
        self.assertEqual(self.run_step(tag="aaa")[:3], (0, True, 1))

    def test_a_tag_on_another_commit_without_release_is_reported_and_left(self):
        code, created, creates, output = self.run_step(tag="bbb")
        self.assertEqual((code, created, creates), (0, False, 0), output)
        self.assertIn("::warning::v1.2.0 is tagged on bbb", output)

    def test_a_released_version_is_left_alone(self):
        self.assertEqual(self.run_step(tag="aaa", release="notes")[:3], (0, False, 0))

    def test_tagged_push_reads_release_once_even_when_notes_are_unchanged(self):
        for body, edits in [("notes", 0), ("older text", 1), ("", 1), ("release not found", 1)]:
            with self.subTest(body=body):
                self.assertEqual(self.run_step(tag="aaa", release=body)[:3], (0, False, 0))
                views = [c for c in self.calls if c.startswith("release view ")]
                self.assertEqual(len(views), 1)
                self.assertIn("--json body", views[0])
                self.assertEqual(sum(c.startswith("release edit ") for c in self.calls), edits)
                self.assertFalse(any(c.startswith("api -X") for c in self.calls))

    def test_outage_warns_without_publishing_or_editing(self):
        code, created, creates, output = self.run_step(tag="aaa", down="")
        self.assertEqual((code, created, creates), (0, False, 0))
        self.assertIn("::warning::", output)
        self.assertFalse(any(c.startswith(("api -X", "release edit")) for c in self.calls))

    def test_no_answer_is_not_taken_for_no_release(self):
        self.assertEqual(self.run_step(tag="aaa", down="")[:3], (0, False, 0))


if __name__ == "__main__":
    unittest.main()
