"""Upload a finished reel to YouTube Shorts and Instagram Reels.

Secrets come from environment variables (GitHub Actions secrets in automation):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN      YouTube Data API v3 (OAuth, "TVs and Limited Input" client)
  IG_USER_ID, IG_TOKEN [, IG_API]                       Instagram Graph API (professional account)

Commands:
  python -m reelmaker.upload auth-youtube               one-time device-code login, prints YT_REFRESH_TOKEN
  python -m reelmaker.upload refresh-instagram          extends the 60-day IG token, prints the new one
  python -m reelmaker.upload schedule ID [ID ...]        already-uploaded private videos: go public 45 min apart
  python -m reelmaker.upload EPISODE.yaml [--youtube] [--instagram] [--privacy private|unlisted|public]

Each successful upload is recorded in episodes/uploads/<id>.json so a rerun never double-posts.
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import requests
import yaml

from reelmaker import posting

ROOT = Path(__file__).resolve().parent.parent
YT_SCOPE = "https://www.googleapis.com/auth/youtube"   # device-flow alternative to the OAuth Playground route in docs/07
# graph.facebook.com (Facebook Login for Business, IG account linked to a Page) documents resumable Reels uploads;
# graph.instagram.com (Instagram Login) may need it set: IG_API=https://graph.instagram.com/v21.0
IG_API = os.environ.get("IG_API", "https://graph.facebook.com/v21.0")


def env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        sys.exit(f"missing environment variable {name} (see docs/07-pipeline.md)")
    return v


# ---------- text ----------
def texts(ep: dict) -> dict:
    """Title, description and caption from the episode's upload file."""
    md = (ROOT / "episodes" / f"{ep['id']}-upload.md").read_text()
    sec = dict(re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", md, flags=re.S | re.M))
    title = sec["Title"].strip()
    body = sec["Caption (Instagram) / description (YouTube)"].strip()
    credits = sec.get("Credits (paste in description)", "").strip()
    # overrides set in the Studio dashboard
    s = posting.load(ep["id"])
    if s.get("title"):
        title = str(s["title"]).strip()
    if s.get("caption") or s.get("hashtags"):
        cap = str(s.get("caption") or ep.get("description", "")).strip()
        tags = s.get("hashtags") or ep.get("hashtags", [])
        body = (cap + "\n\n" + " ".join(tags)).strip()
    return {"yt_title": (title + " #Shorts")[:100],
            "yt_desc": (body + "\n\n" + credits)[:4900],
            "ig_caption": (body + "\n\nPhoto credits and sources: see the YouTube version or ask in the comments.")[:2150]}


# ---------- YouTube ----------
def yt_auth() -> None:
    cid, sec = env("YT_CLIENT_ID"), env("YT_CLIENT_SECRET")
    r = requests.post("https://oauth2.googleapis.com/device/code", data={"client_id": cid, "scope": YT_SCOPE}, timeout=30).json()
    if "device_code" not in r:
        sys.exit(f"device code request failed: {r}")
    print(f"Open {r['verification_url']} and enter the code: {r['user_code']}", flush=True)
    while True:
        time.sleep(r.get("interval", 5))
        t = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
            "client_id": cid, "client_secret": sec, "device_code": r["device_code"],
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}).json()
        if "refresh_token" in t:
            print("YT_REFRESH_TOKEN (store it as a secret, never commit it):")
            print(t["refresh_token"])
            return
        if t.get("error") not in ("authorization_pending", "slow_down"):
            sys.exit(f"login failed: {t}")


def yt_token() -> str:
    t = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": env("YT_CLIENT_ID"), "client_secret": env("YT_CLIENT_SECRET"),
        "refresh_token": env("YT_REFRESH_TOKEN"), "grant_type": "refresh_token"}).json()
    if "access_token" not in t:
        sys.exit(f"YouTube token refresh failed: {t}")
    return t["access_token"]


GAP_MIN = int(os.environ.get("YT_PUBLISH_GAP_MIN") or 0)   # owner, Dec 9 night: stay private, no public schedule (they publish by hand); 45 = go public 45 min apart


