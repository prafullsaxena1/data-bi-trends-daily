"""Build the public site (docs/): index.html with an inline SVG chart + JSON-LD Dataset,
latest.json and feed.xml (RSS). Standard library only; no external fonts, scripts or CDN."""
import csv
import html
import json
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

SITE_URL = "https://prafullsaxena1.github.io/data-bi-trends-daily/"
REPO_URL = "https://github.com/prafullsaxena1/data-bi-trends-daily"
KAGGLE_URL = "https://www.kaggle.com/datasets/prafullsdata/data-bi-trends-daily"
TABLEAU_URL = "https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBITrendsDaily/Top10today"
SKILLS_VIZ_URL = "https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBISkillsDemandWhatToLearnNext/Sheet1"
LINKEDIN_URL = "https://www.linkedin.com/in/prafull-saxena"
TITLE = "Data & BI Trends, Daily: Top 10 Trending Tools and Posts"
DESC = ("A daily top 10 of what is trending in data, BI and analytics (SQL, Tableau, Power BI, dbt, DuckDB), "
        "ranked from GitHub, Hacker News and DEV Community. Updated every day at 08:00 IST.")
SOURCE_COLOR = {"github": "#0072B2", "hackernews": "#D55E00", "devto": "#009E73"}  # Okabe-Ito, colour-blind safe


def _short(text, n=58):
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


def chart_svg(rows):
    w, left, right, row_h, top = 960, 400, 70, 34, 16
    h = top + row_h * len(rows) + 16
    inner = w - left - right
    parts = ['<svg role="img" aria-label="Bar chart of the top %d trends by score" viewBox="0 0 %d %d" '
             'width="100%%" xmlns="http://www.w3.org/2000/svg">' % (len(rows), w, h)]
    parts.append('<title>Top %d trends by score</title>' % len(rows))
    for i, r in enumerate(rows):
        y = top + i * row_h
        bw = max(float(r["score"]), 0.0) * inner
        color = SOURCE_COLOR.get(r["source"], "#555555")
        parts.append('<text x="%d" y="%d" font-size="14" text-anchor="end" fill="#1f2933">%d. %s</text>'
                     % (left - 10, y + 20, int(r["rank"]), html.escape(_short(r["title"]))))
        parts.append('<rect x="%d" y="%d" width="%.1f" height="22" rx="3" fill="%s"/>' % (left, y + 4, bw, color))
        parts.append('<text x="%.1f" y="%d" font-size="13" fill="#1f2933">%s</text>'
                     % (left + bw + 6, y + 20, html.escape(str(r["score"]))))
    parts.append("</svg>")
    return "".join(parts)


def skills_svg(skills):
    """Bar chart of the data-role share per skill (top 12). Empty string when no snapshot."""
    top = sorted(skills, key=lambda r: -float(r["data_role_share_pct"]))[:12]
    if not top:
        return ""
    w, left, right, row_h = 960, 200, 80, 30
    h = 12 + row_h * len(top)
    mx = max(float(r["data_role_share_pct"]) for r in top) or 1.0
    inner = w - left - right
    parts = ['<svg role="img" aria-label="Share of data-role job posts mentioning each skill" viewBox="0 0 %d %d" '
             'width="100%%" xmlns="http://www.w3.org/2000/svg">' % (w, h)]
    for i, r in enumerate(top):
        y = 6 + i * row_h
        v = float(r["data_role_share_pct"])
        parts.append('<text x="%d" y="%d" font-size="14" text-anchor="end" fill="#1f2933">%s</text>'
                     % (left - 10, y + 17, html.escape(r["skill"])))
        parts.append('<rect x="%d" y="%d" width="%.1f" height="20" rx="3" fill="#0072B2"/>' % (left, y + 2, v / mx * inner))
        parts.append('<text x="%.1f" y="%d" font-size="13" fill="#1f2933">%g%%</text>'
                     % (left + v / mx * inner + 6, y + 17, v))
    parts.append("</svg>")
    return "".join(parts)


