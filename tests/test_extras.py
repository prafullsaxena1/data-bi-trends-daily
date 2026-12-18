import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import site, weekly  # noqa: E402


class ExtrasTest(unittest.TestCase):
    def test_sitemap_robots_post(self):
        rows = [dict(rank=i, title="T%d" % i, source="github", url="https://e.com/%d" % i, score=0.5) for i in (1, 2, 3, 4)]
        self.assertIn("<lastmod>2026-12-18</lastmod>", site.sitemap_xml("2026-12-18"))
        self.assertIn("Sitemap:", site.robots_txt())
        post = site.post_text(rows, "2026-12-18")
        self.assertIn("1. T1", post)
        self.assertNotIn("4. T4", post)
        self.assertLess(len(post), 1300)

    def test_weekly_summary_handles_missing_values(self):
        rows = [dict(date="2026-12-1%d" % i, gh_total_stars_all_repos=str(i), gh_forks="0", kaggle_votes="",
                     kaggle_downloads="10", kaggle_usability="0.647", errors="kaggle: x" if i == 2 else "")
                for i in range(1, 9)]
        md = weekly.summary(rows)
        self.assertIn("Kaggle votes | unavailable", md)
        self.assertIn("Source errors in the last 7 runs: 1", md)


if __name__ == "__main__":
    unittest.main()


class SheetsExtraTest(unittest.TestCase):
    def test_push_includes_extra_tabs(self):
        import json
        import tempfile
        import urllib.request
        from src import sheets
        sent = {}

        class R:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b"ok 2 2"

        def fake(req, timeout=0):
            sent.update(json.loads(req.data.decode()))
            return R()
        with tempfile.TemporaryDirectory() as d:
            paths = {}
            for n in ("l", "h", "s"):
                paths[n] = os.path.join(d, n + ".csv")
                open(paths[n], "w").write("a,b\n1,2\n")
            os.environ["SHEET_WEBAPP_URL"], os.environ["SHEET_SECRET"] = "http://x", "s"
            orig = urllib.request.urlopen
            urllib.request.urlopen = fake
            try:
                sheets.push(paths["l"], paths["h"], {"skills_latest": paths["s"], "skills_missing": os.path.join(d, "nope.csv")})
            finally:
                urllib.request.urlopen = orig
        self.assertIn("skills_latest", sent)
        self.assertNotIn("skills_missing", sent)
