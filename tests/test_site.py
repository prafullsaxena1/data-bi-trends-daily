import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import metrics, site  # noqa: E402


def rows(n=10):
    return [dict(date="2026-12-18", rank=i, title='T%d <b>&"x"</b> sql' % i, source=["github", "hackernews", "devto"][i % 3],
                 url="https://example.com/%d?a=1&b=2" % i, score=round(1 - i / 20, 4), points=10 + i,
                 momentum=1.5, topic="sql") for i in range(1, n + 1)]


class SiteTest(unittest.TestCase):
    def test_build_files_and_valid_formats(self):
        with tempfile.TemporaryDirectory() as d:
            out = site.build(d, rows(), "2026-12-18", False)
            for name in ("index.html", "latest.json", "feed.xml", ".nojekyll"):
                self.assertTrue((out / name).exists(), name)
            data = json.loads((out / "latest.json").read_text(encoding="utf-8"))
            self.assertEqual(data["count"], 10)
            feed = ET.fromstring((out / "feed.xml").read_text(encoding="utf-8"))
            self.assertEqual(len(feed.findall("./channel/item")), 10)

    def test_html_escapes_titles_and_has_jsonld(self):
        h = site.index_html(rows(), "2026-12-18", False)
        self.assertNotIn("<b>", h)
        self.assertIn("&lt;b&gt;", h)
        start = h.index('application/ld+json">') + len('application/ld+json">')
        ld = json.loads(h[start:h.index("</script>", start)])
        self.assertEqual(ld["@type"], "Dataset")
        self.assertEqual(h.count("<rect"), 10)

    def test_metrics_append_replaces_same_day(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m.csv")
            r = {k: "" for k in metrics.FIELDS}
            r["date"] = "2026-12-18"
            r["gh_stars"] = 1
            metrics.append(p, r)
            r["gh_stars"] = 2
            self.assertEqual(metrics.append(p, r), 1)


if __name__ == "__main__":
    unittest.main()
