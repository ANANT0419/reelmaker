"""Competitor / trend tracker (owner, Dec 22: "study what big channels are targeting ... and come right beside them").

Reads config/competitors.yaml, and for each channel: its new Shorts (<= 3 min) from the last 7 days, their views
per hour against that channel's own median (breakouts), and words that several channels used this week (clusters).
Writes status/competitors.json and status/competitors.md. YouTube Data API only (channels, playlistItems, videos:
1 unit each, ~3 per channel; no search.list). Runs on GitHub (competitors.yml); no Claude usage.
"""
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

from reelmaker.trends import _yt, _yt_token, excluded, load_input

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "competitors.yaml"
OUT_JSON = ROOT / "status" / "competitors.json"
OUT_MD = ROOT / "status" / "competitors.md"
DAYS, SHORT_S, BREAKOUT_X = 7, 180, 3.0
HINDI_WEIGHT, SHORTLIST = 0.5, 12   # owner, Dec 22: English/US first; Hindi channels only feed topics
STOP = set("""a an the of to in on at for and or is are was were be been it its this that these those with from by as
why how what who when where which did does do you your i we our my me he she they them his her their not no yes
can will would could should into out up down over under about than then so but if just only most more very all any
one two three new first last world shorts short facts fact video ever never really s t like vs""".split())


def _dur(iso: str) -> int:
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def _channel(tok: str, ref: str) -> dict | None:
    q = {"id": ref} if ref.startswith("UC") else {"forHandle": "@" + ref.lstrip("@")}
    r = _yt("channels", tok, part="snippet,contentDetails,statistics", **q)
    it = (r or {}).get("items") or []
    return it[0] if it else None


