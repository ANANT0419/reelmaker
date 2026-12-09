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
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EPISODES = ROOT / "episodes"
SETTINGS = EPISODES / "settings"
PUBLISHED = EPISODES / "published.json"

DEFAULTS = {"approved": True,   # status: ready = the owner approved it; the Studio can hold one (approved: false)
            "platforms": ["youtube"], "privacy": "private", "publish_at": None}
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


def next_due(now: datetime | None = None) -> Path | None:
    """The approved episode whose publish time passed longest ago (unscheduled ones first)."""
    for p, _, state in queue(now):
        if state == "due":
            return p
    return None


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "next":
        p = next_due()
        print(p.relative_to(ROOT) if p else "")
    elif cmd == "list":
        for p, s, state in queue():
            print(f"{state:9} {p.name:32} {','.join(s['platforms']) or '-':18} {s['privacy']:8} {s.get('publish_at') or 'asap'}")
    else:
        sys.exit(__doc__)
