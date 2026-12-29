"""Instagram Reels on Instagram's own slots (the Instagram API publishes at once; it cannot schedule).

Owner, Dec 10 (docs/15-growth.md §10): YouTube and Instagram are handled separately.
- Instagram has its own times: config "instagram_slots_ist" (default 12:00 18:30 21:30 IST; 08:00 18:00 20:00 since Dec 29).
- YouTube goes first and tests: a reel becomes ready for Instagram "instagram_delay_hours" (default 24)
  after its YouTube public time. Reels with no YouTube upload are ready at once.
- At each Instagram slot, of the ready reels, the newest goes first (owner, Dec 28: post the newest, strongest
  reels first; before that it was the most YouTube views per hour). config "instagram_order" sets the order of the
  reels it lists, best first; reels newer than those go before them, older ones after. Trend specials are
  date-tied: they skip the delay and go first, unless they are in that list.

Run every 15 min by .github/workflows/instagram.yml. Each run posts at most ONE reel, only while an
Instagram slot is open (from the slot until 2 h later, and nothing posted since the slot). It
posts the same reviewed master file YouTube got (reelmaker/master.py), records the media id in
episodes/uploads/<id>.json, then runs cleanup (which deletes the master once every platform has it).

Which reels: "instagram" in the episode's platforms (posting.DEFAULTS or episodes/settings/<id>.json) AND a
public time on/after config/pipeline.json "instagram_since". Unset = Instagram off.

  python -m reelmaker.instagram list       what is waiting and when it is due
  python -m reelmaker.instagram post       post the next due reel (needs IG_TOKEN, GH_TOKEN)
  python -m reelmaker.instagram post 0023  post this one now (test runs), even before its slot
  python -m reelmaker.instagram token      record the token's age (status/ig_token.json; no secret in it)
"""
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from reelmaker import posting, private

ROOT = Path(__file__).resolve().parent.parent
TOKEN_STATUS = ROOT / "status" / "ig_token.json"
LATE = timedelta(hours=2)        # the watchdog warns when a due reel is this late
MIN_GAP = timedelta(minutes=60)  # never two Instagram posts closer than this (slots are 75 min apart)


def episode_path(eid: str) -> Path | None:
    return next(iter(sorted(posting.EPISODES.glob(f"{eid}-*.yaml"))), None)


SLOT_OPEN = timedelta(hours=2)   # a slot stays open this long (a late or failed run can still post)


def _cfg() -> tuple[list[str], timedelta]:
    c = posting.config()
    slots = [s for s in (c.get("instagram_slots_ist") or ["12:00", "18:30", "21:30"])
             if isinstance(s, str) and len(s) == 5 and s[2] == ":"]
    return sorted(set(slots)) or ["12:00", "18:30", "21:30"], timedelta(hours=float(c.get("instagram_delay_hours", 24)))


def ig_slot_at_or_after(t: datetime) -> datetime:
    slots, _ = _cfg()
    day = t.astimezone(posting.IST).date()
    for d in range(0, 3):
        for hm in slots:
            h, m = map(int, hm.split(":"))
            s = datetime(day.year, day.month, day.day, h, m, tzinfo=posting.IST) + timedelta(days=d)
            if s >= t:
                return s.astimezone(timezone.utc)
    return t


def last_ig_slot(now: datetime) -> datetime:
    slots, _ = _cfg()
    day = now.astimezone(posting.IST).date()
    best = None
    for d in (0, -1):
        for hm in slots:
            h, m = map(int, hm.split(":"))
            s = datetime(day.year, day.month, day.day, h, m, tzinfo=posting.IST) + timedelta(days=d)
            if s <= now and (best is None or s > best):
                best = s
    return best.astimezone(timezone.utc)


def ready_time(log: dict) -> datetime | None:
    """When a reel may go to Instagram: its YouTube public time + the delay (YouTube tests first)."""
    t = posting.slot_time(log)
    if t is None:
        return None
    yt = log.get("youtube") or {}
    if yt.get("special"):   # trend specials are date-tied: no YouTube head start, next Instagram slot
        return t
    return t + _cfg()[1] if yt.get("id") else t


def waiting(now: datetime | None = None) -> list[tuple[str, datetime]]:
    """(id, earliest Instagram slot) of reels that must go to Instagram and haven't, oldest first."""
    rows = []
    for f in posting.UPLOADS.glob("[0-9][0-9][0-9][0-9].json"):
        eid = f.stem
        log = json.loads(f.read_text())
        if "instagram" in log or "instagram" not in posting.platforms_for(eid, log):
            continue
        r = ready_time(log)
        if r is not None:
            rows.append((eid, ig_slot_at_or_after(r)))
    return sorted(rows, key=lambda r: (r[1], r[0]))


def _last_post() -> float:
    return max([l["instagram"]["at"] for l in map(json.loads, (f.read_text() for f in posting.UPLOADS.glob("*.json")))
                if isinstance(l.get("instagram"), dict) and l["instagram"].get("at")] or [0])


