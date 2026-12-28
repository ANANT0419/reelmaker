"""Upload a finished reel to YouTube Shorts and Instagram Reels.

Secrets come from environment variables (GitHub Actions secrets in automation):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN      YouTube Data API v3 (OAuth, "TVs and Limited Input" client)
  IG_TOKEN [, IG_USER_ID, IG_API]                       Instagram API with Instagram Login (docs/15-instagram-setup.md)

Commands:
  python -m reelmaker.upload auth-youtube               one-time device-code login, prints YT_REFRESH_TOKEN
  python -m reelmaker.upload refresh-instagram          extends the 60-day IG token, prints the new one
                                                        (or writes it to $IG_TOKEN_OUT, as the workflow does)
  python -m reelmaker.upload check-instagram            does IG_TOKEN still work? (prints the @handle)
  python -m reelmaker.upload try-instagram ID [ID ...]   does Instagram accept these masters by link? (posts nothing)
  python -m reelmaker.upload schedule ID [ID ...]        already-uploaded private videos: give them the next free slots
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
YT_SCOPE = "https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/yt-analytics.readonly"   # device-flow alternative to the OAuth Playground route in docs/07
# Instagram API with Instagram Login (owner setup: docs/15-instagram-setup.md; no Facebook Page). v21.0 expires
# Jan 2027 (Meta changelog), v24.0 runs to Feb 2028. IG_API=https://graph.facebook.com/v24.0 for a Facebook Login token.
IG_API = (os.environ.get("IG_API") or "https://graph.instagram.com/v24.0").rstrip("/")
IG_VER = IG_API.rsplit("/", 1)[-1]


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
            "ig_caption": ig_caption(body, credits)}


def ig_caption(body: str, credits: str) -> str:
    """Instagram-native caption (ig-caption skill): the text, a short credits line (CC BY-SA needs the
    authors named), then three hashtags on their own line. No #Shorts, no "see YouTube"."""
    tags = [t for t in re.findall(r"#\w+", body) if t.lower() not in ("#shorts", "#short", "#youtubeshorts")][:3]
    text = re.sub(r"(?m)^\s*(#\w+\s*)+$", "", body).strip()
    text = text.replace("\u2014", ",").replace("\u2013", "-")   # no em dashes (ig-human)
    by: dict[str, list[str]] = {}
    for m in re.finditer(r"^- .+? by (.+?), ([^,:]+?): https?://(?:commons\.)?(\w+)", credits, re.M):
        author, lic, site = m.group(1).strip(), m.group(2).strip(), m.group(3)
        if re.search(r"public domain|^pd|cc0", lic, re.I):   # no attribution needed
            continue
        src = {"wikimedia": "Wikimedia Commons", "unsplash": "Unsplash"}.get(site, site.capitalize())
        author = re.sub(r"\s*\(.*?\)|[\u2600-\u27ff]", "", author).strip()
        key = f"{src}, {lic}" if "unsplash" not in lic.lower() else src
        if author not in by.setdefault(key, []):
            by[key].append(author)
    parts = [f"{', '.join(a)} ({k})" for k, a in by.items()]
    if "Sentinel-2" in credits:
        parts.append("map: Sentinel-2 cloudless by EOX (Copernicus data, CC BY 4.0)")
    cred = ("Photos: " + "; ".join(parts) + ". Music: original.") if parts else ""
    out = "\n\n".join(x for x in (text, cred, " ".join(tags)) if x)
    return out[:2200]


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


SCHEDULE = (os.environ.get("YT_SCHEDULE") or "on") != "off"   # off = upload private with no public time


