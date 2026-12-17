"""Write latest.csv, history.csv, run_log.csv and the README table; schema-gate before writing."""
import csv
import re
from pathlib import Path
from urllib.parse import urlparse

FIELDS = ["date", "rank", "title", "source", "url", "score", "points", "momentum", "topic"]
LOG_FIELDS = ["date", "github_n", "hackernews_n", "stackoverflow_n", "failed_sources",
              "candidates", "dropped", "published", "partial"]
START, END = "<!-- TOP10:START -->", "<!-- TOP10:END -->"


def schema_gate(rows):
    """Raise ValueError unless rows are a clean, publishable top list."""
    if not 1 <= len(rows) <= 10:
        raise ValueError("expected 1-10 rows, got %d" % len(rows))
    ranks = [r["rank"] for r in rows]
    if ranks != list(range(1, len(rows) + 1)):
        raise ValueError("ranks must be 1..n without gaps: %s" % ranks)
    for r in rows:
        for f in FIELDS:
            if r.get(f) in (None, ""):
                if f == "topic":
                    continue
                raise ValueError("blank %s in rank %s" % (f, r.get("rank")))
        u = urlparse(r["url"])
        if u.scheme not in ("http", "https") or not u.netloc:
            raise ValueError("invalid url in rank %s: %s" % (r["rank"], r["url"]))
    if len({r["url"] for r in rows}) != len(rows):
        raise ValueError("duplicate urls")


def to_rows(top, date):
    return [dict(date=date, rank=i["rank"], title=i["title"].replace("\n", " ").strip(),
                 source=i["source"], url=i["url"], score=i["score"], points=i["points"],
                 momentum=round(i["momentum"], 3), topic=i["topic"]) for i in top]


def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def update_history(path, rows):
    existing = []
    if Path(path).exists():
        with open(path, newline="", encoding="utf-8") as f:
            existing = list(csv.DictReader(f))
    keep = [r for r in existing if r["date"] != rows[0]["date"]]  # same-day rerun replaces
    allrows = keep + [{k: str(v) for k, v in r.items()} for r in rows]
    write_csv(path, FIELDS, allrows)
    return len(allrows)


def append_log(path, entry):
    new = not Path(path).exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerow(entry)


def update_readme(path, rows, date, partial):
    lines = ["| # | Trend | Source | Score |", "|---|---|---|---|"]
    for r in rows:
        title = r["title"].replace("|", "/")
        lines.append("| %s | [%s](%s) | %s | %s |" % (r["rank"], title, r["url"], r["source"], r["score"]))
    block = "%s\n**Top %d on %s**%s\n\n%s\n%s" % (
        START, len(rows), date, " (partial: a source was unavailable)" if partial else "",
        "\n".join(lines), END)
    text = Path(path).read_text(encoding="utf-8")
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pat.search(text):
        raise ValueError("README markers not found")
    Path(path).write_text(pat.sub(lambda m: block, text), encoding="utf-8")
