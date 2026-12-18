"""Transparent scoring: score = 0.4*attention + 0.3*breadth + 0.3*momentum (all 0..1).

attention : points (stars / HN points / SO question count), log-scaled, min-max within the source
breadth   : distinct sources that mention the same topic today / number of sources that worked
momentum  : points per day (GitHub, HN) or reactions per day (DEV),
            clipped to >=0 and min-max scaled within the source
Minimum signal (items below are dropped and logged): GitHub >=5 stars, Hacker News >=10 points.
Diversity cap: at most 5 items (backfilled past the cap if fewer than 10 remain) per source in the top 10.
"""
import math
from collections import defaultdict

MIN_POINTS = {"github": 5, "hackernews": 10, "devto": 5}
MAX_PER_SOURCE = 5
W_ATT, W_BRD, W_MOM = 0.4, 0.3, 0.3


def _scale(vals):
    lo, hi = min(vals), max(vals)
    if hi == lo:
        return [1.0 if hi > 0 else 0.0 for _ in vals]
    return [(v - lo) / (hi - lo) for v in vals]


def score_items(items, working_sources):
    """Return (ranked_items, drops) where drops is a list of (reason, title)."""
    drops, kept = [], []
    for it in items:
        if it.get("spam"):
            drops.append(("suspected spam repo: " + it["spam"].split(" with")[0].split(" '")[0], it["title"]))
        elif it["points"] < MIN_POINTS.get(it["source"], 1):
            drops.append(("below minimum signal", it["title"]))
        else:
            kept.append(dict(it))
    # de-duplicate by url (keep the highest points)
    best = {}
    for it in kept:
        u = it["url"]
        if u in best:
            drops.append(("duplicate url", it["title"]))
            if it["points"] <= best[u]["points"]:
                continue
        best[u] = it
    kept = list(best.values())
    by_src = defaultdict(list)
    for it in kept:
        by_src[it["source"]].append(it)
    for _src, lst in by_src.items():
        att = _scale([math.log1p(i["points"]) for i in lst])
        mom = _scale([max(i["momentum"], 0.0) for i in lst])
        for i, a, m in zip(lst, att, mom):
            i["_att"], i["_mom"] = a, m
    topic_sources = defaultdict(set)
    for it in kept:
        if it["topic"]:
            topic_sources[it["topic"]].add(it["source"])
    n_src = max(len(working_sources), 1)
    for it in kept:
        brd = len(topic_sources.get(it["topic"], {it["source"]})) / float(n_src)
        it["score"] = round(W_ATT * it["_att"] + W_BRD * min(brd, 1.0) + W_MOM * it["_mom"], 4)
    kept.sort(key=lambda x: (-x["score"], -x["points"], x["title"]))
    top, count, over = [], defaultdict(int), []
    for it in kept:
        if len(top) == 10:
            break
        if count[it["source"]] >= MAX_PER_SOURCE:
            over.append(it)
            continue
        count[it["source"]] += 1
        top.append(it)
    for it in over:  # backfill so the list reaches 10 when candidates exist
        if len(top) == 10:
            drops.append(("source cap (max %d in top 10)" % MAX_PER_SOURCE, it["title"]))
            continue
        top.append(it)
    top.sort(key=lambda x: (-x["score"], -x["points"], x["title"]))
    for rank, it in enumerate(top, 1):
        it["rank"] = rank
    return top, drops
