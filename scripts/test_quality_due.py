import datetime
import pathlib
import sys
import tomllib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import quality_due as q

REG = pathlib.Path(__file__).resolve().parent.parent / "status" / "quality" / "registry.toml"


def reg(text):
    return tomllib.loads(text)


class DueTests(unittest.TestCase):
    today = datetime.date(2026, 12, 10)

    def test_shipped_registry_is_valid(self):
        self.assertEqual(q.validate(tomllib.loads(REG.read_text(encoding="utf-8"))), [])

    def test_date_reached_is_due(self):
        r = reg('[app.a]\nreal_files = "not applicable: test"\nnext_review = "2026-12-10"\n[app.b]\nreal_files = "not applicable: test"\nnext_review = "2026-12-11"\n')
        rows, _ = q.due(r, self.today)
        self.assertEqual([n for n, _, _ in rows], ["a"])

    def test_iteration_cap_and_open_p0_force_review(self):
        r = reg('[policy]\nmax_iterations_without_audit = 5\n[app.a]\nreal_files = "not applicable: test"\nnext_review = "2030-01-01"\niterations_since_audit = 5\n'
                '[app.b]\nreal_files = "not applicable: test"\nnext_review = "2030-01-01"\nopen_p0 = 1\n[app.c]\nreal_files = "not applicable: test"\nnext_review = "2030-01-01"\niterations_since_audit = 4\n')
        rows, _ = q.due(r, self.today)
        self.assertEqual([n for n, _, _ in rows], ["a", "b"])

    def test_cross_app_cycles(self):
        r = reg('[policy]\nlast_cross_app_audit = "2026-10-01"\nlast_deep_audit = ""\n')
        _, cross = q.due(r, self.today)
        self.assertEqual([c[0] for c in cross], ["level 3 cross-app audit", "level 4 deep audit"])

    def test_validate_rejects_bad_data(self):
        r = reg('[app.a]\nnext_review = "soon"\nscore = 9\nopen_p1 = -1\n')
        errors = "\n".join(q.validate(r))
        self.assertIn("unknown field score", errors)
        self.assertIn("not an ISO date", errors)
        self.assertIn("non-negative", errors)

    def test_real_files_are_asked_for_until_tried_and_again_later(self):
        far = 'next_review = "2030-01-01"\n'
        r = reg('[policy]\nreal_files_every_days = 92\n'
                f'[app.never]\nreal_files = "no command line yet"\n{far}'
                f'[app.fresh]\nreal_files_on = "2026-12-01"\n{far}'
                f'[app.old]\nreal_files_on = "2026-09-01"\n{far}'
                f'[app.server]\nreal_files = "not applicable: opens no files"\n{far}')
        self.assertEqual(q.validate(r), [])
        rows, _ = q.due(r, self.today)
        self.assertEqual([n for n, _, _ in rows], ["never", "old"])

    def test_an_app_that_says_nothing_about_real_files_is_an_error(self):
        errors = q.validate(reg('[app.a]\nnext_review = "2030-01-01"\n'))
        self.assertTrue(any("real_files" in e for e in errors))

    def test_missing_next_review_is_an_error(self):
        self.assertTrue(any("next_review is required" in e for e in q.validate(reg("[app.a]\nsuite = 'x'\n"))))


if __name__ == "__main__":
    unittest.main()