def slot_open(now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    s = last_ig_slot(now)
    return now - s < SLOT_OPEN and _last_post() < s.timestamp()


REFUSED = posting.ROOT / "status" / "ig_refused.json"   # reels Meta refused on every attempt: {id: {at, error, count}}
REFUSED_WAIT = timedelta(hours=20)                       # skip such a reel this long, then try it once more


def refused() -> dict:
    try:
        return json.loads(REFUSED.read_text())
    except (OSError, ValueError):
        return {}


def _skipped(eid: str, now: datetime) -> bool:
    r = refused().get(eid)
    return bool(r) and now.timestamp() - r.get("at", 0) < REFUSED_WAIT.total_seconds()


def _rank(eid: str) -> tuple[int, int]:
    """Smaller goes first: reels newer than config instagram_order, then that list in order, then older reels."""
    order = [x for x in (posting.config().get("instagram_order") or []) if isinstance(x, str) and x.isdigit()]
    if eid in order:
        return 0, order.index(eid)
    return (-1 if not order or int(eid) > max(map(int, order)) else 1), -int(eid)


def due(now: datetime | None = None) -> list[tuple[str, datetime]]:
    """Reels that may be posted right now (a slot is open): trend specials, then newest first (_rank).
    A reel Meta refused on every attempt is left out for REFUSED_WAIT, so one bad file never blocks a slot."""
    now = now or datetime.now(timezone.utc)
    if not slot_open(now):
        return []
    return sorted([r for r in waiting() if r[1] <= now and not _skipped(r[0], now)],
                  key=lambda r: (not posting.upload_log(r[0]).get("youtube", {}).get("special") or _rank(r[0])[0] == 0, _rank(r[0])))


def views_per_hour(eid: str) -> float:
    """YouTube views per hour since it went public, from private/status/stats.json (0 if unknown)."""
    try:
        st = json.loads((private.STATUS / "stats.json").read_text())
        at = datetime.fromisoformat(st["at"].replace("Z", "+00:00"))
        for v in st.get("videos", []):
            if v.get("episode") == eid and v.get("published") and v.get("viewCount") is not None:
                pub = datetime.fromisoformat(v["published"].replace("Z", "+00:00"))
                return float(v["viewCount"]) / max((at - pub).total_seconds() / 3600, 1.0)
    except Exception:
        pass
    return 0.0


def token_status() -> None:
    """Remember when the current IG_TOKEN was first seen (by a hash prefix, not the token), so the
    watchdog can warn before its 60 days run out. A refreshed token resets the date."""
    tok = os.environ.get("IG_TOKEN")
    if not tok:
        return
    h = hashlib.sha256(tok.encode()).hexdigest()[:12]
    st = json.loads(TOKEN_STATUS.read_text()) if TOKEN_STATUS.exists() else {}
    if st.get("hash") != h:
        now = datetime.now(timezone.utc)
        never = "graph.facebook.com" in (os.environ.get("IG_API") or "")   # Unified-login system-user token: never expires
        st = {"hash": h, "since": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "expires": None if never else (now + timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "_about": "IG_TOKEN age (hash prefix only). Renewed by instagram-token.yml; watchdog warns 10 days before 'expires'."}
        TOKEN_STATUS.parent.mkdir(exist_ok=True)
        TOKEN_STATUS.write_text(json.dumps(st, indent=1) + "\n")
        print("Instagram token: new token recorded, expires", st["expires"] or "never")


def ig_copy(video: Path) -> Path:
    """An Instagram-spec copy (Meta's Reel specs: AAC at most 128 kbps / 48 kHz, no edit lists, moov first).
    The picture is copied as is; only the audio is re-encoded. 0041 failed with ProcessingFailedError
    on the master itself (192 kbps audio, edit list)."""
    import shutil, subprocess
    if not shutil.which("ffmpeg"):
        print("ffmpeg not found; uploading the master as is")
        return video
    out = video.with_name("instagram.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-map", "0:v:0", "-map", "0:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                    "-use_editlist", "0", "-movflags", "+faststart", str(out)], check=True)
    print(f"Instagram copy: {out.stat().st_size // 1_000_000} MB (audio 128k, no edit list)")
    return out


def ig_safe_copy(video: Path) -> Path:
    """Last resort when Meta refuses a file: re-encode the picture too, to a plain spec (H.264 High 4.2, 60 fps,
    closed 2 s GOPs, CRF 20 capped at 12 Mbps, AAC 128k 48 kHz, moov first, no edit list)."""
    import subprocess
    out = video.with_name("instagram-safe.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-map", "0:v:0", "-map", "0:a:0",
                    "-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-r", "60",
                    "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
                    "-g", "120", "-keyint_min", "120", "-sc_threshold", "0", "-flags", "+cgop",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                    "-use_editlist", "0", "-movflags", "+faststart", str(out)], check=True)
    print(f"Instagram safe re-encode: {out.stat().st_size // 1_000_000} MB", flush=True)
    return out


def post(eid: str | None = None) -> int:
    from reelmaker import master, upload, cleanup
    import yaml
    token_status()
    if eid is None:
        if posting.PAUSED:
            print("paused in config/pipeline.json; nothing posted"); return 0
        last = _last_post()
        gap = datetime.now(timezone.utc).timestamp() - last
        if gap < MIN_GAP.total_seconds():   # catching up after a pause: keep posts apart, no bursts
            print(f"Instagram: last post {gap / 60:.0f} min ago; waiting (min gap {MIN_GAP})"); return 0
        tried = False
        for cand, _ in due():
            p = episode_path(cand)
            if not (p and master.check(p)):
                print(f"{cand}: due but has no reviewed master; skipped (re-run its review build to make one)")
                continue
            tried = True
            try:
                return _post_one(cand)
            except upload.IGRefused as e:   # this file only: note it, alert once, try the next due reel
                _mark_refused(cand, str(e))
                print(f"{cand}: Instagram refused it on every attempt; skipped for {REFUSED_WAIT}, trying the next due reel", flush=True)
        if not tried:
            w = waiting()
            print("Instagram: nothing due" + (f"; next {w[0][0]} at {w[0][1].astimezone(posting.IST):%d %b %H:%M} IST" if w else ""))
        else:
            print("Instagram: every due reel was refused this run (alerts sent once per reel)")
        return 0
    try:
        return _post_one(eid)
    except upload.IGRefused as e:
        _mark_refused(eid, str(e)); print(f"{eid}: Instagram refused it on every attempt"); return 1


def _mark_refused(eid: str, err: str) -> None:
    from reelmaker import notify
    r = refused()
    rec = r.get(eid, {"count": 0})
    first = rec.get("count", 0) == 0
    rec.update({"at": datetime.now(timezone.utc).timestamp(), "error": err[:400], "count": rec.get("count", 0) + 1})
    r[eid] = rec
    REFUSED.write_text(json.dumps(r, indent=1, sort_keys=True) + "\n")
    if first:   # one alert per reel, not one per run
        notify.push(f"reelmaker: Instagram refused {eid}",
                    f"Meta refused reel {eid} on every attempt (with and without cover, and re-encoded). It is skipped for "
                    f"{REFUSED_WAIT} and the next due reel posts instead. Error: {err[:300]}", "default")


def _post_one(eid: str) -> int:
    from reelmaker import master, upload, cleanup
    import yaml
    log = posting.upload_log(eid)
    if "instagram" in log:
        print(f"{eid} is already on Instagram: {log['instagram'].get('url', log['instagram']['id'])}"); return 0
    path = episode_path(eid)
    if not path:
        print(f"{eid}: no episode file"); return 1
    ep = yaml.safe_load(path.read_text())
    if not master.get(path):
        print(f"{eid}: no reviewed master to post (deleted, or the episode changed since). Re-run its "
              "review build (render/* branch) to make one; skipping.")
        return 1
    video = ig_copy(master._paths(path)[1])
    caption = upload.texts(ep)["ig_caption"]
    print(f"posting {eid} to Instagram ({video.stat().st_size // 1_000_000} MB)\n--- caption ---\n{caption}\n---", flush=True)
    # our designed cover (reelmaker/cover.py, docs/18), published by covers-set.yml; plain path check, no Pillow needed
    cov = (f"https://raw.githubusercontent.com/ANANT0419/reelmaker/main/status/covers/{eid}.jpg"
           if (posting.ROOT / "status" / "covers" / f"{eid}.jpg").exists() else None)
    print(f"cover: {cov or 'none (Instagram picks the first frame)'}")
    mid = upload.ig_upload(video, caption, cover_url=cov, reencode=ig_safe_copy, link=upload.master_link(eid))
    log = posting.upload_log(eid)
    log["instagram"] = {"id": mid, "at": datetime.now(timezone.utc).timestamp()}
    try:
        import requests
        link = requests.get(f"{upload.IG_API}/{mid}", timeout=30,
                            params={"fields": "permalink", "access_token": os.environ["IG_TOKEN"]}).json()
        if link.get("permalink"):
            log["instagram"]["url"] = link["permalink"]
    except Exception:   # the post is live already; the link is only for the dashboard
        pass
    (posting.UPLOADS / f"{eid}.json").write_text(json.dumps(log, indent=1))
    print("Instagram:", log["instagram"].get("url", mid))
    r = refused()
    if r.pop(eid, None) is not None:
        REFUSED.write_text(json.dumps(r, indent=1, sort_keys=True) + "\n")
    if os.environ.get("GH_TOKEN"):
        cleanup.clean(eid)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        now = datetime.now(timezone.utc)
        print(f"Instagram slots {_cfg()[0]} IST, YouTube first by {_cfg()[1]}; slot open now: {slot_open(now)}")
        for eid, t in waiting():
            print(f"{eid}  {'ready' if t <= now else 'wait '}  from {t.astimezone(posting.IST):%a %d %b %H:%M} IST"
                  + ("" if private.PUBLIC_LOG else f"  ({views_per_hour(eid):.0f} YT views/h)"))   # not in a public workflow log
    elif cmd == "post":
        arg = sys.argv[2] if len(sys.argv) > 2 else None
        if arg and not (len(arg) == 4 and arg.isdigit()):
            sys.exit(f"bad id {arg}")
        sys.exit(post(arg))
    elif cmd == "token":
        token_status()
    else:
        sys.exit(__doc__)
