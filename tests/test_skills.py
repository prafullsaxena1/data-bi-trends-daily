import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import skills  # noqa: E402

THREAD = {"children": (
    [{"text": "Acme | Data Engineer | Remote<p>We use Python, SQL, dbt and Snowflake. Build ETL pipelines &amp; dashboards in Tableau."}] * 3
    + [{"text": "Beta | Senior Backend Engineer | Python, Kafka, Postgres"}] * 5
    + [{"text": "Gamma | Data Analyst | SQL, Excel, Power BI, Looker"}] * 2
    + [{"text": None}, {"text": ""}])}


class SkillsTest(unittest.TestCase):
    def test_clean_strips_tags_and_entities(self):
        self.assertEqual(skills.clean("a<p>b &amp; c"), "a b & c")

    def test_posts_drop_empty(self):
        self.assertEqual(len(skills.posts_from_item(THREAD)), 10)

    def test_counts_and_data_role_split(self):
        rows = {r["skill"]: r for r in skills.count(skills.posts_from_item(THREAD))}
        self.assertEqual(rows["Python"]["posts_with_skill"], 8)
        self.assertEqual(rows["SQL"]["posts_with_skill"], 5)
        self.assertEqual(rows["SQL"]["data_role_posts"], 5)
        self.assertEqual(rows["SQL"]["data_role_share_pct"], 100.0)
        self.assertEqual(rows["Kafka"]["data_role_posts_with_skill"], 0)
        self.assertEqual(rows["Power BI"]["posts_with_skill"], 2)
        self.assertEqual(rows["ETL/ELT"]["posts_with_skill"], 3)

    def test_write_replaces_same_day(self):
        rows = skills.count(skills.posts_from_item(THREAD))
        for r in rows:
            r.update(date="2026-12-18", source="hackernews", thread="Ask HN: Who is hiring? (December 2026)")
        with tempfile.TemporaryDirectory() as d:
            skills.write(d, rows)
            self.assertEqual(skills.write(d, rows), len(rows))


if __name__ == "__main__":
    unittest.main()


class SiteSkillsTest(unittest.TestCase):
    def test_site_renders_skills_section(self):
        from src import site
        rows = skills.count(skills.posts_from_item(THREAD))
        for r in rows:
            r.update(date="2026-12-18", source="hackernews", thread="Ask HN: Who is hiring? (December 2026)")
        page = site.index_html([dict(rank=1, title="t", source="github", url="https://e.com", score=0.5)], "2026-12-18", False, rows)
        self.assertIn("Skills demand", page)
        self.assertIn("aria-label=\"Share of data-role", page)
        self.assertNotIn("Skills demand", site.index_html([dict(rank=1, title="t", source="github", url="https://e.com", score=0.5)], "2026-12-18", False))


class TwoSourceTest(unittest.TestCase):
    def test_write_keeps_other_source_and_fills_legacy_source(self):
        import csv
        rows_hn = skills.count(skills.posts_from_item(THREAD))
        for r in rows_hn:
            r.update(date="2026-12-18", source="hackernews", thread="t")
        rows_ar = [dict(r, source="arbeitnow", thread="a") for r in rows_hn]
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "data"))
            with open(os.path.join(d, "data", "skills_history.csv"), "w", newline="") as f:  # legacy file: no source column
                w = csv.writer(f)
                w.writerow([k for k in skills.FIELDS if k != "source"])
                w.writerow(["2026-12-17", "old", "SQL", 1, 2, 50.0, 1, 1, 100.0])
            skills.write(d, rows_hn)
            n = skills.write(d, rows_ar)
            with open(os.path.join(d, "data", "skills_history.csv"), newline="") as f:
                got = list(csv.DictReader(f))
            self.assertEqual(n, 1 + 2 * len(rows_hn))
            self.assertEqual({r["source"] for r in got}, {"hackernews", "arbeitnow"})
            self.assertEqual(got[0]["source"], "hackernews")

    def test_arbeitnow_posts_dedupe_and_clean(self):
        calls = []
        def fake(url):
            calls.append(url)
            return {"data": [{"slug": "a", "title": "Data Analyst", "description": "<p>SQL &amp; Tableau</p>"},
                             {"slug": "a", "title": "dup", "description": "x"}]} if url.endswith("page=1") else {"data": []}
        orig, skills._get, skills.time.sleep = skills._get, fake, (lambda s: None)
        try:
            posts = skills.arbeitnow_posts(pages=3)
        finally:
            skills._get = orig
        self.assertEqual(posts, ["Data Analyst SQL & Tableau"])
        self.assertEqual(len(calls), 2)
