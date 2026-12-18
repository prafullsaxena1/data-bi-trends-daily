"""Record public numbers per platform to data/metrics.csv so ranking changes can be judged by data.
Each source is best effort: a failure is logged (blank cells + error text), never raised."""
import csv
import json
import urllib.request
from pathlib import Path

FIELDS = ["date", "gh_stars", "gh_forks", "gh_watchers", "gh_total_stars_all_repos",
          "kaggle_votes", "kaggle_downloads", "kaggle_usability", "errors"]
GH_REPO = "prafullsaxena1/data-bi-trends-daily"
GH_OWNER = "prafullsaxena1"
KAGGLE = "prafullsdata/data-bi-trends-daily"


def _get(url, token=""):
    h = {"User-Agent": "data-bi-trends-daily", "Accept": "application/json"}
    if token:
        h["Authorization"] = "Bearer " + token
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def collect(date, token=""):
    row = {k: "" for k in FIELDS}
    row["date"] = date
    errors = []
    try:
        r = _get("https://api.github.com/repos/" + GH_REPO, token)
        row.update(gh_stars=r["stargazers_count"], gh_forks=r["forks_count"], gh_watchers=r["subscribers_count"])
        repos = _get("https://api.github.com/users/%s/repos?per_page=100" % GH_OWNER, token)
        row["gh_total_stars_all_repos"] = sum(x["stargazers_count"] for x in repos)
    except Exception as e:
        errors.append("github: %s" % str(e)[:80])
    try:
        k = _get("https://www.kaggle.com/api/v1/datasets/view/" + KAGGLE)
        row.update(kaggle_votes=k.get("voteCount", ""), kaggle_downloads=k.get("downloadCount", ""),
                   kaggle_usability=k.get("usabilityRating", ""))
    except Exception as e:
        errors.append("kaggle: %s" % str(e)[:80])
    row["errors"] = "; ".join(errors)
    return row


def append(path, row):
    path = Path(path)
    rows = []
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] != row["date"]]
    rows.append({k: str(row.get(k, "")) for k in FIELDS})
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return len(rows)
