"""Pull YouTube stats for every reel we uploaded into private/status/stats.json (daily, .github/workflows/stats.yml).

Two sources:
  - YouTube Data API (videos.list): live views, likes, comments, privacy, scheduled time. Needs the token
    to have the `youtube` (or `youtube.readonly`) scope; upload-only tokens see nothing.
  - YouTube Analytics API (reports): views, watch time, average view duration and percentage viewed,
    shares, subscribers gained, per video. Needs `yt-analytics.readonly` and the "YouTube Analytics API"
    enabled in the Google Cloud project. Analytics lags about 2 days.

Shorts-only numbers in Studio ("viewed vs swiped away", "shown in feed") are not in the public API.

  python -m reelmaker.stats            write private/status/stats.json
  python -m reelmaker.stats --check    say which scopes the token has, write nothing
"""
import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

from reelmaker import private
from reelmaker.upload import env, yt_token

ROOT = Path(__file__).resolve().parent.parent
OUT = private.STATUS / "stats.json"
METRICS = ["views", "estimatedMinutesWatched", "averageViewDuration", "averageViewPercentage",
           "likes", "comments", "shares", "subscribersGained", "subscribersLost"]


def our_videos() -> dict[str, str]:
    """video id -> episode id, from episodes/uploads/*.json."""
    out = {}
    for f in sorted((ROOT / "episodes" / "uploads").glob("*.json")):
        vid = (json.loads(f.read_text()).get("youtube") or {}).get("id")
        if vid:
            out[vid] = f.stem
    return out


def scopes(tok: str) -> set[str]:
    r = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"access_token": tok}, timeout=30).json()
    return set((r.get("scope") or "").split())


def data_api(tok: str, ids: list[str]) -> dict[str, dict]:
    out = {}
    for i in range(0, len(ids), 50):
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=30,
                         headers={"Authorization": f"Bearer {tok}"},
                         params={"part": "snippet,statistics,status,contentDetails", "id": ",".join(ids[i:i + 50])})
        r.raise_for_status()
        for it in r.json().get("items", []):
            st, sn = it.get("statistics", {}), it.get("snippet", {})
            out[it["id"]] = {
                "title": sn.get("title"), "published": sn.get("publishedAt"),
                "privacy": it.get("status", {}).get("privacyStatus"),
                "publish_at": it.get("status", {}).get("publishAt"),
                "duration": it.get("contentDetails", {}).get("duration"),
                **{k: int(st[k]) for k in ("viewCount", "likeCount", "commentCount") if k in st}}
    return out


def analytics_api(tok: str, ids: list[str]) -> dict[str, dict]:
    out = {}
    for i in range(0, len(ids), 200):
        r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                         headers={"Authorization": f"Bearer {tok}"},
                         params={"ids": "channel==MINE", "startDate": "2026-01-01", "endDate": date.today().isoformat(),
                                 "metrics": ",".join(METRICS), "dimensions": "video",
                                 "filters": "video==" + ",".join(ids[i:i + 200]), "maxResults": 200})
        if r.status_code == 403:
            raise PermissionError(r.text[:300])
        r.raise_for_status()
        j = r.json()
        cols = [h["name"] for h in j.get("columnHeaders", [])]
        for row in j.get("rows", []):
            d = dict(zip(cols, row))
            out[d.pop("video")] = d
    return out


def countries(tok: str, vid: str | None = None, top: int = 5) -> list[list]:
    """[[country, views], ...] top countries by views, for one video or (vid=None) the whole channel.
    Owner, Dec 11: about half the audience is US, so see which topics the US half watches."""
    p = {"ids": "channel==MINE", "startDate": "2026-01-01", "endDate": date.today().isoformat(),
         "metrics": "views", "dimensions": "country", "sort": "-views", "maxResults": top}
    if vid:
        p["filters"] = "video==" + vid
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                     headers={"Authorization": f"Bearer {tok}"}, params=p)
    r.raise_for_status()
    return r.json().get("rows", [])


def sources(tok: str, vid: str) -> dict:
    """{traffic source: views} for one video (SHORTS = the Shorts feed). The API has no Shorts-feed
    impressions ("Shown in feed" is Studio-only), so SHORTS views are the closest measure of feed testing."""
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                     headers={"Authorization": f"Bearer {tok}"},
                     params={"ids": "channel==MINE", "startDate": "2026-01-01", "endDate": date.today().isoformat(),
                             "metrics": "views", "dimensions": "insightTrafficSourceType", "filters": "video==" + vid})
    r.raise_for_status()
    return {row[0]: row[1] for row in r.json().get("rows", [])}


