"""Skills-demand snapshot from the monthly Hacker News "Ask HN: Who is hiring?" thread.

Public API only (hn.algolia.com). Counts how many job posts mention each skill, overall and among
data/BI/analytics roles. Fail-soft: the caller logs the error and the daily run continues.
Standard library only.
"""
import csv
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = "data-bi-trends-daily (github.com/prafullsaxena1/data-bi-trends-daily)"
SKILLS = [
    ("SQL", r"\bsql\b"), ("Python", r"\bpython\b"), ("Tableau", r"\btableau\b"),
    ("Power BI", r"\bpower\s?bi\b"), ("dbt", r"\bdbt\b"), ("Snowflake", r"\bsnowflake\b"),
    ("BigQuery", r"\bbig\s?query\b"), ("Databricks", r"\bdatabricks\b"), ("Spark", r"\bspark\b"),
    ("Airflow", r"\bairflow\b"), ("Excel", r"\bexcel\b"), ("Looker", r"\blooker\b"),
    ("Redshift", r"\bredshift\b"), ("Kafka", r"\bkafka\b"), ("Postgres", r"\bpostgres(ql)?\b"),
    ("ETL/ELT", r"\betl\b|\belt\b|\bdata pipelines?\b"), ("Dashboards", r"\bdashboards?\b"),
    ("Machine learning", r"\bmachine learning\b|\bml\b"), ("LLM", r"\bllms?\b"),
]
DATA_ROLE = re.compile(r"data (analyst|engineer|scientist|platform|analytics|infrastructure)|analytics engineer|"
                       r"business intelligence|\bbi (analyst|developer|engineer)\b", re.I)
FIELDS = ["date", "source", "thread", "skill", "posts_with_skill", "total_posts", "share_pct",
          "data_role_posts_with_skill", "data_role_posts", "data_role_share_pct"]


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def latest_thread():
    q = urllib.parse.quote("Ask HN: Who is hiring?")
    data = _get("https://hn.algolia.com/api/v1/search_by_date?query=%s&tags=story,author_whoishiring&hitsPerPage=10" % q)
    for h in data.get("hits", []):
        if (h.get("title") or "").lower().startswith("ask hn: who is hiring"):
            return h["objectID"], h["title"]
    raise RuntimeError("no 'Who is hiring' thread found")


def clean(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return " ".join(html.unescape(text).split())


def posts_from_item(item):
    """Top-level comments are the job posts; deleted/empty ones are dropped."""
    out = []
    for c in item.get("children", []):
        t = clean(c.get("text"))
        if t:
            out.append(t)
    return out


def count(posts):
    pats = [(n, re.compile(p, re.I)) for n, p in SKILLS]
    data_posts = [p for p in posts if DATA_ROLE.search(p)]
    rows = []
    for name, pat in pats:
        a = sum(1 for p in posts if pat.search(p))
        b = sum(1 for p in data_posts if pat.search(p))
        rows.append(dict(skill=name, posts_with_skill=a, total_posts=len(posts),
                         share_pct=round(100.0 * a / len(posts), 1) if posts else 0.0,
                         data_role_posts_with_skill=b, data_role_posts=len(data_posts),
                         data_role_share_pct=round(100.0 * b / len(data_posts), 1) if data_posts else 0.0))
    rows.sort(key=lambda r: (-r["posts_with_skill"], r["skill"]))
    return rows


def collect_hn(date):
    tid, title = latest_thread()
    item = _get("https://hn.algolia.com/api/v1/items/%s" % tid)
    posts = posts_from_item(item)
    if len(posts) < 20:
        raise RuntimeError("thread %s has only %d posts; refusing to publish a thin snapshot" % (tid, len(posts)))
    rows = count(posts)
    for r in rows:
        r.update(date=date, source="hackernews", thread=title)
    return rows


def arbeitnow_posts(pages=4):
    """Latest jobs from the free Arbeitnow job-board API (Germany/EU, 300 per page, de-duplicated by slug)."""
    seen, posts = set(), []
    for page in range(1, pages + 1):
        data = _get("https://www.arbeitnow.com/api/job-board-api?page=%d" % page).get("data", [])
        if not data:
            break
        for j in data:
            if j.get("slug") in seen:
                continue
            seen.add(j.get("slug"))
            t = clean("%s %s" % (j.get("title", ""), j.get("description", "")))
            if t:
                posts.append(t)
        time.sleep(1)
    return posts


def collect_arbeitnow(date):
    posts = arbeitnow_posts()
    if len(posts) < 100:
        raise RuntimeError("arbeitnow returned only %d jobs; refusing to publish a thin snapshot" % len(posts))
    rows = count(posts)
    for r in rows:
        r.update(date=date, source="arbeitnow", thread="Arbeitnow job board (Germany/EU), latest %d jobs" % len(posts))
    return rows


def collect(date):
    """Return (rows, errors). Each source is independent: one failing never blocks the other."""
    rows, errors = [], []
    for name, fn in (("hackernews", collect_hn), ("arbeitnow", collect_arbeitnow)):
        try:
            rows.extend(fn(date))
        except Exception as e:
            errors.append("%s: %s" % (name, str(e)[:160]))
    if not rows:
        raise RuntimeError("; ".join(errors) or "no skills sources worked")
    return rows, errors


def write(root, rows):
    data = Path(root) / "data"
    data.mkdir(exist_ok=True)
    with open(data / "skills_latest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    hist = data / "skills_history.csv"
    old = []
    if hist.exists():
        with open(hist, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r.setdefault("source", "hackernews")  # rows written before the second source existed
                if not r.get("source"):
                    r["source"] = "hackernews"
                if not (r["date"] == rows[0]["date"] and r["source"] in {x["source"] for x in rows}):
                    old.append(r)
    with open(hist, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(old + [{k: str(v) for k, v in r.items()} for r in rows])
    return len(old) + len(rows)
