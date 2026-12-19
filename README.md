# Data & BI Trends, Daily

A public top 10 of what is trending in data, BI and analytics, rebuilt every day at 08:00 IST by GitHub Actions. Public sources only; no employer or client data.

By **Prafull Saxena** · [Live site](https://prafullsaxena1.github.io/data-bi-trends-daily/) · [Live Tableau viz](https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBITrendsDaily/Top10today) · [Kaggle dataset](https://www.kaggle.com/datasets/prafullsdata/data-bi-trends-daily) · [Kaggle notebook](https://www.kaggle.com/code/prafullsdata/data-bi-trends-daily-top-10) · [LinkedIn](https://www.linkedin.com/in/prafull-saxena)

## Today

<!-- TOP10:START -->
**Top 10 on 2026-12-19**

| # | Trend | Source | Score |
|---|---|---|---|
| 1 | [contrastdata/lakeserve - Ultrafast, realtime SQL engine for Apache Iceberg. Faster than ClickHouse, DuckDB and Snow](https://github.com/contrastdata/lakeserve) | github | 0.8858 |
| 2 | [stackblitz/query-new - query: open source analytics agent](https://github.com/stackblitz/query-new) | github | 0.8417 |
| 3 | [ClickHouse: Add the `KDB` table engine and the `kdb` table function](https://github.com/ClickHouse/ClickHouse/pull/140426) | hackernews | 0.8 |
| 4 | [One PostgreSQL Table. From 100 to 1 Billion Requests per Second.](https://dev.to/adamthedeveloper/one-postgresql-table-from-100-to-1-billion-requests-per-second-57cl) | devto | 0.75 |
| 5 | [hugues31/duckpad - The data transformation tool the open-source community deserves.  Build visual DuckDB pipe](https://github.com/hugues31/duckpad) | github | 0.7272 |
| 6 | [Postgres Is Healthy. Can My Agent Use Its Database Yet?](https://dev.to/gde/postgres-is-healthy-can-my-agent-use-its-database-yet-3133) | devto | 0.717 |
| 7 | [Deploy an Express app with PostgreSQL then verify the deployment](https://dev.to/robertpaschal/deploy-an-express-app-with-postgresql-then-verify-the-deployment-4e6) | devto | 0.6695 |
| 8 | [GeeseLabs/goosedb - Analytical SQL engine in Rust with native .goose columnar format and Apache Iceberg suppor](https://github.com/GeeseLabs/goosedb) | github | 0.655 |
| 9 | [duskly-jpg/data-agent - 业务 DataAgent：自然语言问数 → 自动出 SQL 和结论；四道闸+三裁判把 LLM 幻觉治理做实（ODS→ADS 分层 + 10 指标口径收口，零凭证可跑）](https://github.com/duskly-jpg/data-agent) | github | 0.6303 |
| 10 | [Can Athena Write to an S3 Tables Table While PutRows Keeps Streaming into It? I Tested It](https://dev.to/aws-builders/can-athena-write-to-an-s3-tables-table-while-putrows-keeps-streaming-into-it-i-tested-it-4fmi) | devto | 0.4132 |
<!-- TOP10:END -->

## How the ranking works

Sources (official public APIs): GitHub repository search (new repos in data/BI topics, last 30 days), Hacker News (stories from the last 24 hours), DEV Community (top articles of the week in data and BI tags).

`score = 0.4 x attention + 0.3 x breadth + 0.3 x momentum`, each part scaled 0 to 1:
- attention: stars, points or question count, log-scaled within its source
- breadth: how many sources mention the same topic today
- momentum: growth per day (GitHub, Hacker News) or reactions per day (DEV)

Rules: minimum signal (GitHub 5 stars, Hacker News 10 points, DEV 5 reactions); Hacker News hits must contain a data/BI word in the title, duplicate URLs removed, at most 4 items per source in the top 10. Every drop is printed in the run log. "Trending" here is this score, not an official ranking.

## Skills demand

A second daily snapshot counts which data and BI skills job posts ask for: the monthly Hacker News "Who is hiring?" thread and the latest jobs from the free [Arbeitnow](https://www.arbeitnow.com) job-board API (Germany/EU). Only aggregate counts are published. Data: `data/skills_latest.csv`, `data/skills_history.csv`; Kaggle: [Data & BI Skills Demand Daily](https://www.kaggle.com/datasets/prafullsdata/data-bi-skills-demand). Live chart: [Tableau Public](https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBISkillsDemandWhatToLearnNext/Sheet1). Job data via Arbeitnow.

## Files

| File | Content |
|---|---|
| `data/latest.csv` | today's top 10 |
| `data/history.csv` | every day's top 10, for trend charts |
| `data/run_log.csv` | per-run counts, failed sources, drops |

Run locally: `python3 -m unittest discover -s tests` then `python3 -m src.run --dry-run` (Python 3.9+, standard library only; Sheets upload needs `google-auth` and `requests`).

License: MIT.
