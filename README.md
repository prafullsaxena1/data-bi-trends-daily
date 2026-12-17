# Data & BI Trends, Daily

A public top 10 of what is trending in data, BI and analytics, rebuilt every day at 08:00 IST by GitHub Actions. Public sources only; no employer or client data.

By **Prafull Saxena** · [Tableau Public](https://public.tableau.com/app/profile/prafull.saxena1791/vizzes) · [LinkedIn](https://www.linkedin.com/in/prafull-saxena)

## Today

<!-- TOP10:START -->
**Top 10 on 2026-12-17**

| # | Trend | Source | Score |
|---|---|---|---|
| 1 | [AI undermines decades of research on effective problem solving](https://www.fast.ai/posts/2026-12-09-problem-finding/) | hackernews | 1.0 |
| 2 | [Redis confirms breach: 8.4 MB of backups from 26 customer databases taken](https://redis.io/blog/security-incident-redis-development-systems-122026/) | hackernews | 0.8084 |
| 3 | [doorlessai/explainer-video - Recreate the visual styles of 100+ viral YouTube 3D & animation channels (Vox, Kurzgesagt,](https://github.com/doorlessai/explainer-video) | github | 0.8 |
| 4 | [Show HN: I'm 80 and built a wisdom playground with AI](https://wisdomtable.ai/) | hackernews | 0.7411 |
| 5 | [Stack Overflow tag: sql (3 questions in 7 days, +0% vs prior week)](https://stackoverflow.com/questions/tagged/sql) | stackoverflow | 0.7 |
| 6 | [What's using all my System Data on iOS?](https://sebastian.io/blog/tracking-ios-storage-system-data) | hackernews | 0.6444 |
| 7 | [contrastdata/lakeserve - Ultrafast, realtime SQL engine for Apache Iceberg. Faster than ClickHouse, DuckDB and Snow](https://github.com/contrastdata/lakeserve) | github | 0.5274 |
| 8 | [GeeseLabs/goosedb - Analytical SQL engine in Rust with native .goose columnar format and Apache Iceberg suppor](https://github.com/GeeseLabs/goosedb) | github | 0.4741 |
| 9 | [stackblitz/query-new - query: open source analytics agent](https://github.com/stackblitz/query-new) | github | 0.4428 |
| 10 | [Stack Overflow tag: pandas (1 questions in 7 days, -50% vs prior week)](https://stackoverflow.com/questions/tagged/pandas) | stackoverflow | 0.1 |
<!-- TOP10:END -->

## How the ranking works

Sources (official public APIs): GitHub repository search (new repos in data/BI topics, last 30 days), Hacker News (stories from the last 24 hours), DEV Community (top articles of the week in data and BI tags).

`score = 0.4 x attention + 0.3 x breadth + 0.3 x momentum`, each part scaled 0 to 1:
- attention: stars, points or question count, log-scaled within its source
- breadth: how many sources mention the same topic today
- momentum: growth per day (GitHub, Hacker News) or reactions per day (DEV)

Rules: minimum signal (GitHub 5 stars, Hacker News 10 points, DEV 5 reactions); Hacker News hits must contain a data/BI word in the title, duplicate URLs removed, at most 4 items per source in the top 10. Every drop is printed in the run log. "Trending" here is this score, not an official ranking.

## Files

| File | Content |
|---|---|
| `data/latest.csv` | today's top 10 |
| `data/history.csv` | every day's top 10, for trend charts |
| `data/run_log.csv` | per-run counts, failed sources, drops |

Run locally: `python3 -m unittest discover -s tests` then `python3 -m src.run --dry-run` (Python 3.9+, standard library only; Sheets upload needs `google-auth` and `requests`).

License: MIT.
