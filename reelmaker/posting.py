"""Per-episode publishing settings and the posting queue (standard library only).

The Studio dashboard writes one file per episode, episodes/settings/<id>.json. The episode YAML
(the script, owned by the writing session) is never rewritten by the dashboard.

  {
    "approved": true,                       # default true for ready episodes; false = hold it
    "platforms": ["youtube"],
    "privacy": "private",                   # private | unlisted | public (YouTube)
    "publish_at": null,                     # null = as soon as ready (owner, Dec 9); a time = not before
    "title": "...", "caption": "...", "hashtags": ["#a", "#b"]   # optional overrides of the upload text
  }

  python -m reelmaker.posting next      print the next due episode path (empty if none)
  python -m reelmaker.posting list      show the queue with each episode's state
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EPISODES = ROOT / "episodes"
SETTINGS = EPISODES / "settings"
PUBLISHED = EPISODES / "published.json"

DEFAULTS = {"approved": True,   # status: ready = the owner approved it; the Studio can hold one (approved: false)
            "platforms": ["youtube", "instagram"], "privacy": "private", "publish_at": None}
# Instagram also needs config instagram_since (posting.platforms_for); it posts at the YouTube slot time.
PLATFORMS = {"youtube", "instagram"}
PRIVACY = {"private", "unlisted", "public"}


def load(ep_id: str) -> dict:
    """Settings for one episode, with defaults filled in and bad values dropped."""
    s = dict(DEFAULTS)
    f = SETTINGS / f"{ep_id}.json"
    if f.exists():
        try:
            raw = json.loads(f.read_text())
        except ValueError:
            print(f"warning: {f} is not valid JSON; using defaults", file=sys.stderr)
            raw = {}
        if isinstance(raw, dict):
            s.update(raw)
    s["approved"] = s.get("approved") is True
    s["platforms"] = [p for p in (s.get("platforms") or []) if p in PLATFORMS]
    if s.get("privacy") not in PRIVACY:
        s["privacy"] = "private"
    return s


def publish_time(s: dict) -> datetime | None:
    v = s.get("publish_at")
    if not v:
        return None
    try:
        t = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        print(f"warning: bad publish_at {v!r}; treating the episode as unscheduled-and-held", file=sys.stderr)
        return datetime.max.replace(tzinfo=timezone.utc)
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def episode_id(path: Path) -> str:
    m = re.search(r'^id:\s*"?(\d{4})"?', path.read_text(), re.M)
    return m.group(1) if m else path.name[:4]


def is_ready(path: Path) -> bool:
    """`status: ready` at the top level of the YAML (claims also have a status key, indented)."""
    return re.search(r"^status:\s*ready\b", path.read_text(), re.M) is not None


def published() -> set[str]:
    return set(json.loads(PUBLISHED.read_text())) if PUBLISHED.exists() else set()


def queue(now: datetime | None = None) -> list[tuple[Path, dict, str]]:
    """Every ready, unpublished episode with its settings and a state: due, scheduled, held."""
    now = now or datetime.now(timezone.utc)
    done = published()
    rows = []
    for p in sorted(EPISODES.glob("[0-9][0-9][0-9][0-9]-*.yaml")):
        if not is_ready(p):
            continue
        eid = episode_id(p)
        if eid in done:
            continue
        s = load(eid)
        t = publish_time(s)
        if not s["approved"] or not s["platforms"]:
            state = "held"
        elif t is None or t <= now:
            state = "due"
        else:
            state = "scheduled"
        rows.append((p, s, state))
    far = datetime.max.replace(tzinfo=timezone.utc)
    rows.sort(key=lambda r: (publish_time(r[1]) or datetime.min.replace(tzinfo=timezone.utc), r[0].name) if r[2] != "held" else (far, r[0].name))
    return rows


# YouTube public slots, buffer size and pause live in config/pipeline.json (owner/dashboard can change them).
# Owner, Dec 10: 4 morning + 4 evening, 75 min apart, India time; keep 10-15 reels scheduled ahead.
CONFIG = ROOT / "config" / "pipeline.json"
_DEFAULT = {"youtube_slots_ist": ["07:00", "08:15", "09:30", "10:45", "18:00", "19:15", "20:30", "21:45"],
            "buffer_min": 10, "buffer_max": 15, "paused": False,
            "instagram_since": None}   # ISO time: reels whose YouTube slot is on/after it also go to Instagram


def config() -> dict:
    c = dict(_DEFAULT)
    try:
        c.update(json.loads(CONFIG.read_text()))
    except (OSError, ValueError) as e:
        print(f"warning: {CONFIG.name} unreadable ({e}); using defaults", file=sys.stderr)
    slots = [s for s in c["youtube_slots_ist"] if re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(s))]
    c["youtube_slots_ist"] = sorted(set(slots)) or _DEFAULT["youtube_slots_ist"]
    return c


_C = config()
SLOTS_IST = _C["youtube_slots_ist"]
BUFFER_MAX = int(_C["buffer_max"])
BUFFER_MIN = int(_C["buffer_min"])    # below this, the pipeline tick should be making more
PAUSED = bool(_C["paused"])           # true = upload nothing new (already-scheduled reels still go public)
IST = timezone(timedelta(hours=5, minutes=30))
UPLOADS = EPISODES / "uploads"


def scheduled_times() -> list[datetime]:
    out = []
    for f in UPLOADS.glob("*.json"):
        at = (json.loads(f.read_text()).get("youtube") or {}).get("publish_at")
        if at:
            out.append(datetime.fromisoformat(at.replace("Z", "+00:00")))
    return out


def scheduled_ahead(now: datetime | None = None) -> int:
    """How many uploaded reels are still waiting for their public time."""
    now = now or datetime.now(timezone.utc)
    return sum(1 for t in scheduled_times() if t > now)


def slot_time(log: dict) -> datetime | None:
    """When a reel goes (or went) public: its YouTube slot, else its YouTube upload time, else when it
    was queued for Instagram only (episodes/uploads/<id>.json)."""
    yt = log.get("youtube") or {}
    if yt.get("publish_at"):
        return datetime.fromisoformat(yt["publish_at"].replace("Z", "+00:00"))
    for t in (yt.get("at"), log.get("instagram_at")):
        if t:
            return datetime.fromtimestamp(float(t), timezone.utc)
    return None


def upload_log(ep_id: str) -> dict:
    f = UPLOADS / f"{ep_id}.json"
    return json.loads(f.read_text()) if f.exists() else {}


def platforms_for(ep_id: str, log: dict | None = None) -> list[str]:
    """The platforms a reel must reach. Instagram counts only for reels whose public time is on or after
    config instagram_since (unset = Instagram off), so older reels whose masters are gone don't wait forever."""
    log = upload_log(ep_id) if log is None else log
    ps = load(ep_id)["platforms"]
    since = config().get("instagram_since")
    if "instagram" in ps:
        t = slot_time(log)
        try:
            st = datetime.fromisoformat(str(since).replace("Z", "+00:00")) if since else None
            st = st.replace(tzinfo=timezone.utc) if st and not st.tzinfo else st
            ok = st is not None and t is not None and t >= st
        except ValueError:
            ok = False
        if not ok:
            ps = [p for p in ps if p != "instagram"]
    return ps


