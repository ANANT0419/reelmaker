"""Pipeline health check, run hourly by .github/workflows/watchdog.yml.

Problems it looks for:
  - the hourly Claude tick has not written status/tick.json for `watchdog_stale_hours` (config/pipeline.json)
  - render-check runs queued for over an hour (the owner's Mac is off or asleep)
  - produce (upload) runs that failed in the last 6 hours
  - fewer reels scheduled on YouTube than buffer_min, with nothing building (the channel will run dry)

Prints a plain report; exits 1 if there is a problem. Needs GH_TOKEN and GITHUB_REPOSITORY for the run checks.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from reelmaker import posting

ROOT = Path(__file__).resolve().parent.parent
NOW = datetime.now(timezone.utc)


def ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def runs(workflow: str, **params) -> list[dict]:
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not repo:
        return []
    q = "&".join(f"{k}={v}" for k, v in {"per_page": 30, **params}.items())
    out = subprocess.run(["gh", "api", f"repos/{repo}/actions/workflows/{workflow}/runs?{q}"],
                         capture_output=True, text=True)
    if out.returncode:
        print(f"(could not read {workflow} runs: {out.stderr.strip()[:200]})")
        return []
    return json.loads(out.stdout).get("workflow_runs", [])


def main() -> int:
    cfg = posting.config()
    problems, notes = [], []

    hb = ROOT / "status" / "tick.json"
    try:
        beat = json.loads(hb.read_text())
        age = NOW - ts(beat["at"])
        line = f"last Claude tick {age.total_seconds() / 3600:.1f} h ago: {beat.get('summary', '')}"
        if age > timedelta(hours=float(cfg.get("watchdog_stale_hours", 3))):
            problems.append("The hourly Claude tick has stopped. " + line +
                            ". Check the session 'Reelmaker: pipeline ticks (24/7)' and the scheduled task "
                            "'reelmaker pipeline tick' (docs/14-continuous.md, 'How the tick is wired').")
        else:
            notes.append(line)
    except (OSError, ValueError, KeyError):
        problems.append("status/tick.json is missing or unreadable: the Claude tick is not reporting.")

    queued = [r for r in runs("render-check.yml", status="queued")
              if NOW - ts(r["created_at"]) > timedelta(hours=1)]
    if queued:
        problems.append(f"{len(queued)} build(s) waiting over an hour for the Mac: it is probably off or asleep.")

    failed = [r for r in runs("produce.yml", status="failure")
              if NOW - ts(r["created_at"]) < timedelta(hours=6)]
    if failed:
        problems.append(f"{len(failed)} upload run(s) failed in the last 6 h: " +
                        " ".join(r["html_url"] for r in failed[:3]))

    ahead = posting.scheduled_ahead()
    ready = sum(1 for _, _, s in posting.queue() if s == "due")
    notes.append(f"{ahead} reels scheduled on YouTube, {ready} ready to upload (keep {cfg['buffer_min']}-{cfg['buffer_max']})"
                 + (", uploads PAUSED in config" if cfg.get("paused") else ""))
    building = runs("render-check.yml", status="in_progress") + runs("render-check.yml", status="queued")
    if ahead + ready < cfg["buffer_min"] and not building and not cfg.get("paused"):
        problems.append(f"Only {ahead + ready} reels queued (want {cfg['buffer_min']}+) and nothing is building.")

    print("PROBLEMS:" if problems else "All healthy.")
    for p in problems:
        print(" -", p)
    for n in notes:
        print(" ·", n)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
