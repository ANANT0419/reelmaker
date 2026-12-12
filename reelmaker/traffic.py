"""Where our Shorts views come from: views by traffic source x content type, for the last 28 days and per day.
Writes status/traffic.json (daily, .github/workflows/traffic.yml). Thumbnails chat, docs/18-thumbnails.md §1.

Why: Studio's 0% impressions CTR is expected for Shorts, because Shorts-feed views (insightTrafficSourceType SHORTS)
have no thumbnail. Custom covers (from Dec 11) can only move YT_SEARCH, YT_CHANNEL, SUBSCRIBER, BROWSE (Home
shelf) and RELATED_VIDEO, so those are the numbers to watch. Analytics lags about 2 days.
Not in the API (Studio only): impressions, impressions CTR, Shown in feed, Viewed vs swiped away.
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

from reelmaker.upload import env, yt_token

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "status" / "traffic.json"


def q(tok: str, **p) -> list[dict]:
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                     headers={"Authorization": f"Bearer {tok}"}, params={"ids": "channel==MINE", **p})
    r.raise_for_status()
    j = r.json()
    cols = [h["name"] for h in j.get("columnHeaders", [])]
    return [dict(zip(cols, row)) for row in j.get("rows", [])]


def main() -> int:
    env("YT_REFRESH_TOKEN")
    tok = yt_token()
    end = date.today()
    start = end - timedelta(days=28)
    span = {"startDate": start.isoformat(), "endDate": end.isoformat()}
    out = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "window": span,
           "note": "analytics lag ~2 days; covers set on all uploads 2026-12-11 (status/covers.json)"}
    queries = {   # each one on its own: a refused query is recorded, not fatal
        "by_source": dict(metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType,creatorContentType",
                          sort="-views"),
        # day x source can't be filtered by creatorContentType (API 400); our channel is almost all Shorts anyway
        "by_day": dict(metrics="views", dimensions="day,insightTrafficSourceType", sort="day"),
        "search_terms": dict(metrics="views", dimensions="insightTrafficSourceDetail",   # what people searched
                             filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=25),
    }
    for k, p in queries.items():
        try:
            out[k] = q(tok, **p, **span)
        except requests.HTTPError as e:
            out[k + "_error"] = f"{e.response.status_code} {e.response.text[:300]}"
            print(f"{k}: {out[k + '_error']}")
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    shorts = [r for r in out.get("by_source", []) if str(r.get("creatorContentType", "")).lower() == "shorts"]
    tot = sum(r["views"] for r in shorts) or 1
    print(f"Shorts views {start}..{end}: {tot}")
    for r in shorts:
        print(f"  {r['insightTrafficSourceType']:<16} {r['views']:>7}  {100 * r['views'] / tot:5.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
