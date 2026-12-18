import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import collect, publish, score  # noqa: E402


def item(title, source, points, momentum, topic="sql", url=None):
    return dict(title=title, url=url or "https://example.com/" + title.replace(" ", "-"),
                source=source, points=points, age_days=1.0, momentum=momentum, topic=topic)


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.items = (
            [item("gh%d" % i, "github", 10 + i * 20, 5 + i, "tableau") for i in range(6)]
            + [item("hn%d" % i, "hackernews", 15 + i * 30, 20 + i, "sql") for i in range(6)]
            + [item("so%d" % i, "devto", 50 + i * 40, 0.1 * i, "sql") for i in range(3)]
        )

    def test_top10_ranks_and_caps(self):
        top, drops = score.score_items(self.items, ["github", "hackernews", "devto"])
        self.assertEqual(len(top), 10)
        self.assertEqual([t["rank"] for t in top], list(range(1, 11)))
        for src in ("github", "hackernews", "devto"):
            self.assertLessEqual(sum(1 for t in top if t["source"] == src), score.MAX_PER_SOURCE)
        self.assertIsInstance(drops, list)
        scores = [t["score"] for t in top]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_min_signal_dropped_and_logged(self):
        items = [item("tiny", "github", 1, 1), item("ok", "github", 50, 5)]
        top, drops = score.score_items(items, ["github"])
        self.assertEqual([t["title"] for t in top], ["ok"])
        self.assertIn(("below minimum signal", "tiny"), drops)

    def test_duplicate_url_keeps_highest_points(self):
        a = item("a", "hackernews", 20, 2, url="https://x.com/1")
        b = item("b", "hackernews", 90, 9, url="https://x.com/1")
        top, drops = score.score_items([a, b], ["hackernews"])
        self.assertEqual([t["title"] for t in top], ["b"])
        self.assertEqual(len(drops), 1)


class SpamTests(unittest.TestCase):
    def test_spam_rules(self):
        farm = dict(full_name="x/redgate-sql-compare-15", description="Redgate", stargazers_count=190, forks_count=0)
        self.assertTrue(collect.spam_reason(farm))
        crack = dict(full_name="x/tool-crack", description="", stargazers_count=1, forks_count=0)
        self.assertIn("crack", collect.spam_reason(crack))
        good = dict(full_name="x/viz", description="Tableau dashboard", stargazers_count=46, forks_count=12)
        self.assertEqual(collect.spam_reason(good), "")
        small = dict(full_name="x/viz2", description="", stargazers_count=3, forks_count=0)
        self.assertEqual(collect.spam_reason(small), "")

    def test_spam_items_dropped_and_logged(self):
        it = item("farm", "github", 190, 100); it["spam"] = "stars 190 with only 0 forks"
        top, drops = score.score_items([it, item("real", "github", 40, 5)], ["github"])
        self.assertEqual([t["title"] for t in top], ["real"])
        self.assertTrue(any(r.startswith("suspected spam") for r, _ in drops))


class PublishTests(unittest.TestCase):
    def rows(self, n=10):
        return [dict(date="2027-01-01", rank=i, title="t%d" % i, source="github",
                     url="https://e.com/%d" % i, score=0.5, points=9, momentum=1.0, topic="sql")
                for i in range(1, n + 1)]

    def test_gate_accepts_clean(self):
        publish.schema_gate(self.rows())

    def test_gate_rejects_bad(self):
        r = self.rows(); r[3]["url"] = "ftp://bad"
        with self.assertRaises(ValueError):
            publish.schema_gate(r)
        r = self.rows(); r[2]["rank"] = 9
        with self.assertRaises(ValueError):
            publish.schema_gate(r)
        r = self.rows(); r[1]["title"] = ""
        with self.assertRaises(ValueError):
            publish.schema_gate(r)
        with self.assertRaises(ValueError):
            publish.schema_gate([])

    def test_history_same_day_rerun_replaces(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "h.csv")
            self.assertEqual(publish.update_history(p, self.rows()), 10)
            self.assertEqual(publish.update_history(p, self.rows()), 10)
            nxt = self.rows(); [r.update(date="2027-01-02") for r in nxt]
            self.assertEqual(publish.update_history(p, nxt), 20)

    def test_readme_markers(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "README.md")
            with open(p, "w") as f:
                f.write("a\n%s\nold\n%s\nb\n" % (publish.START, publish.END))
            publish.update_readme(p, self.rows(), "2027-01-01", False)
            with open(p) as f:
                txt = f.read()
            self.assertIn("Top 10 on 2027-01-01", txt)
            self.assertNotIn("old", txt)
            self.assertTrue(txt.startswith("a\n") and txt.rstrip().endswith("b"))


class BackfillTest(unittest.TestCase):
    def test_reaches_ten_when_one_source_dominates(self):
        items = [item("repo %d sql" % i, "github", 50 + i, 5 + i, url="https://github.com/x/r%d" % i) for i in range(12)]
        top, _ = score.score_items(items, ["github"])
        self.assertEqual(len(top), 10)


if __name__ == "__main__":
    unittest.main()
