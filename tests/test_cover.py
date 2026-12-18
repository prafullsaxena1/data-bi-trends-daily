import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from PIL import Image
    from src import cover
except ImportError:  # Pillow is optional locally; the workflow installs it
    cover = None


@unittest.skipIf(cover is None, "Pillow not installed")
class CoverTest(unittest.TestCase):
    def test_cover_size_meets_kaggle_minimum(self):
        rows = [dict(date="2026-12-18", rank=str(i), source="github", score=str(round(1 - i / 12, 2))) for i in range(1, 11)]
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.png")
            cover.render(rows, p)
            w, h = Image.open(p).size
            self.assertGreaterEqual(w, 560)
            self.assertGreaterEqual(h, 280)


if __name__ == "__main__":
    unittest.main()