def next_slot(now: datetime | None = None) -> datetime:
    """The first free slot after both now (+20 min) and the last scheduled reel, so they go out in order."""
    now = now or datetime.now(timezone.utc)
    after = max([now + timedelta(minutes=20)] + scheduled_times())
    day = after.astimezone(IST).date()
    for d in range(30):
        for hm in SLOTS_IST:
            h, m = map(int, hm.split(":"))
            t = datetime(day.year, day.month, day.day, h, m, tzinfo=IST) + timedelta(days=d)
            if t > after:
                return t.astimezone(timezone.utc)
    raise RuntimeError("no slot in 30 days")


def next_due(now: datetime | None = None) -> Path | None:
    """The approved episode whose publish time passed longest ago (unscheduled ones first).
    None while BUFFER_MAX reels are already scheduled on YouTube."""
    if PAUSED or scheduled_ahead(now) >= BUFFER_MAX:
        return None
    for p, _, state in queue(now):
        if state == "due":
            return p
    return None


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "next":
        p = next_due()
        print(p.relative_to(ROOT) if p else "")
    elif cmd == "buffer":
        print(f"{scheduled_ahead()} scheduled ahead (keep {BUFFER_MIN}-{BUFFER_MAX}); next slot {next_slot().astimezone(IST):%a %d %b %H:%M} IST"
              + ("; PAUSED" if PAUSED else ""))
    elif cmd == "list":
        for p, s, state in queue():
            print(f"{state:9} {p.name:32} {','.join(s['platforms']) or '-':18} {s['privacy']:8} {s.get('publish_at') or 'asap'}")
    else:
        sys.exit(__doc__)
