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