def next_publish_at(special: bool = False, at=None) -> str | None:
    """Public time for the next upload: the next free slot in posting.SLOTS_IST (config youtube_slots_ist).
    A trend special (special=True) gets its own slot instead (posting.next_special_slot: its special_at, or
    the next midpoint between regular slots) and leaves the regular queue alone. YouTube keeps the video
    private until then, then makes it public by itself."""
    if not SCHEDULE:
        return None
    t = posting.next_special_slot(at=at) if special else posting.next_slot()
    return t.replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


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
def ig_user_id() -> str:
    """IG_USER_ID if set, else looked up from the token (so the owner only stores IG_TOKEN)."""
    if os.environ.get("IG_USER_ID"):
        return os.environ["IG_USER_ID"]
    r = requests.get(f"{IG_API}/me", timeout=30, params={"fields": "user_id,username", "access_token": env("IG_TOKEN")}).json()
    r = (r.get("data") or [r])[0] if isinstance(r.get("data"), list) else r
    uid = r.get("user_id") or r.get("id")
    if not uid:
        sys.exit(f"Instagram: could not read the account from the token: {r.get('error', r)}")
    print(f"Instagram account: @{r.get('username', '?')}")
    return str(uid)


def ig_check() -> None:
    """Which API host this token works on (prints no secret). A Unified-login system-user token is a
    Facebook Graph token: it needs IG_API=https://graph.facebook.com/v24.0 and IG_USER_ID."""
    tok = env("IG_TOKEN")
    uid = os.environ.get("IG_USER_ID", "")
    for host in ("https://graph.instagram.com/v24.0", "https://graph.facebook.com/v24.0"):
        for path, f in (("me", "id,user_id,username,name"), (uid, "id,username,name") if uid else (None, None)):
            if path is None:
                continue
            r = requests.get(f"{host}/{path}", timeout=30, params={"fields": f, "access_token": tok}).json()
            err = (r.get("error") or {}).get("message", "")
            print(f"{host}/{'me' if path == 'me' else 'IG_USER_ID'}: " + ("OK " + json.dumps({k: v for k, v in r.items() if k in ('username', 'name', 'user_id', 'id')}) if not err else "error: " + err[:160]))
    if uid and "graph.facebook.com" in IG_API:   # the public profile, for the profile review (ig-profile skill)
        r = requests.get(f"{IG_API}/{uid}", timeout=30, params={"access_token": tok, "fields":
                         "username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url"}).json()
        print("profile:", json.dumps({k: v for k, v in r.items() if k != "id"}, ensure_ascii=False))
        m = requests.get(f"{IG_API}/{uid}/media", timeout=30, params={"access_token": tok, "limit": 12,
                         "fields": "media_product_type,timestamp,permalink,like_count,comments_count,caption"}).json()
        for x in m.get("data", []):
            print("media:", x.get("timestamp", "")[:10], x.get("media_product_type"), x.get("like_count"), "likes",
                  x.get("comments_count"), "comments", x.get("permalink"), "|", (x.get("caption") or "")[:70].replace("\n", " "))
    r = requests.get("https://graph.facebook.com/v24.0/debug_token", timeout=30,
                     params={"input_token": tok, "access_token": tok}).json().get("data", {})
    if r:
        print("token type:", r.get("type"), "| expires:", r.get("expires_at") or "never", "| scopes:", ",".join(r.get("scopes", [])),
              "| granular:", json.dumps([{k: g.get(k) for k in ('scope', 'target_ids')} for g in r.get("granular_scopes", [])]))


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
    days = r.get("expires_in", 0) // 86400
    out = os.environ.get("IG_TOKEN_OUT")     # workflow: write to a file, never to the log
    if out:
        Path(out).write_text(r["access_token"])
        print(f"new IG_TOKEN written, valid {days} days")
    else:
        print(f"new IG_TOKEN, valid {days} days (store it as a secret):")
        print(r["access_token"])


BLOCKED = ("Meta has blocked this app's API access (code 200, subcode 5258005). Seen Dec 11: the Meta developer "
           "account was waiting on Meta's 'confirm your account' check (developers.facebook.com/r/user/error/). "
           "The owner finishes that confirmation in the browser; posting resumes by itself after that.")


def ig_blocked(r: dict) -> bool:
    return (r.get("error") or {}).get("error_subcode") == 5258005


