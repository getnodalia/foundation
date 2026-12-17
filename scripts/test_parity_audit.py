import unittest
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import parity_audit as pa


class ReviewDate(unittest.TestCase):
    def test_reviewed_wins_over_updated(self):
        text = "> **Last reviewed:** 2026-10-10 · **Last updated:** 2026-10-30"
        self.assertEqual(pa.review_date(text), "2026-10-10")

    def test_revision_line_falls_back_to_first_date(self):
        self.assertEqual(pa.review_date("Revisión 13 · 2026-12-10 · Vortia"), "2026-12-10")

    def test_unrelated_date_is_not_a_review_date(self):
        self.assertEqual(pa.review_date("Target: Lightroom 15.5 (2026-08-01)"), "undated")

    def test_undated(self):
        self.assertEqual(pa.review_date("# Title\n\nNo dates here."), "undated")

    def test_date_beyond_head_is_ignored(self):
        text = "\n".join(["x"] * 20 + ["Reviewed: 2026-01-01"])
        self.assertEqual(pa.review_date(text), "undated")


class Hostile(unittest.TestCase):
    def test_gh_refuses_option_like_or_foreign_paths(self):
        for bad in ("--hostname evil.example", "user", "repos/a/b c", "repos/-x/../../..;ls"):
            with self.assertRaises(ValueError):
                pa.gh(bad)


if __name__ == "__main__":
    unittest.main()
