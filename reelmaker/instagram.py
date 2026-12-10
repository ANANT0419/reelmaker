"""Instagram Reels at the YouTube slot time (the Instagram API publishes at once; it cannot schedule).

Run every 15 min by .github/workflows/instagram.yml. Each run posts at most ONE reel: the oldest whose
public time (YouTube publishAt, see posting.slot_time) has passed and that is not on Instagram yet. It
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

from reelmaker import posting

ROOT = Path(__file__).resolve().parent.parent
TOKEN_STATUS = ROOT / "status" / "ig_token.json"
LATE = timedelta(hours=2)        # the watchdog warns when a due reel is this late
MIN_GAP = timedelta(minutes=60)  # never two Instagram posts closer than this (slots are 75 min apart)


def episode_path(eid: str) -> Path | None:
    return next(iter(sorted(posting.EPISODES.glob(f"{eid}-*.yaml"))), None)


def waiting(now: datetime | None = None) -> list[tuple[str, datetime]]:
    """(id, public time) of reels that must go to Instagram and haven't, oldest first."""
    rows = []
    for f in posting.UPLOADS.glob("[0-9][0-9][0-9][0-9].json"):
        eid = f.stem
        log = json.loads(f.read_text())
        if "instagram" in log or "instagram" not in posting.platforms_for(eid, log):
            continue
        rows.append((eid, posting.slot_time(log)))
    return sorted(rows, key=lambda r: (r[1], r[0]))


def due(now: datetime | None = None) -> list[tuple[str, datetime]]:
    now = now or datetime.now(timezone.utc)
    return [r for r in waiting() if r[1] <= now]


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


def post(eid: str | None = None) -> int:
    from reelmaker import master, upload, cleanup
    import yaml
    token_status()
    if eid is None:
        if posting.PAUSED:
            print("paused in config/pipeline.json; nothing posted"); return 0
        last = max([l["instagram"]["at"] for l in map(json.loads, (f.read_text() for f in posting.UPLOADS.glob("*.json")))
                    if isinstance(l.get("instagram"), dict) and l["instagram"].get("at")] or [0])
        gap = datetime.now(timezone.utc).timestamp() - last
        if gap < MIN_GAP.total_seconds():   # catching up after a pause: keep posts apart, no bursts
            print(f"Instagram: last post {gap / 60:.0f} min ago; waiting (min gap {MIN_GAP})"); return 0
        for cand, _ in due():
            p = episode_path(cand)
            if p and master.check(p):
                eid = cand
                break
            print(f"{cand}: due but has no reviewed master; skipped (re-run its review build to make one)")
        else:
            w = waiting()
            print("Instagram: nothing due" + (f"; next {w[0][0]} at {w[0][1]:%d %b %H:%M} UTC" if w else ""))
            return 0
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
    video = master._paths(path)[1]
    caption = upload.texts(ep)["ig_caption"]
    print(f"posting {eid} to Instagram ({video.stat().st_size // 1_000_000} MB)\n--- caption ---\n{caption}\n---", flush=True)
    mid = upload.ig_upload(video, caption)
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
    if os.environ.get("GH_TOKEN"):
        cleanup.clean(eid)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        now = datetime.now(timezone.utc)
        for eid, t in waiting():
            print(f"{eid}  {'DUE ' if t <= now else 'wait'}  {t.astimezone(posting.IST):%a %d %b %H:%M} IST")
    elif cmd == "post":
        arg = sys.argv[2] if len(sys.argv) > 2 else None
        if arg and not (len(arg) == 4 and arg.isdigit()):
            sys.exit(f"bad id {arg}")
        sys.exit(post(arg))
    elif cmd == "token":
        token_status()
    else:
        sys.exit(__doc__)
