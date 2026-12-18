"""Weekly summary of data/metrics.csv as a Markdown issue body (stdlib only)."""
import csv
import sys
from pathlib import Path

COLS = [("gh_total_stars_all_repos", "GitHub stars (all repos)"), ("gh_forks", "GitHub forks (daily repo)"),
        ("kaggle_votes", "Kaggle votes"), ("kaggle_downloads", "Kaggle downloads"),
        ("kaggle_usability", "Kaggle usability (0-1)")]


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def summary(rows):
    if not rows:
        return "No metrics rows yet."
    last, first = rows[-1], rows[max(0, len(rows) - 8)]
    out = ["## Weekly metrics: %s (vs %s)" % (last["date"], first["date"]), "",
           "| Metric | Now | Change vs a week ago |", "|---|---|---|"]
    for key, label in COLS:
        a, b = _num(last.get(key)), _num(first.get(key))
        if a is None:
            out.append("| %s | unavailable | - |" % label)
        else:
            d = "" if b is None else "%+g" % round(a - b, 3)
            out.append("| %s | %g | %s |" % (label, a, d or "n/a"))
    errs = [r["date"] + ": " + r["errors"] for r in rows[-7:] if r.get("errors")]
    out += ["", "Source errors in the last 7 runs: %d" % len(errs)] + ["- " + e for e in errs[:7]]
    out += ["", "Tableau Public views are not collected automatically (no public API); check the viz page."]
    return "\n".join(out) + "\n"


def main(argv):
    path = Path(argv[0]) if argv else Path(__file__).resolve().parent.parent / "data" / "metrics.csv"
    with open(path, newline="", encoding="utf-8") as f:
        print(summary(list(csv.DictReader(f))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