def _recent(tok: str, uploads: str, now: datetime) -> list[dict]:
    r = _yt("playlistItems", tok, part="contentDetails", playlistId=uploads, maxResults=50) or {}
    ids = [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    if not ids:
        return []
    v = _yt("videos", tok, part="snippet,contentDetails,statistics", id=",".join(ids)) or {}
    out = []
    for i in v.get("items", []):
        if _dur(i["contentDetails"].get("duration")) > SHORT_S:
            continue
        pub = datetime.fromisoformat(i["snippet"]["publishedAt"].replace("Z", "+00:00"))
        hours = max((now - pub).total_seconds() / 3600, 1)
        views = int(i["statistics"].get("viewCount", 0))
        out.append({"id": i["id"], "title": i["snippet"]["title"], "published": i["snippet"]["publishedAt"],
                    "hours": round(hours), "views": views, "vph": round(views / hours, 1),
                    "url": f"https://youtube.com/shorts/{i['id']}"})
    return out


def words(title: str) -> set[str]:
    t = re.sub(r"#\w+", " ", title.lower())
    return {w for w in re.findall(r"[a-z\u0900-\u097f]{3,}", t) if w not in STOP}


def run(now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    tok = _yt_token()
    if not tok:
        return {"error": "needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN"}
    cfg = yaml.safe_load(CONFIG.read_text())
    trend_cfg = load_input()
    chans, missing, week = [], [], []
    for c in cfg.get("channels", []):
        ch = _channel(tok, str(c["handle"]))
        if not ch:
            missing.append(c["handle"]); continue
        shorts = _recent(tok, ch["contentDetails"]["relatedPlaylists"]["uploads"], now)
        med = statistics.median([s["vph"] for s in shorts]) if shorts else 0
        new = [s for s in shorts if s["hours"] <= DAYS * 24]
        for s in new:
            s.update(channel=ch["snippet"]["title"], handle=c["handle"], genre=c.get("genre", ""), lang=c.get("lang", "en"),
                     x_median=round(s["vph"] / med, 1) if med else None, excluded=excluded(s["title"], trend_cfg))
        week += new
        chans.append({"handle": c["handle"], "name": ch["snippet"]["title"], "genre": c.get("genre", ""),
                      "subscribers": int(ch["statistics"].get("subscriberCount", 0) or 0),
                      "shorts_seen": len(shorts), "new_7d": len(new), "median_vph": round(med, 1)})
    by_word = defaultdict(set)
    for s in week:
        if not s["excluded"]:
            for w in words(s["title"]):
                by_word[w].add(s["channel"])
    clusters = sorted(([w, sorted(cs)] for w, cs in by_word.items() if len(cs) >= 3), key=lambda x: -len(x[1]))[:25]
    breakouts = sorted((s for s in week if (s["x_median"] or 0) >= BREAKOUT_X and not s["excluded"]),
                       key=lambda s: -(s["x_median"] or 0))[:25]
    top = sorted((s for s in week if not s["excluded"]), key=lambda s: -s["vph"])[:25]
    def score(s):   # how far it beat its own channel, then raw speed; Hindi channels count half
        return ((s["x_median"] or 0) + s["vph"] / 20_000) * (HINDI_WEIGHT if s.get("lang") == "hi" else 1)
    shortlist = sorted((s for s in week if not s["excluded"] and ((s["x_median"] or 0) >= BREAKOUT_X or s["vph"] >= 20_000)),
                       key=lambda s: -score(s))[:SHORTLIST]
    return {"at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "channels": chans, "not_found": missing, "shortlist": shortlist,
            "breakouts": breakouts, "top_vph": top, "clusters": clusters, "new_shorts_7d": len(week),
            "_about": "reelmaker/competitors.py: big channels' Shorts of the last 7 days; breakout = views/hour "
                      f">= {BREAKOUT_X}x the channel's median over its last 50 uploads (a rough bar: newer videos "
                      "earn faster per hour). clusters = words in 3+ channels' titles this week."}


def markdown(r: dict) -> str:
    if r.get("error"):
        return f"# Competitor tracker\n\nNot run: {r['error']}\n"
    L = [f"# Competitor tracker ({r['at']})", "",
         f"{len(r['channels'])} channels, {r['new_shorts_7d']} new Shorts in 7 days. Data: status/competitors.json.", "",
         "## Shortlist: pick by number (the owner picks; only picked ones are scripted)",
         "English for a US/English audience first; Hindi channels count half. The trend chat adds our title and angle in",
         "status/shortlist.md only for the numbers the owner picks; 'post by' = 4 days after the competitor posted.", ""]
    for n, s in enumerate(r.get("shortlist", []), 1):
        L.append(f"{n}. **{s['title']}** ({s['channel']}, {s['genre']}{', Hindi' if s.get('lang') == 'hi' else ''}): "
                 f"{s['views']:,} views in {s['hours']} h, {s['vph']:,.0f}/h"
                 + (f", {s['x_median']}x its median" if s.get('x_median') else "")
                 + f" · post by {(datetime.fromisoformat(s['published'].replace('Z', '+00:00')) + timedelta(days=4)):%b %d} · {s['url']}")
    L += ["",
         "## Breakouts (views/hour vs the channel's own median)"]
    L += [f"- **{s['x_median']}x** {s['channel']}: [{s['title']}]({s['url']}) · {s['views']:,} views in {s['hours']} h"
          for s in r["breakouts"][:12]] or ["- none this week"]
    L += ["", "## Fastest new Shorts (views/hour)"]
    L += [f"- {s['vph']:,.0f}/h {s['channel']}: [{s['title']}]({s['url']})" for s in r["top_vph"][:10]]
    L += ["", "## Words several channels used this week"]
    L += [f"- **{w}** ({len(cs)}): {', '.join(cs)}" for w, cs in r["clusters"][:12]] or ["- none"]
    if r["not_found"]:
        L += ["", "## Not found (fix the handle in config/competitors.yaml)", "- " + ", ".join(r["not_found"])]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    r = run()
    OUT_JSON.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n")
    OUT_MD.write_text(markdown(r))
    print(markdown(r))
    sys.exit(1 if r.get("error") else 0)
