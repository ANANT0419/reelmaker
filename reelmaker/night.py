"""Night render: the Mac only renders when the owner says "go" (owner, Dec 22: rendering slows the Mac).

config/pipeline.json  mac_render: "night" | "anytime" (default anytime)
  night_start_ist       "23:00"  when the owner normally starts it (only used for the fallback maths)
  night_max_wait_hours  20       a held job older than this builds on GitHub instead

In night mode a build meant for the Mac (render-check, and any other Mac job that calls `gate`) is HELD: its
`pick` job writes an entry to status/night-queue.json (on main, the dashboard shows it) and the build is
skipped. The owner starts them all with one tap: workflow `night-render.yml` (dashboard button "Start night
render", or the lead runs it when the owner says "render now"), which dispatches each held job in order with
`release=true`. A held job that would miss its time (a special's `special_at` minus 2 h, or the max wait) is
sent to GitHub's cloud instead: the clock's check step runs `expire` every 5 min.

  gate     env BUILDER TEST RELEASE WHERE EPISODES KEY WORKFLOW REF [INPUTS JSON]; prints "BUILDER github"
           (fell back) and/or "HOLD true" (held and queued); nothing = run as before.
  release  [all|expired] [where]   dispatch held jobs, drop them from the queue, ntfy
  expire   dispatch night-render.yml (only=expired) if any held job is past its deadline (no token writes)

A workflow that wants night mode needs a boolean `release` input and a `where` input (see render-check.yml),
calls `gate` in its first job and skips its Mac job when the answer is HOLD. stdlib only; needs gh + GH_TOKEN.
"""
import base64
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "ANANT0419/reelmaker")
QUEUE = "status/night-queue.json"
IST = timezone(timedelta(hours=5, minutes=30))


def now() -> datetime:
    return datetime.now(timezone.utc)


def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True)


def cfg() -> dict:
    try:
        return json.loads((ROOT / "config" / "pipeline.json").read_text())
    except (OSError, ValueError):
        return {}


# ---- the queue: status/night-queue.json on main (read-modify-write with the file's sha, retried) ----
def read_queue() -> tuple[list, str | None]:
    r = gh(f"repos/{REPO}/contents/{QUEUE}?ref=main")
    if r.returncode:
        return [], None
    d = json.loads(r.stdout)
    try:
        return json.loads(base64.b64decode(d["content"]) or b"[]"), d["sha"]
    except ValueError:
        return [], d["sha"]


def update_queue(fn, why: str) -> bool:
    for i in range(5):
        q, sha = read_queue()
        args = [f"repos/{REPO}/contents/{QUEUE}", "-X", "PUT", "-f", f"message=night queue: {why} [skip ci]",
                "-f", "branch=main",
                "-f", "content=" + base64.b64encode(json.dumps(fn(q), indent=1).encode()).decode()]
        if sha:
            args += ["-f", f"sha={sha}"]
        if gh(*args).returncode == 0:
            return True
        time.sleep(2 + i * 3)
    print("could not update", QUEUE, file=sys.stderr)
    return False


# ---- when must it be done by ----
def special_at(ep: str, ref: str) -> datetime | None:
    r = gh("-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/episodes/{ep}.yaml?ref={ref}")
    m = re.search(r"^special_at:\s*[\"']?([0-9T:\-+.Z ]+?)[\"']?\s*(?:#.*)?$", r.stdout, re.M) if r.returncode == 0 else None
    if not m:
        return None
    t = datetime.fromisoformat(m.group(1).strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def next_night_start(t: datetime, c: dict) -> datetime:
    h, m = (int(x) for x in str(c.get("night_start_ist", "23:00")).split(":"))
    s = t.astimezone(IST).replace(hour=h, minute=m, second=0, microsecond=0)
    return (s if s >= t.astimezone(IST) else s + timedelta(days=1)).astimezone(timezone.utc)


def gate() -> None:
    e, c = os.environ, cfg()
    if (e.get("BUILDER") != "mac" or e.get("RELEASE") == "true" or e.get("TEST") == "true" or e.get("WHERE")
            or c.get("mac_render", "anytime") != "night"):
        return
    t = now()
    eps = e.get("EPISODES", "").split()
    deadline = t + timedelta(hours=float(c.get("night_max_wait_hours", 20)))
    for ep in eps:
        sp = special_at(ep, e.get("SHA") or "main")
        if sp:
            deadline = min(deadline, sp - timedelta(hours=2))
    if deadline < next_night_start(t, c) + timedelta(hours=1):
        print("BUILDER github")
        print("night mode: this job can't wait for the night start (posting time); building on GitHub", file=sys.stderr)
        return
    entry = {"key": e.get("KEY", "?"), "workflow": e.get("WORKFLOW", "render-check.yml"), "ref": e.get("REF", "main"),
             "inputs": json.loads(e.get("INPUTS") or "{}"), "what": " ".join(eps) or e.get("WHAT", ""),
             "held_at": iso(t), "deadline": iso(deadline)}
    if update_queue(lambda q: [x for x in q if x.get("key") != entry["key"]] + [entry], f"hold {entry['key']}"):
        print("HOLD true")
        print(f"held for the night render: {entry['what']} (builds on GitHub if not started by {entry['deadline']})", file=sys.stderr)


# ---- start them ----
def dispatch(x: dict, where: str) -> bool:
    args = [f"repos/{REPO}/actions/workflows/{x['workflow']}/dispatches", "-X", "POST", "-f", f"ref={x['ref']}",
            "-f", "inputs[release]=true"]
    if where:
        args += ["-f", f"inputs[where]={where}"]
    for k, v in (x.get("inputs") or {}).items():
        args += ["-f", f"inputs[{k}]={v}"]
    r = gh(*args)
    if r.returncode:
        print(f"dispatch {x['key']} failed: {r.stderr.strip()[:200]}", file=sys.stderr)
    return r.returncode == 0


def release(only: str = "all", where: str = "") -> int:
    q, _ = read_queue()
    sel = sorted((x for x in q if only == "all" or ts(x["deadline"]) <= now()), key=lambda x: x["held_at"])
    done = [x["key"] for x in sel if dispatch(x, where)]
    if done:
        update_queue(lambda q: [x for x in q if x["key"] not in done], f"released {len(done)}")
    lines = [f"{'started' if x['key'] in done else 'FAILED to start'}: {x['what']} ({x['ref']})" for x in sel]
    print("\n".join(lines) or "nothing held")
    try:
        from reelmaker import notify
        if sel:
            notify.push("Night render " + ("started" if only == "all" else "fallback to GitHub"),
                        "\n".join(lines), "default" if len(done) == len(sel) else "high", "movie_camera")
    except Exception as ex:  # an alert must never break the job
        print("notify failed:", str(ex)[:100])
    return 0 if len(done) == len(sel) else 1


def expire() -> None:
    try:
        q = json.loads((ROOT / QUEUE).read_text())
    except (OSError, ValueError):
        return
    if any(ts(x["deadline"]) <= now() for x in q):
        r = gh(f"repos/{REPO}/actions/workflows/night-render.yml/dispatches", "-X", "POST", "-f", "ref=main",
               "-f", "inputs[only]=expired", "-f", "inputs[where]=github")
        print("night: held job(s) past their deadline -> night-render (GitHub)", "ok" if r.returncode == 0 else r.stderr[:150])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["gate"]:
        gate()
    elif a[:1] == ["release"]:
        sys.exit(release(a[1] if len(a) > 1 else "all", a[2] if len(a) > 2 else ""))
    elif a[:1] == ["expire"]:
        expire()
    else:
        print(__doc__)
