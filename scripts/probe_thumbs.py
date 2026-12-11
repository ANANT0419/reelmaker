"""One-off probe (thumbnails chat), round 3: most-viewed recent niche Shorts via search.list (read-only)."""
import re
import requests
from reelmaker.upload import yt_token

H = {"Authorization": f"Bearer {yt_token()}"}
API = "https://www.googleapis.com/youtube/v3/"
def get(ep, **p):
    r = requests.get(API + ep, headers=H, params=p, timeout=30); r.raise_for_status(); return r.json()
def secs(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0
seen = {}
for q in ["temple mystery", "ancient temple", "hindu temple history", "ancient history facts", "archaeology mystery", "mandir rahasya"]:
    j = get("search", part="id", q=q + " #shorts", type="video", videoDuration="short", order="viewCount",
            publishedAfter="2026-09-01T00:00:00Z", maxResults=50)
    for it in j.get("items", []): seen.setdefault(it["id"]["videoId"], q)
ids = list(seen)
for i in range(0, len(ids), 50):
    for it in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50])).get("items", []):
        s = secs(it["contentDetails"].get("duration"))
        if s <= 180:
            st = it["statistics"]
            print("\t".join(map(str, (st.get("viewCount", 0), st.get("likeCount", 0), it["id"], s, it["snippet"]["publishedAt"][:10],
                                      it["snippet"]["channelTitle"], it["snippet"]["title"][:90]))))
