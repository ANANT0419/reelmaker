"""One-off probe (thumbnails chat), round 2: public stats of niche Shorts (Data API, read-only)."""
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

def videos(ids):
    out = []
    for i in range(0, len(ids), 50):
        for it in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i+50])).get("items", []):
            s = secs(it["contentDetails"].get("duration"))
            if s <= 180:
                out.append((int(it["statistics"].get("viewCount", 0)), it["id"], s, it["snippet"]["publishedAt"][:10],
                            it["snippet"]["channelTitle"], it["snippet"]["channelId"], it["snippet"]["title"]))
    return out

ids = [l.strip() for l in open("scripts/probe_ids.txt") if l.strip()]
rows = videos(ids)
print("### SEARCH")
for r in sorted(rows, reverse=True): print("\t".join(map(str, r)))
chans = {r[5] for r in sorted(rows, reverse=True)[:25]}
for h in ["StoriesUnarchived", "PraveenMohan", "thetemplegirl"]:
    it = get("channels", part="id", forHandle=h).get("items")
    if it: chans.add(it[0]["id"])
print("### CHANNELS")
for c in chans:
    ch = get("channels", part="contentDetails,statistics,snippet", id=c)["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    pl = get("playlistItems", part="contentDetails", playlistId=up, maxResults=50)
    vs = videos([i["contentDetails"]["videoId"] for i in pl.get("items", [])])
    print(f"## {ch['snippet']['title']}\t{c}\tsubs={ch['statistics'].get('subscriberCount')}\tshorts_in_last50={len(vs)}")
    for r in sorted(vs, reverse=True)[:12]: print("\t".join(map(str, r[:5] + (r[6],))))