SKILL_SOURCES = {
    "hackernews": ('<a href="https://news.ycombinator.com/">Hacker News</a> "Who is hiring?"', "software-engineering heavy"),
    "arbeitnow": ('<a href="https://www.arbeitnow.com/">Arbeitnow</a> job board (Germany/EU)', "regional sample"),
}


def skills_block(skills):
    if not skills:
        return ""
    out = ["<h2>Skills demand: what data and BI job posts ask for</h2>"]
    for src in ("arbeitnow", "hackernews"):
        grp = [r for r in skills if r.get("source", "hackernews") == src]
        if not grp:
            continue
        label, note = SKILL_SOURCES[src]
        out.append("<h3>%s</h3>%s" % (label, skills_svg(grp)))
        out.append('<p class="meta">Share of %s data/BI/analytics-role posts that mention each skill (%s; %s; keyword matching, approximate).</p>'
                   % (html.escape(str(grp[0]["data_role_posts"])), html.escape(grp[0]["thread"]), note))
    out.append('<p class="meta">Dataset: <a href="https://www.kaggle.com/datasets/prafullsdata/data-bi-skills-demand">Kaggle</a>. '
               'Chart: <a href="%s">Tableau Public</a>. Job data via the free <a href="https://www.arbeitnow.com/">Arbeitnow</a> API and the Hacker News Algolia API; aggregate counts only.</p>' % SKILLS_VIZ_URL)
    return "".join(out)


