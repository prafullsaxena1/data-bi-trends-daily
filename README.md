# Data & BI Trends, Daily

A public top 10 of what is trending in data, BI and analytics, rebuilt every day at 08:00 IST by GitHub Actions. Public sources only; no employer or client data.

By **Prafull Saxena** · [Tableau Public](https://public.tableau.com/app/profile/prafull.saxena1791/vizzes) · [LinkedIn](https://www.linkedin.com/in/prafull-saxena)

## Today

<!-- TOP10:START -->
Run `python -m src.run` to fill this table.
<!-- TOP10:END -->

## How the ranking works

Sources (official public APIs): GitHub repository search (new repos in data/BI topics, last 30 days), Hacker News (stories from the last 24 hours), Stack Overflow (question counts per tag, 7 days vs the prior 7 days).

`score = 0.4 x attention + 0.3 x breadth + 0.3 x momentum`, each part scaled 0 to 1:
- attention: stars, points or question count, log-scaled within its source
- breadth: how many sources mention the same topic today
- momentum: growth per day (GitHub, Hacker News) or week-over-week change (Stack Overflow)

Rules: minimum signal (GitHub 5 stars, Hacker News 10 points), duplicate URLs removed, at most 4 items per source in the top 10. Every drop is printed in the run log. "Trending" here is this score, not an official ranking.

## Files

| File | Content |
|---|---|
| `data/latest.csv` | today's top 10 |
| `data/history.csv` | every day's top 10, for trend charts |
| `data/run_log.csv` | per-run counts, failed sources, drops |

Run locally: `python3 -m unittest discover -s tests` then `python3 -m src.run --dry-run` (Python 3.9+, standard library only; Sheets upload needs `google-auth` and `requests`).

License: MIT.