def next_publish_at() -> str | None:
    """Scheduled public time for the next upload: 45 min after the latest one already scheduled, or 45 min
    from now. YouTube keeps the video private until then, then makes it public by itself."""
    if GAP_MIN <= 0:
        return None
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    last = now
    for f in (ROOT / "episodes" / "uploads").glob("*.json"):
        at = (json.loads(f.read_text()).get("youtube") or {}).get("publish_at")
        if at:
            last = max(last, datetime.fromisoformat(at.replace("Z", "+00:00")))
    return (last + timedelta(minutes=GAP_MIN)).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def yt_upload(video: Path, title: str, desc: str, tags: list[str], privacy: str,
              publish_at: str | None = None) -> tuple[str, str | None]:
    """Returns (video id, publishAt as YouTube accepted it or None)."""
    tok = yt_token()
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}
    if publish_at and privacy == "private":
        status["publishAt"] = publish_at   # private now, public at this time (YouTube does it)
    meta = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "27"},   # 27 = Education
            "status": status}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(video.stat().st_size)},
                      data=json.dumps(meta), timeout=60)
    r.raise_for_status()
    with video.open("rb") as f:
        up = requests.put(r.headers["Location"], data=f, timeout=1800,
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    up.raise_for_status()
    vid = up.json()["id"]
    st = up.json().get("status", {})
    got = st.get("privacyStatus")
    if got != privacy:
        print(f"note: YouTube set privacy to {got!r}, not {privacy!r} (unaudited API projects upload as private)")
    sched = st.get("publishAt")
    if publish_at:
        print(f"YouTube: goes public at {sched} (UTC)" if sched else
              "note: YouTube did not keep the scheduled public time (unaudited API projects stay private); publish by hand")
    return vid, sched


# ---------- Instagram ----------
def ig_refresh() -> None:
    if "graph.instagram.com" in IG_API:     # Instagram Login token
        r = requests.get("https://graph.instagram.com/refresh_access_token", timeout=30,
                         params={"grant_type": "ig_refresh_token", "access_token": env("IG_TOKEN")}).json()
    else:                                   # Facebook Login token: exchange for a fresh 60-day one
        r = requests.get("https://graph.facebook.com/v21.0/oauth/access_token", timeout=30, params={
            "grant_type": "fb_exchange_token", "client_id": env("FB_APP_ID"), "client_secret": env("FB_APP_SECRET"),
            "fb_exchange_token": env("IG_TOKEN")}).json()
    if "access_token" not in r:
        sys.exit(f"refresh failed: {r}")
    print(f"new IG_TOKEN, valid {r.get('expires_in', 0) // 86400} days (store it as a secret):")
    print(r["access_token"])


def ig_upload(video: Path, caption: str) -> str:
    uid, tok = env("IG_USER_ID"), env("IG_TOKEN")
    # 1) container with resumable upload: no public URL needed for the video
    c = requests.post(f"{IG_API}/{uid}/media", timeout=60, data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption,
        "share_to_feed": "true", "access_token": tok}).json()
    if "id" not in c:
        sys.exit(f"Instagram container failed: {c}")
    cid, uri = c["id"], c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v21.0/{c['id']}"
    # 2) send the bytes
    data = video.read_bytes()
    u = requests.post(uri, data=data, timeout=1800, headers={
        "Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(data))})
    if u.status_code >= 300:
        sys.exit(f"Instagram byte upload failed: {u.status_code} {u.text[:300]}")
    # 3) wait for processing
    for _ in range(90):
        s = requests.get(f"{IG_API}/{cid}", timeout=30, params={"fields": "status_code,status", "access_token": tok}).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram processing failed: {s}")
        time.sleep(10)
    else:
        sys.exit("Instagram processing timed out")
    # 4) publish
    p = requests.post(f"{IG_API}/{uid}/media_publish", timeout=60, data={"creation_id": cid, "access_token": tok}).json()
    if "id" not in p:
        sys.exit(f"Instagram publish failed: {p}")
    return p["id"]


# ---------- main ----------
def yt_schedule(ids: list[str]) -> None:
    """Give already-uploaded private videos a public time, 45 min apart, after anything already scheduled.
    Skips videos that are already public or already scheduled. Records publish_at in episodes/uploads/<id>.json."""
    tok = yt_token()
    hdr = {"Authorization": f"Bearer {tok}"}
    for i in ids:
        log_path = ROOT / "episodes" / "uploads" / f"{i}.json"
        log = json.loads(log_path.read_text()) if log_path.exists() else {}
        yt = log.get("youtube") or {}
        if not yt.get("id"):
            print(f"{i}: no YouTube upload recorded, skipped"); continue
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=hdr, timeout=30,
                         params={"part": "status", "id": yt["id"]}).json()
        if not r.get("items"):
            print(f"{i}: video {yt['id']} not visible to this login, skipped (the refresh token needs the full "
                  "youtube scope, not just youtube.upload: docs/07-pipeline.md)"); continue
        st = r["items"][0]["status"]
        if st.get("privacyStatus") != "private" or st.get("publishAt"):
            print(f"{i}: already {st.get('privacyStatus')} {st.get('publishAt') or ''}, left alone"); continue
        at = next_publish_at()
        keep = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids",
                                   "containsSyntheticMedia") if k in st}
        body = {"id": yt["id"], "status": {**keep, "privacyStatus": "private", "publishAt": at}}
        u = requests.put("https://www.googleapis.com/youtube/v3/videos?part=status", headers=hdr, json=body, timeout=30)
        if not u.ok:
            print(f"{i}: YouTube refused: {u.status_code} {u.text[:300]}"); continue
        got = u.json().get("status", {}).get("publishAt")
        if not got:
            print(f"{i}: YouTube did not keep the public time (unaudited API project?); publish by hand"); continue
        yt["publish_at"] = got
        log["youtube"] = yt
        log_path.write_text(json.dumps(log, indent=1))
        print(f"{i}: goes public at {got} (UTC)")


