# Data & BI Trends, Daily

A public top 10 of what is trending in data, BI and analytics, rebuilt every day at 08:00 IST by GitHub Actions. Public sources only; no employer or client data.

By **Prafull Saxena** · [Live Tableau viz](https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBITrendsDaily/Top10today) · [Kaggle dataset](https://www.kaggle.com/datasets/prafullsdata/data-bi-trends-daily) · [Kaggle notebook](https://www.kaggle.com/code/prafullsdata/data-bi-trends-daily-top-10) · [LinkedIn](https://www.linkedin.com/in/prafull-saxena)

## Today

<!-- TOP10:START -->
**Top 9 on 2026-12-17** (partial: a source was unavailable)

| # | Trend | Source | Score |
|---|---|---|---|
| 1 | [doorlessai/explainer-video - Recreate the visual styles of 100+ viral YouTube 3D & animation channels (Vox, Kurzgesagt,](https://github.com/doorlessai/explainer-video) | github | 0.8 |
| 2 | [ClickHouse: Add the `KDB` table engine and the `kdb` table function](https://github.com/ClickHouse/ClickHouse/pull/140426) | hackernews | 0.8 |
| 3 | [The Table Found 1 Bad Row. The Graph Found 4.](https://dev.to/dannwaneri/the-table-found-1-bad-row-the-graph-found-4-3epp) | devto | 0.5396 |
| 4 | [contrastdata/lakeserve - Ultrafast, realtime SQL engine for Apache Iceberg. Faster than ClickHouse, DuckDB and Snow](https://github.com/contrastdata/lakeserve) | github | 0.4258 |
| 5 | [Can Athena Write to an S3 Tables Table While PutRows Keeps Streaming into It? I Tested It](https://dev.to/aws-builders/can-athena-write-to-an-s3-tables-table-while-putrows-keeps-streaming-into-it-i-tested-it-4fmi) | devto | 0.4 |
| 6 | [GeeseLabs/goosedb - Analytical SQL engine in Rust with native .goose columnar format and Apache Iceberg suppor](https://github.com/GeeseLabs/goosedb) | github | 0.3731 |
| 7 | [Kuberwastaken/leanvidhan - The Indian Constitution Lean Formalisation Project](https://github.com/Kuberwastaken/leanvidhan) | github | 0.3651 |
| 8 | [How Does AI-Written SQL Get Passed On?](https://dev.to/esproc_spl/how-does-ai-written-sql-get-passed-on-18jo) | devto | 0.3181 |
| 9 | [AI-Written SQL: Fast, Sure, But Would You Trust That Lump?](https://dev.to/esproc_spl/ai-written-sql-fast-sure-but-would-you-trust-that-lump-5e03) | devto | 0.2638 |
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