def index_html(rows, date, partial, skills=None):
    items = "".join(
        '<li><a href="%s" rel="noopener">%s</a> <span class="src" style="color:%s">%s</span> '
        '<span class="sc">score %s</span></li>'
        % (html.escape(r["url"], quote=True), html.escape(r["title"]),
           SOURCE_COLOR.get(r["source"], "#555"), html.escape(r["source"]), html.escape(str(r["score"])))
        for r in rows)
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": TITLE, "description": DESC,
          "url": SITE_URL, "license": "https://creativecommons.org/publicdomain/zero/1.0/",
          "isAccessibleForFree": True, "dateModified": date,
          "creator": {"@type": "Person", "name": "Prafull Saxena", "url": LINKEDIN_URL,
                      "sameAs": [REPO_URL.rsplit("/", 1)[0], "https://www.kaggle.com/prafullsdata",
                                 "https://public.tableau.com/app/profile/prafull.saxena1791", LINKEDIN_URL]},
          "keywords": ["data analytics", "business intelligence", "SQL", "Tableau", "dbt", "DuckDB", "trends"],
          "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE_URL + "latest.json"},
                           {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": KAGGLE_URL}]}
    ld_json = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    note = " (partial list: a source was unavailable)" if partial else ""
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(site)s"><link rel="alternate" type="application/rss+xml" title="Daily trends" href="feed.xml">
<meta property="og:title" content="%(title)s"><meta property="og:description" content="%(desc)s"><meta property="og:type" content="website"><meta property="og:url" content="%(site)s">
<script type="application/ld+json">%(ld)s</script>
<style>body{font:16px/1.5 -apple-system,Segoe UI,Arial,sans-serif;color:#1f2933;max-width:1000px;margin:0 auto;padding:24px;background:#fbfbf8}
h1{font-size:28px;margin:0 0 4px}h2{font-size:20px;margin-top:32px}.meta{color:#52606d}li{margin:6px 0}.src{font-weight:600;font-size:13px}.sc{color:#52606d;font-size:13px}
a{color:#0b5cad}nav a{margin-right:16px}footer{margin-top:40px;color:#52606d;font-size:14px}</style></head>
<body><header><h1>Data &amp; BI Trends, Daily</h1>
<p class="meta">Top %(n)d on %(date)s%(note)s. Rebuilt every day at 08:00 IST from GitHub, Hacker News and DEV Community.</p>
<nav><a href="%(repo)s">GitHub</a><a href="%(kaggle)s">Kaggle dataset</a><a href="%(tableau)s">Tableau Public</a><a href="latest.json">JSON</a><a href="feed.xml">RSS</a></nav></header>
<main><h2>Score by trend</h2>%(chart)s
<p class="meta">Colours: <span style="color:#0072B2">GitHub</span>, <span style="color:#D55E00">Hacker News</span>, <span style="color:#009E73">DEV Community</span>.</p>
<h2>Today&rsquo;s list</h2><ol>%(items)s</ol>
%(skills)s<h2>How the score works</h2><p>score = 0.4 &times; attention + 0.3 &times; breadth + 0.3 &times; momentum, each scaled 0 to 1. Attention is stars, points or reactions (log-scaled within its source). Breadth is how many sources mention the same topic. Momentum is growth per day. &ldquo;Trending&rdquo; here is this score, not an official ranking. Public sources only; no employer or client data.</p></main>
<footer>By <a href="%(li)s">Prafull Saxena</a>, Data Visualization &amp; MIS Analyst. Data licence: CC0.</footer></body></html>
""" % dict(title=html.escape(TITLE), desc=html.escape(DESC, quote=True), site=SITE_URL, ld=ld_json, n=len(rows),
           date=date, note=html.escape(note), repo=REPO_URL, kaggle=KAGGLE_URL, tableau=TABLEAU_URL,
           chart=chart_svg(rows), items=items, li=LINKEDIN_URL, skills=skills_block(skills))


def latest_json(rows, date, partial):
    return json.dumps({"date": date, "partial": bool(partial), "count": len(rows), "items": rows},
                      ensure_ascii=False, indent=2) + "\n"


def feed_xml(rows, date):
    pub = format_datetime(datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc))
    items = "".join(
        "<item><title>%s</title><link>%s</link><guid isPermaLink=\"false\">%s-%s</guid><pubDate>%s</pubDate>"
        "<description>%s</description></item>"
        % (xml_escape("#%d %s" % (r["rank"], r["title"])), xml_escape(r["url"]), date, r["rank"], pub,
           xml_escape("%s, score %s" % (r["source"], r["score"]))) for r in rows)
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>%s</title><link>%s</link>'
            "<description>%s</description><lastBuildDate>%s</lastBuildDate>%s</channel></rss>\n"
            % (xml_escape(TITLE), SITE_URL, xml_escape(DESC), pub, items))


def sitemap_xml(date):
    return ('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            "<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq></url>"
            "<url><loc>%slatest.json</loc><lastmod>%s</lastmod><changefreq>daily</changefreq></url></urlset>\n"
            % (SITE_URL, date, SITE_URL, date))


def robots_txt():
    return "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % SITE_URL


def post_text(rows, date):
    """Paste-ready LinkedIn post (plain text). Posting itself stays manual."""
    lines = ["Data & BI trends for %s: what practitioners are reading and building today." % date, ""]
    for r in rows[:3]:
        lines.append("%d. %s (%s)" % (int(r["rank"]), " ".join(r["title"].split())[:110], r["source"]))
    lines += ["", "Full top 10, refreshed every morning from public sources (GitHub, Hacker News, DEV Community):",
              SITE_URL, "",
              "Data on Kaggle: " + KAGGLE_URL, "Chart on Tableau Public: " + TABLEAU_URL, "",
              "#DataAnalytics #BusinessIntelligence #Tableau #SQL #DataVisualization"]
    return "\n".join(lines) + "\n"


def build(root, rows, date, partial):
    out = Path(root) / "docs"
    out.mkdir(exist_ok=True)
    skills = []
    sp = Path(root) / "data" / "skills_latest.csv"
    if sp.exists():
        with open(sp, newline="", encoding="utf-8") as f:
            skills = list(csv.DictReader(f))
    (out / "index.html").write_text(index_html(rows, date, partial, skills), encoding="utf-8")
    (out / "latest.json").write_text(latest_json(rows, date, partial), encoding="utf-8")
    (out / "feed.xml").write_text(feed_xml(rows, date), encoding="utf-8")
    (out / "sitemap.xml").write_text(sitemap_xml(date), encoding="utf-8")
    (out / "robots.txt").write_text(robots_txt(), encoding="utf-8")
    (out / "post.txt").write_text(post_text(rows, date), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return out
