# Data & BI Trends, Daily

A public top 10 of what is trending in data, BI and analytics, rebuilt every day at 08:00 IST by GitHub Actions. Public sources only; no employer or client data.

By **Prafull Saxena** · [Live site](https://prafullsaxena1.github.io/data-bi-trends-daily/) · [Live Tableau viz](https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBITrendsDaily/Top10today) · [Kaggle dataset](https://www.kaggle.com/datasets/prafullsdata/data-bi-trends-daily) · [Kaggle notebook](https://www.kaggle.com/code/prafullsdata/data-bi-trends-daily-top-10) · [LinkedIn](https://www.linkedin.com/in/prafull-saxena)

## Today

<!-- TOP10:START -->
**Top 10 on 2026-12-24**

| # | Trend | Source | Score |
|---|---|---|---|
| 1 | [contrastdata/lakeserve - Ultrafast, realtime SQL engine for Apache Iceberg. Faster than ClickHouse, DuckDB and Snow](https://github.com/contrastdata/lakeserve) | github | 1.0 |
| 2 | ["LLM-unassisted development for PostgreSQL is no longer viable"](https://www.postgresql.org/message-id/flat/CA%2BTgmoaX%3D51j7nyJkLpoy%2BnggcK%3DxP31v8Om9Ff_Pxo-Pzt7Lw%40mail.gmail.com#b377a445ba0f0ba791c1caa610fd1b20) | hackernews | 1.0 |
| 3 | [stackblitz/query-new - query: open source analytics agent](https://github.com/stackblitz/query-new) | github | 0.8846 |
| 4 | [GeeseLabs/goosedb - Analytical SQL engine in Rust with native .goose columnar format and Apache Iceberg suppor](https://github.com/GeeseLabs/goosedb) | github | 0.7686 |
| 5 | [duskly-jpg/data-agent - 业务 DataAgent：自然语言问数 → 自动出 SQL 和结论；四道闸+三裁判把 LLM 幻觉治理做实（ODS→ADS 分层 + 10 指标口径收口，零凭证可跑）](https://github.com/duskly-jpg/data-agent) | github | 0.7544 |
| 6 | [Healthcare-AI-Guy/openpipe-health-data-pipeline - Open-source US healthcare data infrastructure. Build 108 DuckDB tables from CMS and other](https://github.com/Healthcare-AI-Guy/openpipe-health-data-pipeline) | github | 0.7044 |
| 7 | [How to Run a Postgres Job Queue Alongside an Axum API](https://dev.to/encore/how-to-run-a-postgres-job-queue-alongside-an-axum-api-8pf) | devto | 0.699 |
| 8 | [Postgres Is Healthy. Can My Agent Use Its Database Yet?](https://dev.to/gde/postgres-is-healthy-can-my-agent-use-its-database-yet-3133) | devto | 0.5951 |
| 9 | [Deploy an Express app with PostgreSQL then verify the deployment](https://dev.to/robertpaschal/deploy-an-express-app-with-postgresql-then-verify-the-deployment-4e6) | devto | 0.5501 |
| 10 | [AWS Data Services I'd Stop Paying For in 2027](https://dev.to/aws-builders/aws-data-services-id-stop-paying-for-in-2027-2h2) | devto | 0.5029 |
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
