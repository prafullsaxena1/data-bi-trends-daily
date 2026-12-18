"""Tableau Public freshness watchdog. Read-only: reports when a viz was last published; never changes Tableau.

Fail-soft: if the public endpoint is unreachable or its shape changes, the status is "unknown", not "stale".
Standard library only.
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone

PROFILE = "prafull.saxena1791"
VIZZES = {"DataBITrendsDaily": "Data & BI Trends, Daily",
          "DataBISkillsDemandWhatToLearnNext": "Data & BI Skills Demand"}
STALE_DAYS = 2
URL = "https://public.tableau.com/public/apis/workbooks?profileName=%s&start=0&count=50&visibility=NON_HIDDEN" % PROFILE


def parse_ts(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return datetime.fromtimestamp(v / 1000.0 if v > 1e11 else v, tz=timezone.utc)
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        return None


def last_published(payload):
    """Map workbook repo name -> last publish datetime (UTC), from the public workbooks listing."""
    items = payload.get("contents") or payload.get("workbooks") if isinstance(payload, dict) else payload
    out = {}
    for w in items if isinstance(items, list) else []:
        name = w.get("workbookRepoUrl") or w.get("workbookName") or ""
        ts = parse_ts(w.get("lastPublishDate") or w.get("lastUpdateDate") or w.get("createdAt"))
        if name and ts:
            out[name] = ts
    return out


def evaluate(published, now, vizzes=VIZZES, stale_days=STALE_DAYS):
    rows = []
    for repo, title in vizzes.items():
        ts = published.get(repo)
        if ts is None:
            rows.append({"viz": repo, "title": title, "status": "unknown", "last_published": None, "age_days": None})
            continue
        age = (now - ts).total_seconds() / 86400.0
        rows.append({"viz": repo, "title": title, "status": "stale" if age > stale_days else "fresh",
                     "last_published": ts.strftime("%Y-%m-%d %H:%M UTC"), "age_days": round(age, 1)})
    return rows


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "data-bi-trends-daily watchdog", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main(out_path):
    now = datetime.now(timezone.utc)
    note = ""
    try:
        payload = fetch()
        found = last_published(payload)
        if not found:
            first = (payload.get("contents") or [{}])[0] if isinstance(payload, dict) else {}
            note = "no workbook dates found; fields: " + json.dumps({k: v for k, v in first.items() if k != "title"})[:900]
        rows = evaluate(found, now)
    except Exception as e:  # an unreachable endpoint must not look like a stale viz
        note = "endpoint error: %s" % str(e)[:200]
        rows = evaluate({}, now)
    print(note)
    doc = {"checked": now.strftime("%Y-%m-%d %H:%M UTC"), "stale_after_days": STALE_DAYS, "note": note, "vizzes": rows}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
    for r in rows:
        print("%-36s %-8s last=%s age=%s" % (r["viz"], r["status"], r["last_published"], r["age_days"]))
    return 1 if any(r["status"] == "stale" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "data/tableau_status.json"))