class IGRefused(RuntimeError):
    """Meta refused this file on every attempt (the account itself is fine): skip this reel, post another."""


def ig_upload(video: Path, caption: str, cover_url: str | None = None, reencode=None, link: str | None = None) -> str:
    """Post a Reel. First, if there is a public link to the video, Instagram fetches it from there (link).
    Sending the bytes ourselves fails about 35 s in on longer reels, whatever the file size: Dec 11-28, 83% of tries
    under 30 s long worked, 0 of 28 at 65 s or more. With a link, Meta processes the video in its own time.
    After that, by bytes, in order, until one works (each on a fresh container), and logs which:
    1) the video with our cover (cover_url); 2) the video with no cover (Instagram's own; 0039 posted only this way);
    3) a conservative re-encode (reencode(video) -> Path, from instagram.py) with our cover; 4) the re-encode, no cover.
    Meta's rupload answers some files with a bare non-retriable "ProcessingFailedError" (0041 on Dec 10 with no
    cover; 0039 on Dec 11 only with a cover; 0060 on Dec 12 with any cover). Raises IGRefused if all fail."""
    tok = env("IG_TOKEN")
    pre = requests.get(f"{IG_API}/{ig_user_id() if os.environ.get('IG_USER_ID') else 'me'}", timeout=30,
                       params={"fields": "id", "access_token": tok}).json()
    if ig_blocked(pre):
        sys.exit(BLOCKED)
    uid = ig_user_id()
    tries = []
    if link and cover_url:
        tries.append(("by link, our cover", False, {"cover_url": cover_url, "video_url": link}))
    if link:
        tries.append(("by link, no cover", False, {"video_url": link}))
    if cover_url:
        tries.append(("our cover", False, {"cover_url": cover_url}))
    tries.append(("no cover", False, {}))
    if reencode:
        if cover_url:
            tries.append(("re-encoded, our cover", True, {"cover_url": cover_url}))
        tries.append(("re-encoded, no cover", True, {}))
    errors, safe = [], None
    for label, re_enc, extra in tries:
        vid = video
        if re_enc:
            safe = safe or reencode(video)
            vid = safe
        err, cid = _ig_try(uid, tok, vid, caption, extra)
        if err:
            print(f"Instagram attempt ({label}) failed: {err}", flush=True)
            errors.append(f"{label}: {err[:120]}")
            continue
        p = requests.post(f"{IG_API}/{uid}/media_publish", timeout=60, data={"creation_id": cid, "access_token": tok}).json()
        if "id" not in p:
            sys.exit(f"Instagram publish failed: {p}")
        print(f"Instagram: posted ({label})")
        return p["id"]
    raise IGRefused("every attempt failed: " + " | ".join(errors))


