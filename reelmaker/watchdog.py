"""Pipeline health check, run hourly by .github/workflows/watchdog.yml.

Problems it looks for:
  - the hourly Claude tick has not written status/tick.json for `watchdog_stale_hours` (config/pipeline.json);
    skipped while `claude_tick` is false there
  - render-check runs queued for over an hour (the owner's Mac is off or asleep; only when builder is mac)
  - produce (upload) runs that failed in the last 6 hours
  - scheduler (docs/17-scheduler.md): the clock.yml loop is not running, a scheduled
    slot in the last 3 h started late or never (limits in reelmaker/clock.py LATE), GitHub cron silent with no pinger
  - fewer reels scheduled on YouTube than buffer_min, with nothing building (the channel will run dry)
  - Instagram: a reel over 2 h past its slot and still not posted, a failed instagram run, or the
    60-day IG token within 10 days of expiring (status/ig_token.json)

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


def instagram_checks(problems: list, notes: list) -> None:
    from reelmaker import instagram
    if not posting.config().get("instagram_since"):
        return
    if os.environ.get("HAS_IG") == "false":
        w = instagram.waiting()
        if w:
            problems.append(f"{len(w)} reel(s) wait for Instagram but the IG_TOKEN secret is not set "
                            "(docs/15-instagram-setup.md).")
        return
    # One reel per Instagram slot (docs/15-growth.md §10): a backlog is normal; a missed slot is not.
    s = instagram.last_ig_slot(NOW)
    ready = [eid for eid, t in instagram.waiting() if t <= s]
    if NOW - s >= instagram.SLOT_OPEN and instagram._last_post() < s.timestamp() and ready:
        problems.append(f"Instagram missed its {s.astimezone(posting.IST):%H:%M} IST slot: {' '.join(ready)} ready, nothing posted. "
                        "See the latest 'instagram' run in the Actions tab.")
    failed = [r for r in runs("instagram.yml", status="failure") if NOW - ts(r["created_at"]) < timedelta(hours=6)]
    if failed:
        problems.append(f"{len(failed)} Instagram run(s) failed in the last 6 h: " +
                        " ".join(r["html_url"] for r in failed[:3]))
    try:
        st = json.loads(instagram.TOKEN_STATUS.read_text())
        if not st.get("expires"):
            raise KeyError("never expires")
        left = ts(st["expires"]) - NOW
        if left < timedelta(days=10):
            problems.append(f"The Instagram token expires in {max(left.days, 0)} days ({st['expires'][:10]}). "
                            "Renew it: Actions → instagram-token → Run workflow (needs SECRETS_PAT), or make a new "
                            "token (docs/15-instagram-setup.md steps 4-5).")
        else:
            notes.append(f"Instagram token good for {left.days} more days")
    except (OSError, ValueError, KeyError):
        pass
    notes.append(f"{len(instagram.waiting())} reel(s) waiting for their Instagram slot")


def main() -> int:
    cfg = posting.config()
    problems, notes = [], []

    if not cfg.get("claude_tick", True):   # switched off on purpose (config/pipeline.json)
        notes.append("Claude tick switched off (claude_tick in config/pipeline.json)")
    else:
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

    # Scheduler (docs/17-scheduler.md): the self-renewing clock.yml loop dispatches each scheduled workflow
    # ~30 s after its cron time; GitHub cron and the Claude tick are backups.
    repo = os.environ.get("GITHUB_REPOSITORY")
    if repo:
        from reelmaker import clock
        pinger_ok = clock.loop_alive()
        if not pinger_ok:
            problems.append("The clock loop (clock.yml) is not running, so timed jobs only start when the hourly "
                            "Claude tick restarts it. Actions -> clock -> Run workflow restarts it now. docs/17-scheduler.md.")
        out = subprocess.run(["gh", "api", f"repos/{repo}/actions/runs?event=schedule&per_page=1"],
                             capture_output=True, text=True)
        if out.returncode == 0:
            sr = json.loads(out.stdout).get("workflow_runs") or []
            last = ts(sr[0]["created_at"]) if sr else None
            hours = float(cfg.get("cron_stale_hours", 3))
            if last is None or NOW - last > timedelta(hours=hours):
                msg = ("GitHub's own cron has not fired in " +
                       (f"{(NOW - last).total_seconds() / 3600:.0f} h" if last else "the run history"))
                if pinger_ok:
                    notes.append(msg + " (fine: the clock loop covers it)")
                else:
                    problems.append(msg + ". docs/17-scheduler.md.")
        # Slots of the last 3 h that started late or not at all (on-time limits in reelmaker/clock.py LATE).
        try:
            rows = clock.lateness(NOW, hours=3)
            bad = [r for r in rows if not r["ok"]]
            for r in bad[:6]:
                when = "never ran" if r["run"] is None else f"ran {r['late_min']:.0f} min late"
                problems.append(f"{r['workflow']} slot {r['slot'].astimezone(posting.IST):%H:%M} IST {when}.")
            if rows:
                notes.append(f"{len(rows) - len(bad)}/{len(rows)} scheduled slots on time in the last 3 h")
        except Exception as e:  # never let the timing check break the watchdog
            notes.append(f"(slot timing check failed: {str(e)[:150]})")

    queued = [r for r in runs("render-check.yml", status="queued")
              if NOW - ts(r["created_at"]) > timedelta(hours=1)]
    if queued and cfg.get("builder", "mac") == "mac":   # builder github: GitHub's runners, no Mac to wait for
        problems.append(f"{len(queued)} build(s) waiting over an hour for the Mac: it is probably off or asleep.")
    elif queued:
        notes.append(f"{len(queued)} build(s) queued over an hour on GitHub's runners (builder: github).")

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

    instagram_checks(problems, notes)

    print("PROBLEMS:" if problems else "All healthy.")
    for p in problems:
        print(" -", p)
    for n in notes:
        print(" ·", n)
    return 1 if problems else 0


def publish(code: str, issue: str, report: str = "report.txt", dry: bool = False) -> None:
    """Keep status/watchdog.json ({ok, problems, issue}) on main for the control room dashboard, whose key may
    not read issues. Written through the contents API only when the state changes, so no hourly commits."""
    import base64
    repo = os.environ.get("GITHUB_REPOSITORY")
    probs = [l[3:].strip() for l in Path(report).read_text().splitlines() if l.startswith(" - ")]
    new = {"ok": code == "0", "problems": probs, "issue": issue or None}
    path = f"repos/{repo}/contents/status/watchdog.json"
    got = subprocess.run(["gh", "api", path + "?ref=main"], capture_output=True, text=True)
    sha, old = "", None
    if got.returncode == 0:
        cur = json.loads(got.stdout)
        sha = cur.get("sha", "")
        try:
            old = json.loads(base64.b64decode(cur["content"]))
        except (KeyError, ValueError):
            old = None
    if old == new:
        print("status/watchdog.json unchanged")
        return
    body = json.dumps(new, indent=1) + "\n"
    args = ["gh", "api", "-X", "PUT", path, "-f", f"message=watchdog: {'healthy' if new['ok'] else 'needs attention'}",
            "-f", "content=" + base64.b64encode(body.encode()).decode(), "-f", "branch=main"] + (["-f", f"sha={sha}"] if sha else [])
    if dry:
        print("would write:", body)
        return
    from reelmaker import notify   # phone push when the problem list changes (docs/17-scheduler.md 'Alerts')
    if new["ok"]:
        notify.push("reelmaker: healthy again", "The watchdog found no problems.", "low", "white_check_mark")
    else:
        notify.push(f"reelmaker needs attention ({len(probs)})", "\n".join("- " + x for x in probs)
                    + (f"\n{issue}" if issue else ""))
    out = subprocess.run(args, capture_output=True, text=True)
    print("status/watchdog.json written" if out.returncode == 0 else f"could not write status/watchdog.json: {out.stderr[:200]}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["publish"]:
        publish(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "", dry="--dry" in sys.argv)
        sys.exit(0)
    sys.exit(main())
