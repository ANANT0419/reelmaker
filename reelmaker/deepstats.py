"""Deep, read-only YouTube numbers for a channel study -> private/status/deepstats.json. Run by hand (stats.yml, input deep).

Adds what stats.py leaves out: engaged views (watched past the first seconds), the second-by-second retention
curve of each reel, views per reel per day, and channel splits. Analytics lags about 2 days, so live counts from
the Data API are saved next to it. "Viewed vs swiped away" and "Shown in feed" are in Studio only.

  python -m reelmaker.deepstats
"""
import json
import sys
from datetime import date, datetime, timezone

import requests

from reelmaker import private
from reelmaker.stats import data_api, our_videos
from reelmaker.upload import env, yt_token

OUT = private.STATUS / "deepstats.json"
SPAN = {"startDate": "2026-12-01", "endDate": date.today().isoformat()}
MIN_VIEWS = 100   # below this YouTube hides or thins the curve


def q(tok: str, **p) -> list[dict]:
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", timeout=60,
                     headers={"Authorization": f"Bearer {tok}"}, params={"ids": "channel==MINE", **SPAN, **p})
    r.raise_for_status()
    j = r.json()
    cols = [h["name"] for h in j.get("columnHeaders", [])]
    return [dict(zip(cols, row)) for row in j.get("rows", [])]


def main() -> int:
    private.need()
    env("YT_REFRESH_TOKEN")
    tok = yt_token()
    vids = our_videos()
    ids = ",".join(vids)
    out = {"at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "episodes": vids, "errors": {}}

    def add(key: str, **p):
        try:
            return q(tok, **p)
        except requests.HTTPError as e:   # one refused query is recorded, not fatal
            out["errors"][key] = f"{e.response.status_code} {e.response.text[:300]}"
            return []

    out["live"] = data_api(tok, list(vids))
    out["per_video"] = add("per_video", dimensions="video", filters="video==" + ids, maxResults=200, sort="-views",
                           metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,"
                                   "shares,subscribersGained")
    out["feed_only"] = add("feed_only", dimensions="video", maxResults=200, sort="-views",
                           filters=f"video=={ids};insightTrafficSourceType==SHORTS",
                           metrics="views,engagedViews,averageViewDuration,averageViewPercentage")
    out["by_day"] = add("by_day", dimensions="day", sort="day",
                        metrics="views,engagedViews,averageViewPercentage,likes,shares,subscribersGained")
    out["audience"] = add("audience", dimensions="ageGroup,gender", metrics="viewerPercentage")
    out["subscribed"] = add("subscribed", dimensions="subscribedStatus", metrics="views,averageViewPercentage")
    out["device"] = add("device", dimensions="deviceType", metrics="views,averageViewPercentage")
    out["country"] = add("country", dimensions="country", sort="-views", maxResults=10,
                         metrics="views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained")
    out["video_days"], out["retention"] = {}, {}
    for vid, ep in vids.items():
        if (out["live"].get(vid, {}).get("viewCount") or 0) < MIN_VIEWS:
            continue
        out["video_days"][ep] = add(f"days {ep}", dimensions="day", sort="day", filters="video==" + vid,
                                    metrics="views,engagedViews")
        out["retention"][ep] = [[r["elapsedVideoTimeRatio"], r["audienceWatchRatio"], r["relativeRetentionPerformance"]]
                                for r in add(f"retention {ep}", dimensions="elapsedVideoTimeRatio",
                                             filters="video==" + vid,
                                             metrics="audienceWatchRatio,relativeRetentionPerformance")]
    OUT.write_text(json.dumps(out) + "\n")
    print(f"{len(out['per_video'])} reels, {sum(bool(v) for v in out['retention'].values())} curves, errors: {out['errors']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