def yt_unschedule(ids: list[str]) -> None:
    """Remove a scheduled public time: the video stays private until the owner publishes it by hand."""
    tok = yt_token()
    hdr = {"Authorization": f"Bearer {tok}"}
    for i in ids:
        log_path = ROOT / "episodes" / "uploads" / f"{i}.json"
        log = json.loads(log_path.read_text()) if log_path.exists() else {}
        yt = log.get("youtube") or {}
        if not yt.get("id"):
            print(f"{i}: no YouTube upload recorded, skipped"); continue
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=hdr, timeout=30,
                         params={"part": "status", "id": yt["id"]}).json()
        if not r.get("items"):
            print(f"{i}: video {yt['id']} not visible to this login, skipped"); continue
        st = r["items"][0]["status"]
        if st.get("privacyStatus") != "private" or not st.get("publishAt"):
            print(f"{i}: {st.get('privacyStatus')} {st.get('publishAt') or '(no schedule)'}, left alone"); continue
        keep = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids",
                                   "containsSyntheticMedia") if k in st}
        u = requests.put("https://www.googleapis.com/youtube/v3/videos?part=status", headers=hdr, timeout=30,
                         json={"id": yt["id"], "status": {**keep, "privacyStatus": "private"}})
        if not u.ok:
            print(f"{i}: YouTube refused: {u.status_code} {u.text[:300]}"); continue
        left = u.json().get("status", {}).get("publishAt")
        if left:
            print(f"{i}: YouTube kept the public time {left}; change it by hand in YouTube Studio"); continue
        yt["publish_at"] = None
        log["youtube"] = yt
        log_path.write_text(json.dumps(log, indent=1))
        print(f"{i}: schedule removed, stays private")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "unschedule":
        return yt_unschedule(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "auth-youtube":
        return yt_auth()
    if len(sys.argv) > 1 and sys.argv[1] == "refresh-instagram":
        return ig_refresh()
    if len(sys.argv) > 1 and sys.argv[1] == "schedule":
        return yt_schedule(sys.argv[2:])
    ap = argparse.ArgumentParser()
    ap.add_argument("episode", type=Path)
    ap.add_argument("--youtube", action="store_true")
    ap.add_argument("--instagram", action="store_true")
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    a = ap.parse_args()
    ep = yaml.safe_load(a.episode.read_text())
    out = ROOT / "out" / f"{ep['id']}-{ep['slug']}"
    video = out / "upload.mp4"
    if not video.exists():
        sys.exit(f"no {video}; run the render first")
    log_path = ROOT / "episodes" / "uploads" / f"{ep['id']}.json"   # committed, so reruns never double-post
    log_path.parent.mkdir(exist_ok=True)
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    tx = texts(ep)
    have = lambda *names: all(os.environ.get(n) for n in names)
    if a.youtube and not have("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        print("YouTube: skipped (secrets not set)"); a.youtube = False
    if a.instagram and not have("IG_USER_ID", "IG_TOKEN"):
        print("Instagram: skipped (secrets not set)"); a.instagram = False
    if a.youtube and "youtube" not in log:
        tags = posting.load(ep["id"]).get("hashtags") or ep.get("hashtags", [])
        vid, sched = yt_upload(video, tx["yt_title"], tx["yt_desc"], [h.lstrip("#") for h in tags], a.privacy,
                               next_publish_at())
        log["youtube"] = {"id": vid, "url": f"https://youtube.com/shorts/{vid}", "at": time.time()}
        if sched:
            log["youtube"]["publish_at"] = sched
        log_path.write_text(json.dumps(log, indent=1))
        print("YouTube:", log["youtube"]["url"])
    if a.instagram and "instagram" not in log:
        mid = ig_upload(video, tx["ig_caption"])
        log["instagram"] = {"id": mid, "at": time.time()}
        try:   # a link for the dashboard's history; the post is already live if this fails
            link = requests.get(f"{IG_API}/{mid}", timeout=30, params={"fields": "permalink", "access_token": env("IG_TOKEN")}).json()
            if link.get("permalink"):
                log["instagram"]["url"] = link["permalink"]
        except requests.RequestException:
            pass
        log_path.write_text(json.dumps(log, indent=1))
        print("Instagram media id:", mid)


if __name__ == "__main__":
    main()
