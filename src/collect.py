"""Collect candidate trend items from public APIs (standard library only).

Each item: dict(title, url, source, points, age_days, momentum, topic).
Every source is independent: a failure is logged and returned, never raised.
"""
import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "data-bi-trends-daily (github.com/prafullsaxena1/data-bi-trends-daily)"

# topic keyword -> used to tag items and to measure cross-source breadth
TOPICS = ["tableau", "power bi", "dbt", "duckdb", "sql", "data visualization",
          "analytics engineering", "excel", "pandas", "data warehouse"]
GITHUB_TOPICS = ["tableau", "power-bi", "dbt", "duckdb", "sql", "data-visualization",
                 "analytics-engineering", "business-intelligence"]
HN_TERMS = ["tableau", "power bi", "dbt", "duckdb", "sql", "data visualization",
            "business intelligence", "analytics engineering", "data warehouse", "data engineering",
            "bigquery", "snowflake", "postgres", "clickhouse", "data analytics", "looker"]
DEVTO_TAGS = ["tableau", "powerbi", "sql", "dataengineering", "analytics", "datascience", "dbt",
            "bigquery", "snowflake", "datavisualization", "postgres", "etl", "excel", "duckdb"]
RELEVANT = re.compile(r"\b(tableau|power ?bi|dbt|duckdb|sql|postgres(ql)?|data (viz|visuali[sz]ation|warehouse|engineering|analytics|pipeline|lake)|"
                      r"business intelligence|analytics|dashboards?|bigquery|snowflake|pandas|etl|olap|clickhouse|looker|excel)\b", re.I)


def get_json(url, headers=None, retries=3):
    h = {"User-Agent": UA, "Accept": "application/json"}
    h.update(headers or {})
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (429, 500, 502, 503, 504):
                break
        except Exception as e:  # network error
            last = e
        time.sleep(2 ** i)
    raise RuntimeError("GET failed: %s (%s)" % (url.split("?")[0], last))


def _topic_of(text):
    t = text.lower().replace("-", " ")
    for k in TOPICS:
        if k in t:
            return k
    return ""


SPAM_WORDS = ("crack", "keygen", "serial key", "activation", "license key", "licence key",
              "torrent", "free download", "full version", "patch", "warez")


def spam_reason(r):
    """Return a reason string when a GitHub repo looks like farmed SEO spam, else ''."""
    text = ((r.get("full_name") or "") + " " + (r.get("description") or "")).lower()
    for w in SPAM_WORDS:
        if w in text:
            return "spam word '%s'" % w
    stars, forks = r.get("stargazers_count", 0), r.get("forks_count", 0)
    if stars >= 30 and forks <= stars * 0.01:
        return "stars %d with only %d forks" % (stars, forks)
    return ""


def github(now):
    since = (now - dt.timedelta(days=60)).strftime("%Y-%m-%d")
    token = os.environ.get("GITHUB_TOKEN", "")
    hdr = {"Authorization": "Bearer " + token} if token else {}
    items = []
    for t in GITHUB_TOPICS:
        q = urllib.parse.quote("topic:%s created:>%s" % (t, since))
        url = "https://api.github.com/search/repositories?q=%s&sort=stars&order=desc&per_page=30" % q
        data = get_json(url, hdr)
        for r in data.get("items", []):
            created = dt.datetime.strptime(r["created_at"], "%Y-%m-%dT%H:%M:%SZ")
            age = max((now.replace(tzinfo=None) - created).total_seconds() / 86400.0, 0.25)
            title = r["full_name"] + (" - " + r["description"][:90] if r.get("description") else "")
            blob = title
            if not RELEVANT.search(blob.replace("-", " ")):
                continue  # topic-search hit that is not about data/BI/analytics
            items.append(dict(title=title, url=r["html_url"], source="github",
                              points=r["stargazers_count"], age_days=age,
                              momentum=r["stargazers_count"] / age,
                              topic=_topic_of(t), spam=spam_reason(r)))
        time.sleep(1)  # polite to the search API (30 req/min)
    return items


def hackernews(now):
    ts = int((now - dt.timedelta(days=3)).timestamp())
    items, seen = [], set()
    for term in HN_TERMS:
        q = urllib.parse.quote(term)
        url = ("https://hn.algolia.com/api/v1/search?query=%s&tags=story"
               "&numericFilters=created_at_i>%d&hitsPerPage=20" % (q, ts))
        for h in get_json(url).get("hits", []):
            if h["objectID"] in seen or not h.get("title"):
                continue
            seen.add(h["objectID"])
            m = RELEVANT.search(h["title"])
            if not m:
                continue  # search hit without a data/BI word in the title
            age = max((now.timestamp() - h["created_at_i"]) / 86400.0, 0.04)
            link = h.get("url") or "https://news.ycombinator.com/item?id=" + h["objectID"]
            items.append(dict(title=h["title"], url=link, source="hackernews",
                              points=(h.get("points") or 0), age_days=age,
                              momentum=(h.get("points") or 0) / age,
                              topic=_topic_of(m.group(0))))
    return items


def devto(now):
    items, seen = [], set()
    for tag in DEVTO_TAGS:
        url = "https://dev.to/api/articles?tag=%s&top=7&per_page=30" % urllib.parse.quote(tag)
        for a in get_json(url):
            if a["id"] in seen:
                continue
            seen.add(a["id"])
            pub = dt.datetime.strptime(a["published_at"][:19], "%Y-%m-%dT%H:%M:%S")
            age = max((now.replace(tzinfo=None) - pub).total_seconds() / 86400.0, 0.25)
            pts = a.get("public_reactions_count") or 0
            items.append(dict(title=a["title"], url=a["url"], source="devto", points=pts,
                              age_days=age, momentum=pts / age,
                              topic=_topic_of(tag.replace("powerbi", "power bi").replace("dataengineering", "data warehouse") + " " + a["title"])))
        time.sleep(0.5)
    return items


SOURCES = [("github", github), ("hackernews", hackernews), ("devto", devto)]


def collect_all(now=None):
    """Return (items, source_log). source_log: name -> dict(ok, n, error)."""
    now = now or dt.datetime.now(dt.timezone.utc)
    items, log = [], {}
    for name, fn in SOURCES:
        try:
            got = fn(now)
            items.extend(got)
            log[name] = dict(ok=True, n=len(got), error="")
        except Exception as e:
            log[name] = dict(ok=False, n=0, error=str(e)[:200])
    return items, log
