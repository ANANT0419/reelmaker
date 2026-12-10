"""After a reel is on every platform in its settings (YouTube and, if chosen, Instagram), delete what we no longer need for it (owner, Dec 9: be efficient).

Deleted:  the master release (master-<id>, the full video), review/<id>/ (sheets, frames, photo candidates).
Kept:     the episode YAML (the script and sources, small; lets us rebuild if ever needed),
          episodes/uploads/<id>.json (the YouTube id) and episodes/<id>-upload.md (title/credits as posted).
On the Mac, render-check.yml also removes ~/Desktop/reelmaker/<id>*.mp4 and ~/.reelmaker/work/<id>.

  GH_TOKEN=… python -m reelmaker.cleanup 0013 0017      (or "posted" = every id in episodes/published.json)
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def posted() -> list[str]:
    f = ROOT / "episodes" / "published.json"
    return sorted(json.loads(f.read_text())) if f.exists() else []


def waiting_for(eid: str) -> list[str]:
    """Platforms in the reel's settings that have not posted it yet (episodes/uploads/<id>.json)."""
    from reelmaker import posting
    log = posting.upload_log(eid)
    return [p for p in posting.platforms_for(eid, log) if p not in log]


def clean(eid: str) -> None:
    if eid not in posted():
        print(f"cleanup: {eid} is not posted yet; keeping everything")
        return
    left = waiting_for(eid)
    if left:
        print(f"cleanup: {eid} still waits for {', '.join(left)}; keeping the master")
        return
    r = subprocess.run(["gh", "release", "delete", f"master-{eid}", "--yes", "--cleanup-tag"],
                       cwd=ROOT, capture_output=True, text=True)
    print(f"cleanup: master-{eid} " + ("deleted" if r.returncode == 0 else f"not deleted ({r.stderr.strip()[:80]})"))
    d = ROOT / "review" / eid
    if d.exists():
        shutil.rmtree(d)
        print(f"cleanup: review/{eid} removed")


if __name__ == "__main__":
    ids = sys.argv[1:]
    if ids == ["posted"]:
        ids = posted()
    for i in ids:
        if not (len(i) == 4 and i.isdigit()):
            sys.exit(f"bad id {i}")
        clean(i)
