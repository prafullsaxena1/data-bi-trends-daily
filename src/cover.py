"""Render the Kaggle dataset cover image (1280x640 PNG) from today's data/latest.csv.
Shows only rank, source and score (no titles), so every glyph renders with any font."""
import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

COLORS = {"github": (0, 114, 178), "hackernews": (213, 94, 0), "devto": (0, 158, 115)}  # Okabe-Ito
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Helvetica.ttc",
         "/Library/Fonts/Arial.ttf"]


def font(size):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def render(rows, out):
    W, H = 1280, 640
    img = Image.new("RGB", (W, H), (251, 251, 248))
    d = ImageDraw.Draw(img)
    d.text((64, 44), "Data & BI Trends, Daily", font=font(60), fill=(31, 41, 51))
    date = rows[0]["date"] if rows else ""
    d.text((64, 124), "Top %d trending in data, BI and analytics  |  %s" % (len(rows), date),
           font=font(28), fill=(82, 96, 109))
    top = 200
    left, maxw = 190, 960
    for i, r in enumerate(rows):
        y = top + i * 37
        d.text((64, y + 4), "#%s" % r["rank"], font=font(22), fill=(31, 41, 51))
        bw = max(float(r["score"]), 0) * maxw
        d.rounded_rectangle((left, y, left + bw, y + 30), radius=4, fill=COLORS.get(r["source"], (90, 90, 90)))
        d.text((left + bw + 10, y + 4), "%s  %s" % (r["source"], r["score"]), font=font(20), fill=(31, 41, 51))
    d.text((64, 598), "Updated daily at 08:00 IST  |  GitHub, Hacker News, DEV Community  |  CC0", font=font(20),
           fill=(82, 96, 109))
    img.save(out, "PNG", optimize=True)
    return img.size


def main(argv):
    root = Path(__file__).resolve().parent.parent
    src = Path(argv[0]) if argv else root / "data" / "latest.csv"
    out = Path(argv[1]) if len(argv) > 1 else root / "kaggle" / "dataset-cover-image.png"
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print("cover", render(rows, out), out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
