"""One-off probe (thumbnails chat): what can our token read about Shorts surfaces? Prints aggregate numbers only."""
import json
from datetime import date
import requests
from reelmaker.upload import yt_token
from reelmaker.stats import our_videos

tok = yt_token()
H = {"Authorization": f"Bearer {tok}"}
END = date.today().isoformat()

def q(label, **p):
    p = {"ids": "channel==MINE", "startDate": "2026-11-01", "endDate": END, **p}
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, params=p, timeout=60)
    print(f"\n### {label}  [{r.status_code}]")
    if r.status_code != 200:
        print(r.text[:400]); return
    j = r.json(); print([h["name"] for h in j.get("columnHeaders", [])])
    for row in j.get("rows", [])[:60]: print(row)

q("views by traffic source", metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views")
q("views by source x content type", metrics="views", dimensions="insightTrafficSourceType,creatorContentType", sort="-views")
q("thumbnail impressions (channel)", metrics="videoThumbnailImpressions,videoThumbnailImpressionsClickRate")
q("thumbnail impressions by content type", metrics="videoThumbnailImpressions,videoThumbnailImpressionsClickRate,views", dimensions="creatorContentType")
q("thumbnail impressions by video", metrics="videoThumbnailImpressions,videoThumbnailImpressionsClickRate,views", dimensions="video", sort="-views", maxResults=60)
q("views by source x day (last 10d)", metrics="views", dimensions="day,insightTrafficSourceType", startDate="2026-12-01", sort="day")
q("search terms (YT_SEARCH detail)", metrics="views", dimensions="insightTrafficSourceDetail", filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=25)
q("engagedViews/shorts", metrics="views,engagedViews", dimensions="creatorContentType")
# Channel status: can we set custom thumbnails at all?
r = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, params={"part": "status,snippet", "mine": "true"}, timeout=30)
st = (r.json().get("items") or [{}])[0].get("status", {})
print("\n### channel status", r.status_code, {k: st.get(k) for k in ("longUploadsStatus", "isLinked", "madeForKids", "privacyStatus")})
# Current thumbnails of two public Shorts (default = auto frame)
vids = list(our_videos())[:3]
r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "snippet", "id": ",".join(vids)}, timeout=30)
for it in r.json().get("items", []):
    print(it["id"], {k: v.get("url") for k, v in it["snippet"].get("thumbnails", {}).items()})
