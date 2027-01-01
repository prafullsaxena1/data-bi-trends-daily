# Data & BI Trends, Daily

A public top 10 of what is trending in data, BI and analytics, rebuilt every day at 08:00 IST by GitHub Actions. Public sources only; no employer or client data.

By **Prafull Saxena** · [Live site](https://prafullsaxena1.github.io/data-bi-trends-daily/) · [Live Tableau viz](https://public.tableau.com/app/profile/prafull.saxena1791/viz/DataBITrendsDaily/Top10today) · [Kaggle dataset](https://www.kaggle.com/datasets/prafullsdata/data-bi-trends-daily) · [Kaggle notebook](https://www.kaggle.com/code/prafullsdata/data-bi-trends-daily-top-10) · [LinkedIn](https://www.linkedin.com/in/prafull-saxena)

## Today

<!-- TOP10:START -->
**Top 10 on 2027-01-01**

| # | Trend | Source | Score |
|---|---|---|---|
| 1 | [contrastdata/lakeserve - Ultrafast, realtime SQL engine for Apache Iceberg. Faster than ClickHouse, DuckDB and Snow](https://github.com/contrastdata/lakeserve) | github | 0.8146 |
| 2 | [How Postgres Gets Developed](https://www.snowflake.com/en/blog/engineering/how-postgres-actually-gets-built/) | hackernews | 0.8 |
| 3 | [I Optimized My Database. Then PostgreSQL Made Me Ask Better Questions.](https://dev.to/sneha_kumari/i-optimized-my-database-then-postgresql-made-me-ask-better-questions-10pd) | devto | 0.7537 |
| 4 | [DamienDrash/ferris-idea - Open-source IDE written in Rust with a built-in SQL client and an MCP server for AI coding](https://github.com/DamienDrash/ferris-idea) | github | 0.6959 |
| 5 | [Healthcare-AI-Guy/openpipe-health-data-pipeline - Open-source US healthcare data infrastructure. Build 108 DuckDB tables from CMS and other](https://github.com/Healthcare-AI-Guy/openpipe-health-data-pipeline) | github | 0.6853 |
| 6 | [LALUARIFTA/dashboard-vitalix-health-record - Vitalix — health dashboard template built with vanilla JavaScript, Tailwind CSS and Chart.](https://github.com/LALUARIFTA/dashboard-vitalix-health-record) | github | 0.6833 |
| 7 | [stackblitz/query-new - query: open source analytics agent](https://github.com/stackblitz/query-new) | github | 0.6762 |
| 8 | [My SQL Query Took 121ms. Why Did Node.js Take 1,465ms?](https://dev.to/taqui/my-sql-query-took-121ms-why-did-nodejs-take-1465ms-23l9) | devto | 0.6762 |
| 9 | [Mass and Energy in Quantum Physics](https://dev.to/qp/mass-and-energy-in-quantum-physics-57ii) | devto | 0.6235 |
| 10 | [They Say Half the Work of Reporting Is Writing SQL? Then This Is the Productivity Tool](https://dev.to/esproc_spl/they-say-half-the-work-of-reporting-is-writing-sql-then-this-is-the-productivity-tool-3898) | devto | 0.4757 |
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