def _ig_try(uid: str, tok: str, video: Path, caption: str, extra: dict) -> tuple[str | None, str | None]:
    """One container + video + processing. extra: cover_url (our cover, reelmaker/cover.py, docs/18), thumb_offset
    (ms into the video), video_url (Instagram fetches the video there; no byte upload). Returns (error, container id)."""
    form = {"media_type": "REELS", "caption": caption, "share_to_feed": "true", "access_token": tok, **extra}
    if "video_url" not in extra:
        form["upload_type"] = "resumable"
    c = requests.post(f"{IG_API}/{uid}/media", timeout=60, data=form).json()
    if "id" not in c:
        return f"container: {c.get('error', c)}", None
    cid = c["id"]
    if "video_url" not in extra:
        uri = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{IG_VER}/{cid}"
        data = video.read_bytes()
        u = requests.post(uri, data=data, timeout=1800, headers={
            "Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(data))})
        if u.status_code >= 300:
            return f"byte upload {u.status_code} {u.text[:200]}", None
    for _ in range(60 if "video_url" in extra else 90):   # by link: 10 min at most, so a stuck one leaves time for the rest
        st = requests.get(f"{IG_API}/{cid}", timeout=30, params={"fields": "status_code,status", "access_token": tok}).json()
        if st.get("status_code") == "FINISHED":
            return None, cid
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            return f"processing: {st}", None
        time.sleep(10)
    return "processing timed out", None


def ig_try_links(ids: list[str]) -> None:
    """Test only: does Instagram accept these masters by link? Makes hidden drafts (containers), never publishes them;
    Meta deletes an unpublished one after 24 h. Run by instagram-check.yml."""
    tok, uid = env("IG_TOKEN"), ig_user_id()
    bad = 0
    for i in ids:
        t = time.time()
        err, _ = _ig_try(uid, tok, None, "test, not published", {"video_url": master_link(i)})
        bad += bool(err)
        print(f"{i} by link: {err or 'accepted'} ({time.time() - t:.0f} s); nothing published", flush=True)
    if bad:
        sys.exit(1)


def master_link(eid: str) -> str:
    """The reviewed master's public address (reelmaker/master.py keeps it as a release file)."""
    return f"https://github.com/ANANT0419/reelmaker/releases/download/master-{eid}/upload.mp4"


# ---------- main ----------
def yt_schedule(ids: list[str]) -> None:
    """Give already-uploaded private videos the next free public slots (posting.SLOTS_IST), in order.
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
        at = next_publish_at(special=bool(yt.get("special")))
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


def yt_special(ids: list[str]) -> None:
    """Move already-uploaded private videos to the special_at time in their episode YAML (a special slot, outside
    the regular three). Refuses a time that is under 20 min away, taken, or near a regular slot."""
    from datetime import datetime, timezone
    tok = yt_token()
    hdr = {"Authorization": f"Bearer {tok}"}
    for i in ids:
        ep = next(iter(sorted((ROOT / "episodes").glob(f"{i}-*.yaml"))), None)
        at = posting.special_at(ep) if ep else None
        if not (ep and posting.is_special(ep) and at):
            print(f"{i}: episode needs special: true and special_at, skipped"); continue
        log_path = ROOT / "episodes" / "uploads" / f"{i}.json"
        log = json.loads(log_path.read_text()) if log_path.exists() else {}
        yt = log.get("youtube") or {}
        if not yt.get("id"):
            print(f"{i}: no YouTube upload recorded, skipped"); continue
        want = (at if isinstance(at, datetime) else datetime.fromisoformat(str(at).replace("Z", "+00:00"))).astimezone(timezone.utc)
        others = [t for t in posting.scheduled_times(special=None) if t != (datetime.fromisoformat(
            yt["publish_at"].replace("Z", "+00:00")) if yt.get("publish_at") else None)]
        if (want - datetime.now(timezone.utc)).total_seconds() < 20 * 60 or want in others or posting.near_regular(want):
            print(f"{i}: {at} is too soon, taken or next to a regular slot, skipped"); continue
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=hdr, timeout=30,
                         params={"part": "status", "id": yt["id"]}).json()
        if not r.get("items"):
            print(f"{i}: video {yt['id']} not visible to this login, skipped"); continue
        st = r["items"][0]["status"]
        if st.get("privacyStatus") != "private":
            print(f"{i}: already {st.get('privacyStatus')}, left alone"); continue
        keep = {k: st[k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids",
                                   "containsSyntheticMedia") if k in st}
        stamp = want.strftime("%Y-%m-%dT%H:%M:%SZ")
        u = requests.put("https://www.googleapis.com/youtube/v3/videos?part=status", headers=hdr, timeout=30,
                         json={"id": yt["id"], "status": {**keep, "privacyStatus": "private", "publishAt": stamp}})
        got = u.json().get("status", {}).get("publishAt") if u.ok else None
        if not got:
            print(f"{i}: YouTube refused or dropped the time: {u.status_code} {u.text[:300]}"); continue
        yt.update(publish_at=got, special=True)
        log["youtube"] = yt
        log_path.write_text(json.dumps(log, indent=1))
        print(f"{i}: moved to special slot, public at {got} (UTC)")


def yt_delete(ids: list[str]) -> None:
    """Delete a still-private upload so the episode can be uploaded again from a fixed master (owner-approved
    swaps only). Public videos are never deleted. Clears the upload log and the published mark, so the next
    produce run uploads the episode again; the old id is kept in episodes/uploads/replaced.txt."""
    tok = yt_token()
    hdr = {"Authorization": f"Bearer {tok}"}
    pub = ROOT / "episodes" / "published.json"
    for i in ids:
        log_path = ROOT / "episodes" / "uploads" / f"{i}.json"
        log = json.loads(log_path.read_text()) if log_path.exists() else {}
        yt = log.get("youtube") or {}
        if not yt.get("id"):
            print(f"{i}: no YouTube upload recorded, skipped"); continue
        if log.get("instagram") or log.get("instagram_id"):
            print(f"{i}: already on Instagram, skipped (swap it there by hand)"); continue
        r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=hdr, timeout=30,
                         params={"part": "status", "id": yt["id"]}).json()
        if not r.get("items"):
            print(f"{i}: video {yt['id']} not visible to this login, skipped"); continue
        if r["items"][0]["status"].get("privacyStatus") != "private":
            print(f"{i}: {yt['id']} is not private, never deleted"); continue
        d = requests.delete("https://www.googleapis.com/youtube/v3/videos", headers=hdr, timeout=30, params={"id": yt["id"]})
        if d.status_code != 204:
            print(f"{i}: YouTube refused the delete: {d.status_code} {d.text[:300]}"); continue
        with open(ROOT / "episodes" / "uploads" / "replaced.txt", "a") as f:
            f.write(f"{i} {yt['id']} deleted {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
        log_path.unlink()
        if pub.exists():
            done = [x for x in json.loads(pub.read_text()) if x != i]
            pub.write_text(json.dumps(sorted(done), indent=1) + "\n")
        print(f"{i}: deleted {yt['id']}; ready to upload again")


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
        # the update's own reply still shows the old time after YouTube has cleared it (seen Dec 27), so ask again
        time.sleep(3)
        again = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=hdr, timeout=30,
                             params={"part": "status", "id": yt["id"]}).json().get("items") or [u.json()]
        left = again[0].get("status", {}).get("publishAt")
        if left:
            print(f"{i}: YouTube kept the public time {left}; change it by hand in YouTube Studio"); continue
        yt["publish_at"] = None
        log["youtube"] = yt
        log_path.write_text(json.dumps(log, indent=1))
        print(f"{i}: schedule removed, stays private")
        if "instagram" in posting.load(i)["platforms"]:   # with no date, Instagram would count it as already out
            print(f"{i}: Instagram is still on for it; set platforms to youtube only in episodes/settings/{i}.json")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "unschedule":
        return yt_unschedule(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "auth-youtube":
        return yt_auth()
    if len(sys.argv) > 1 and sys.argv[1] == "refresh-instagram":
        return ig_refresh()
    if len(sys.argv) > 1 and sys.argv[1] == "check-instagram":
        return ig_check()
    if len(sys.argv) > 1 and sys.argv[1] == "try-instagram":
        return ig_try_links(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "delete":
        return yt_delete(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] == "special":
        return yt_special(sys.argv[2:])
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
    if a.instagram and not have("IG_TOKEN"):
        print("Instagram: skipped (secrets not set)"); a.instagram = False
    if a.youtube and "youtube" not in log:
        tags = posting.load(ep["id"]).get("hashtags") or ep.get("hashtags", [])
        special = posting.is_special(a.episode)   # trend special: own slot, outside the regular queue
        vid, sched = yt_upload(video, tx["yt_title"], tx["yt_desc"], [h.lstrip("#") for h in tags], a.privacy,
                               next_publish_at(special, posting.special_at(a.episode) if special else None))
        log["youtube"] = {"id": vid, "url": f"https://youtube.com/shorts/{vid}", "at": time.time()}
        if special:
            log["youtube"]["special"] = True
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