def channel_stats(tok: str) -> dict:
    """The channel's own totals (what Studio shows), live: viewCount, subscriberCount, videoCount."""
    r = requests.get("https://www.googleapis.com/youtube/v3/channels", timeout=30,
                     headers={"Authorization": f"Bearer {tok}"}, params={"part": "statistics", "mine": "true"})
    r.raise_for_status()
    items = r.json().get("items", [])
    st = items[0]["statistics"] if items else {}
    return {k: int(st[k]) for k in ("viewCount", "subscriberCount", "videoCount") if k in st}


def channel_days(tok: str, days: int = 14) -> list[list]:
    """[[date, views], ...] channel views per day from Analytics (about 2 days behind)."""
    start = (date.today() - timedelta(days=days)).isoformat()
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                     headers={"Authorization": f"Bearer {tok}"},
                     params={"ids": "channel==MINE", "startDate": start, "endDate": date.today().isoformat(),
                             "metrics": "views", "dimensions": "day", "sort": "day"})
    r.raise_for_status()
    return r.json().get("rows", [])


def main() -> int:
    env("YT_REFRESH_TOKEN")
    tok = yt_token()
    have = scopes(tok)
    can_data = bool(have & {"https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.readonly",
                            "https://www.googleapis.com/auth/youtube.force-ssl"})
    can_an = "https://www.googleapis.com/auth/yt-analytics.readonly" in have
    print("token scopes:", " ".join(sorted(s.rsplit("/", 1)[-1] for s in have)) or "?")
    print("video stats:", "yes" if can_data else "NO (needs the youtube scope)")
    print("analytics:", "yes" if can_an else "NO (needs yt-analytics.readonly)")
    if "--check" in sys.argv:
        return 0
    if not (can_data or can_an):
        print("nothing to fetch with this token; see docs/07-pipeline.md (YouTube setup step 4)")
        return 0   # not a failure: waiting for the owner to re-authorise
    private.need()
    vids = our_videos()
    ids = list(vids)
    live = data_api(tok, ids) if can_data else {}
    an, an_err = {}, None
    if can_an:
        try:
            an = analytics_api(tok, ids)
        except (PermissionError, requests.HTTPError) as e:
            an_err = str(e)[:300]
            print("analytics failed:", an_err, "(is the YouTube Analytics API enabled in the Cloud project?)")
    chan, chan_days = {}, []
    if can_data:
        try:
            chan = channel_stats(tok)
            private.say("channel:", chan)
        except requests.HTTPError as e:
            print("channel stats failed:", str(e)[:200])
    if can_an and not an_err:
        try:
            chan_days = channel_days(tok)
        except requests.HTTPError as e:
            print("channel days failed:", str(e)[:200])
    by_country, chan_countries = {}, []
    if can_an and not an_err:
        try:
            chan_countries = countries(tok, top=10)
            for vid in ids:
                if (live.get(vid, {}).get("viewCount") or 0) >= 20:
                    by_country[vid] = countries(tok, vid)
        except requests.HTTPError as e:
            print("country split failed:", str(e)[:200])
    by_source = {}
    if can_an and not an_err:
        try:
            for vid in ids:
                if live.get(vid, {}).get("privacy") == "public":
                    by_source[vid] = sources(tok, vid)
        except requests.HTTPError as e:
            print("traffic sources failed:", str(e)[:200])
    rows = []
    for vid, ep in vids.items():
        if vid in by_source:
            live.setdefault(vid, {})["sources"] = by_source[vid]
        if vid in by_country and vid in an:
            an[vid]["countries"] = by_country[vid]
        rows.append({"episode": ep, "video": vid, "url": f"https://youtube.com/shorts/{vid}",
                     **live.get(vid, {}), **({"analytics": an[vid]} if vid in an else {})})
    rows.sort(key=lambda r: r["episode"])
    OUT.write_text(json.dumps({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "has": {"video_stats": can_data, "analytics": can_an and not an_err},
                               "analytics_error": an_err, "note": "analytics lag about 2 days",
                               "countries": chan_countries,
                               "channel": chan, "channel_days": chan_days,
                               "videos": rows}, indent=1) + "\n")
    hist = OUT.parent / "stats-history.jsonl"   # one compact line per run: views over time (reelmaker/titletest.py)
    with hist.open("a") as f:
        f.write(json.dumps({"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "channel": chan,
                            "v": {r["episode"]: r.get("viewCount") for r in rows if r.get("privacy") == "public"}}) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} videos, {len(live)} with live stats, {len(an)} with analytics")
    for r in rows:
        a = r.get("analytics", {})
        private.say(f"  {r['episode']} {r.get('viewCount', '-'):>7} views  {a.get('averageViewPercentage', '-')}% viewed  "
              f"{r.get('privacy', '?'):8} {(r.get('title') or '')[:50]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
