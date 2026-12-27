"""Double-down rule (owner yes, Dec 11; docs/20-breakout.md §6 #2, docs/15-growth.md).

When a reel breaks out (views >= MULTIPLE x the channel's typical reel, while it is under 48 h old),
the pipeline adds up to 3 follow-up reels on the same place / person / myth in the same format, public in
special slots within 48 h of the breakout. This module only DETECTS and records; the pipeline tick
researches and builds the follow-ups (docs/14-continuous.md, step 0b) as trend specials
(`special: true`, `followup_of: "<id>"`), which go public in the special slots and never move the
regular queue.

Baseline ("typical reel"): the median views of public reels that are 24 h to 10 days old and got at
least 5 views (the zero-view distribution failures are left out so they don't drag it down). It uses
current views, which slightly overstates a 24-h median, so the trigger errs on the strict side.

  python -m reelmaker.doubledown check   read private/status/stats.json, record new breakouts in
                                         private/status/doubledown.json, push a phone alert for each
  python -m reelmaker.doubledown list    show breakouts and their follow-ups
"""
import json
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from reelmaker import private

ROOT = Path(__file__).resolve().parent.parent
STATS = private.STATUS / "stats.json"
OUT = private.STATUS / "doubledown.json"
MULTIPLE = 5.0
WINDOW = timedelta(hours=48)
MAX_FOLLOWUPS = 3
MIN_BASELINE_REELS = 5


def _t(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load() -> dict:
    return json.loads(OUT.read_text()) if OUT.exists() else {"_about": __doc__.split("\n\n")[0], "hits": []}


def followups_of_any() -> set[str]:
    """Episode ids that are themselves follow-ups (a follow-up's success doesn't trigger another round)."""
    out = set()
    for f in (ROOT / "episodes").glob("[0-9][0-9][0-9][0-9]-*.yaml"):
        if "followup_of:" in f.read_text():
            out.add(f.name[:4])
    return out


def detect(stats: dict, now: datetime | None = None) -> tuple[float | None, list[dict]]:
    at = _t(stats["at"])
    now = now or at
    vids = [v for v in stats.get("videos", []) if v.get("privacy") == "public" and v.get("published")
            and v.get("viewCount") is not None]
    base = [v["viewCount"] for v in vids
            if timedelta(hours=24) <= at - _t(v["published"]) <= timedelta(days=10) and v["viewCount"] >= 5]
    if len(base) < MIN_BASELINE_REELS:
        return None, []
    median = statistics.median(base)
    skip = followups_of_any()
    hits = []
    for v in vids:
        age = at - _t(v["published"])
        if age <= WINDOW and v["episode"] not in skip and v["viewCount"] >= MULTIPLE * median:
            hits.append({"episode": v["episode"], "title": v.get("title"), "views": v["viewCount"],
                         "baseline": median, "multiple": round(v["viewCount"] / median, 1),
                         "published": v["published"], "detected": stats["at"],
                         "window_end": (_t(v["published"]) + WINDOW).strftime("%Y-%m-%dT%H:%M:%SZ"),
                         "max_followups": MAX_FOLLOWUPS, "followups": [], "claimed": None})
    return median, hits


def check() -> int:
    if not STATS.exists():
        print("no private/status/stats.json yet"); return 0
    stats = json.loads(STATS.read_text())
    median, hits = detect(stats)
    if median is None:
        print("double-down: not enough reels for a baseline yet"); return 0
    rec = load()
    known = {h["episode"] for h in rec["hits"]}
    rec["baseline"] = {"median_views": median, "at": stats["at"], "trigger": MULTIPLE * median}
    new = [h for h in hits if h["episode"] not in known]
    rec["hits"] = new + rec["hits"]
    OUT.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    private.say(f"double-down: baseline {median:.0f} views, trigger {MULTIPLE * median:.0f}; {len(new)} new breakout(s)")
    for h in new:
        private.say(f"  {h['episode']} {h['views']} views ({h['multiple']}x) {h['title']}")
        try:
            from reelmaker import notify
            notify.push(f"Breakout: {h['episode']}",
                        f"{h['title']} is doing far better than usual. "   # no numbers: the ntfy topic is public
                        f"The pipeline will add up to {MAX_FOLLOWUPS} follow-ups before {h['window_end']} UTC.",
                        priority="default", tags="chart_with_upwards_trend")
        except Exception as e:   # the alert is a courtesy; the record is what the tick reads
            print("  (no phone alert:", e, ")")
    return 0


def open_hits(now: datetime | None = None) -> list[dict]:
    """Breakouts still inside their window that need more follow-ups (what the tick works on)."""
    now = now or datetime.now(timezone.utc)
    return [h for h in load()["hits"]
            if _t(h["window_end"]) > now + timedelta(hours=6) and len(h["followups"]) < h["max_followups"]]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "check":
        sys.exit(check())
    elif cmd == "list":
        rec = load()
        print("baseline:", rec.get("baseline"))
        for h in rec["hits"]:
            print(f"{h['episode']} {h['multiple']}x  window to {h['window_end']}  follow-ups {h['followups']}  {h['title']}")
        print("open for the tick:", [h["episode"] for h in open_hits()])
    else:
        sys.exit(__doc__)
