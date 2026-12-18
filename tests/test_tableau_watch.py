import unittest
from datetime import datetime, timedelta, timezone

from src import tableau_watch as t

NOW = datetime(2026, 12, 18, 9, 0, tzinfo=timezone.utc)


class T(unittest.TestCase):
    def test_parse_epoch_ms_and_iso(self):
        self.assertEqual(t.parse_ts(1766048400000).year, 2025)
        self.assertEqual(t.parse_ts("2026-12-18T01:00:00Z").hour, 1)
        self.assertIsNone(t.parse_ts("garbage"))

    def test_fresh_stale_unknown(self):
        pub = {"DataBITrendsDaily": NOW - timedelta(hours=20),
               "DataBISkillsDemandWhatToLearnNext": NOW - timedelta(days=3)}
        s = {r["viz"]: r["status"] for r in t.evaluate(pub, NOW)}
        self.assertEqual(s["DataBITrendsDaily"], "fresh")
        self.assertEqual(s["DataBISkillsDemandWhatToLearnNext"], "stale")
        self.assertEqual({r["status"] for r in t.evaluate({}, NOW)}, {"unknown"})

    def test_listing_shapes(self):
        item = {"workbookRepoUrl": "DataBITrendsDaily", "lastPublishDate": 1766048400000}
        self.assertIn("DataBITrendsDaily", t.last_published({"contents": [item]}))
        self.assertIn("DataBITrendsDaily", t.last_published([item]))
        self.assertEqual(t.last_published({"contents": "x"}), {})
        self.assertEqual(t.last_published({}), {})


if __name__ == "__main__":
    unittest.main()
