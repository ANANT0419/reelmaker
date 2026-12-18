"""Question vs statement titles (docs/15-growth.md §11 rule 7, owner yes Dec 12).

Views at 24 h after going public, interpolated from status/stats-history.jsonl (one line per stats run),
grouped by title form: question (title ends in "?") or statement. Compares the medians.

  python -m reelmaker.titletest            episodes 0062 and up (batch 8 on)
  python -m reelmaker.titletest 0062 0075  a range of episode ids
"""
import json
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AT = timedelta(hours=24)


def _t(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def views_at(hist, ep, t):
    pts = sorted((_t(h["at"]), h["v"][ep]) for h in hist if h["v"].get(ep) is not None)
    before = [p for p in pts if p[0] <= t]
    after = [p for p in pts if p[0] >= t]
    if not before or not after:
        return None
    (t0, v0), (t1, v1) = before[-1], after[0]
    if t1 == t0:
        return v0
    return v0 + (v1 - v0) * (t - t0) / (t1 - t0)


def main(lo="0062", hi="9999"):
    stats = json.loads((ROOT / "status" / "stats.json").read_text())
    hp = ROOT / "status" / "stats-history.jsonl"
    hist = [json.loads(l) for l in hp.read_text().splitlines() if l.strip()] if hp.exists() else []
    groups = {"question": [], "statement": []}
    for v in stats["videos"]:
        ep = v["episode"]
        if not (lo <= ep <= hi) or v.get("privacy") != "public" or not v.get("published"):
            continue
        title = (v.get("title") or "").replace("#Shorts", "").strip()
        n = views_at(hist, ep, _t(v["published"]) + AT)
        kind = "question" if title.endswith("?") else "statement"
        print(f"{ep} {kind:9} {'—' if n is None else round(n):>6}  {title}")
        if n is not None:
            groups[kind].append(n)
    for k, xs in groups.items():
        print(f"{k}: n={len(xs)} median at 24 h = {statistics.median(xs):.0f}" if xs else f"{k}: no 24 h data yet")
    if groups["question"] and groups["statement"]:
        r = statistics.median(groups["question"]) / max(statistics.median(groups["statement"]), 1)
        print(f"question / statement = {r:.2f}x " + ("(no clear difference: under 1.5x either way)" if 1 / 1.5 < r < 1.5 else ""))


if __name__ == "__main__":
    main(*sys.argv[1:3])
