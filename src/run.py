"""Daily run: collect -> score -> gate -> write files (-> Google Sheet when configured).

Usage: python -m src.run [--dry-run]
Exit code 1 only when every source failed, the gate fails, or a configured Sheet write fails.
"""
import datetime as dt
import sys
from pathlib import Path

import os

from src import collect, metrics, publish, score, sheets, site, skills

ROOT = Path(__file__).resolve().parent.parent


def main(argv):
    dry = "--dry-run" in argv
    now = dt.datetime.now(dt.timezone.utc)
    date = now.strftime("%Y-%m-%d")
    items, slog = collect.collect_all(now)
    working = [s for s, v in slog.items() if v["ok"]]
    for s, v in slog.items():
        print("source %-14s ok=%s items=%d %s" % (s, v["ok"], v["n"], v["error"]))
    if not working:
        print("ERROR: all sources failed")
        return 1
    top, drops = score.score_items(items, working)
    print("candidates=%d dropped=%d published=%d" % (len(items), len(drops), len(top)))
    by_reason = {}
    for reason, title in drops:
        by_reason.setdefault(reason, []).append(title)
    for reason, titles in by_reason.items():
        print("  drop [%s] x%d e.g. %s" % (reason, len(titles), titles[0][:70]))
    rows = publish.to_rows(top, date)
    publish.schema_gate(rows)
    partial = len(top) < 10 or len(working) < len(slog)
    for r in rows:
        print("%2d  %-6s %-13s %s" % (r["rank"], r["score"], r["source"], r["title"][:80]))
    if dry:
        print("dry-run: nothing written")
        return 0
    data = ROOT / "data"
    data.mkdir(exist_ok=True)
    publish.write_csv(data / "latest.csv", publish.FIELDS, rows)
    total = publish.update_history(data / "history.csv", rows)
    publish.append_log(data / "run_log.csv", dict(
        date=date, github_n=slog["github"]["n"], hackernews_n=slog["hackernews"]["n"],
        devto_n=slog["devto"]["n"],
        failed_sources=";".join(s for s, v in slog.items() if not v["ok"]),
        candidates=len(items), dropped=len(drops), published=len(rows), partial=partial))
    publish.update_readme(ROOT / "README.md", rows, date, partial)
    print("wrote latest.csv (%d rows), history.csv (%d rows)" % (len(rows), total))
    try:
        srows, serrs = skills.collect(date)
        n = skills.write(ROOT, srows)
        print("skills: %d rows from %s (%d history rows)" % (len(srows), sorted({r["source"] for r in srows}), n))
        for e in serrs:
            print("WARN skills source failed:", e)
    except Exception as e:  # source is optional: log loudly, keep the daily run going
        print("WARN skills snapshot failed: %s" % str(e)[:200])
    site.build(ROOT, rows, date, partial)
    print("built docs/ (index.html, latest.json, feed.xml)")
    m = metrics.collect(date, os.environ.get("GITHUB_TOKEN", ""))
    metrics.append(data / "metrics.csv", m)
    print("metrics:", {k: v for k, v in m.items() if v != ""})
    try:
        extra = {"skills_latest": str(data / "skills_latest.csv"), "skills_history": str(data / "skills_history.csv")}
        msg = sheets.push(data / "latest.csv", data / "history.csv", extra)
        print(msg)
    except sheets.NotConfigured as e:
        print("sheets: skipped (%s)" % e)
    except Exception as e:  # configured but failed -> loud
        print("ERROR: sheets write failed: %s" % e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
