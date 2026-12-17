"""Top 10 trending in data, BI and analytics, from the daily dataset (public sources only)."""
import glob

import matplotlib.pyplot as plt
import pandas as pd

base = glob.glob("/kaggle/input/*/latest.csv")[0].rsplit("/", 1)[0]
latest = pd.read_csv(base + "/latest.csv")
history = pd.read_csv(base + "/history.csv", parse_dates=["date"])

print("Today:", latest["date"].iloc[0], "| days of history:", history["date"].nunique())
print(latest[["rank", "title", "source", "score"]].to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 5))
top = latest.sort_values("score")
ax.barh(top["title"].str.slice(0, 55), top["score"], color="#124E66")
ax.set_xlabel("score (0-1)")
ax.set_title("Data & BI trends: today's top %d" % len(top))
plt.tight_layout()
plt.savefig("top10.png", dpi=120)

mix = history.groupby("source").size().sort_values(ascending=False)
print("\nItems by source across all days:\n", mix.to_string())
