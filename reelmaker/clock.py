"""Backstop for GitHub cron: the hourly Claude tick runs this so scheduled workflows run even when
GitHub's `schedule` events don't fire (Dec 10: almost none ever fired on this repo; docs/14-continuous.md).

For every workflow in .github/workflows with `schedule:` crons, it finds the latest cron time in the last
LOOKBACK hours. If the workflow has no run (any event) created at or after that time, it dispatches it on
main with `workflow_dispatch`. So a double run can't happen from the clock, and when GitHub cron works
again the clock simply finds those runs and does nothing. Every one of these workflows is idempotent
(watchdog, trends, stats, instagram slot check, produce fallback), so an overlap would be harmless anyway.

Workflows whose dispatch has an input `scheduled` get scheduled=true, so they behave exactly like a
cron run (produce: only if something is due; trends: its own YouTube hours).

Who runs it (docs/17-scheduler.md): .github/workflows/clock.yml runs `--loop`: it stays up ~5h45m, dispatches
each slot ~30 s after its cron time, then starts its own successor. The hourly Claude tick (step 0a) runs
`--ensure-loop`: it restarts the loop if the chain broke, and dispatches missed slots itself.

  python -m reelmaker.clock             dispatch what is due, print what it did
  python -m reelmaker.clock --dry       only print
  python -m reelmaker.clock --report    how late each slot of the last 24 h ran (exit 1 if any was too late)
  python -m reelmaker.clock --loop 345  (clock.yml) keep dispatching for 345 min, then start the next clock run
  python -m reelmaker.clock --ensure-loop   (the tick) also restart the clock loop if none is running

Needs the gh CLI with a token that may dispatch workflows (GH_TOKEN, or the session's gh).
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY") or "ANANT0419/reelmaker"
LOOKBACK = timedelta(hours=3)     # older missed slots are not worth running late (the next one comes)
SLACK = timedelta(minutes=2)      # a cron run is created a little after its time; never before
SKIP = {"instagram-token.yml"}    # monthly; the watchdog warns about the token long before it expires
# "On time" per job (docs/17-scheduler.md): a slot whose first run starts later than this is late.
LATE = {"instagram.yml": timedelta(minutes=10), "produce.yml": timedelta(minutes=30)}
LATE_DEFAULT = timedelta(minutes=20)  # watchdog, trends, stats


def _field(spec: str, lo: int, hi: int) -> set[int]:
    out: set[int] = set()
    for part in spec.split(","):
        rng, _, step = part.partition("/")
        if rng == "*":
            a, b = lo, hi
        elif "-" in rng:
            a, b = (int(x) for x in rng.split("-"))
        else:
            a = b = int(rng)
            if step:
                b = hi
        out.update(range(a, b + 1, int(step or 1)))
    return out


def matches(cron: str, t: datetime) -> bool:
    """Standard 5-field cron in UTC (GitHub's). Day-of-week 0 or 7 = Sunday."""
    m, h, dom, mon, dow = cron.split()
    dows = {d % 7 for d in _field(dow, 0, 7)}
    day_ok_dom, day_ok_dow = t.day in _field(dom, 1, 31), (t.isoweekday() % 7) in dows
    if dom != "*" and dow != "*":
        day_ok = day_ok_dom or day_ok_dow
    else:
        day_ok = day_ok_dom and day_ok_dow
    return t.minute in _field(m, 0, 59) and t.hour in _field(h, 0, 23) and t.month in _field(mon, 1, 12) and day_ok


def last_fire(crons: list[str], now: datetime) -> datetime | None:
    t = now.replace(second=0, microsecond=0)
    end = now - LOOKBACK
    while t >= end:
        if any(matches(c, t) for c in crons):
            return t
        t -= timedelta(minutes=1)
    return None


def workflows() -> list[tuple[str, list[str], bool]]:
    """(file name, crons, dispatch takes a 'scheduled' input)"""
    out = []
    for f in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        d = yaml.safe_load(f.read_text())
        on = d.get(True) or d.get("on") or {}
        if not isinstance(on, dict) or "workflow_dispatch" not in on or f.name in SKIP:
            continue
        crons = [c["cron"] for c in on.get("schedule") or []]
        if crons:
            inputs = (on.get("workflow_dispatch") or {}).get("inputs") or {}
            out.append((f.name, crons, "scheduled" in inputs))
    return out


def gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True)


def latest_run(wf: str) -> datetime | None:
    r = gh(f"repos/{REPO}/actions/workflows/{wf}/runs?per_page=1")
    if r.returncode:
        raise RuntimeError(f"could not read {wf} runs: {r.stderr.strip()[:200]}")
    runs = json.loads(r.stdout).get("workflow_runs") or []
    return datetime.fromisoformat(runs[0]["created_at"].replace("Z", "+00:00")) if runs else None


def slots(crons: list[str], start: datetime, end: datetime) -> list[datetime]:
    out, t = [], start.replace(second=0, microsecond=0) + timedelta(minutes=1)
    while t <= end:
        if any(matches(c, t) for c in crons):
            out.append(t)
        t += timedelta(minutes=1)
    return out


def run_times(wf: str, since: datetime) -> list[datetime]:
    r = gh(f"repos/{REPO}/actions/workflows/{wf}/runs?per_page=100&created=>={since:%Y-%m-%dT%H:%M:%SZ}")
    if r.returncode:
        raise RuntimeError(f"could not read {wf} runs: {r.stderr.strip()[:200]}")
    return sorted(datetime.fromisoformat(x["created_at"].replace("Z", "+00:00"))
                  for x in json.loads(r.stdout).get("workflow_runs") or [])


def lateness(now: datetime, hours: float = 24) -> list[dict]:
    """Each cron slot in the last `hours` (old enough to judge): when its first run started, and if on time.
    A slot is covered by the first run (any event) created from SLACK before it until the next slot."""
    out = []
    since = now - timedelta(hours=hours)
    for wf, crons, _ in workflows():
        limit = LATE.get(wf, LATE_DEFAULT)
        ss = [t for t in slots(crons, since, now) if now - t > limit]
        if not ss:
            continue
        rt = run_times(wf, since - SLACK)
        for i, t in enumerate(ss):
            nxt = ss[i + 1] if i + 1 < len(ss) else now
            first = next((x for x in rt if t - SLACK <= x < nxt), None)
            delay = (first - t) if first else None
            out.append({"workflow": wf, "slot": t, "run": first,
                        "late_min": None if delay is None else round(max(delay.total_seconds(), 0) / 60, 1),
                        "ok": delay is not None and delay <= limit})
    return out


def report(now: datetime, hours: float = 24) -> int:
    rows = lateness(now, hours)
    for r in sorted(rows, key=lambda r: (r["slot"], r["workflow"])):
        late = "MISSED" if r["run"] is None else f"+{r['late_min']:.1f} min"
        print(f"{r['slot']:%m-%d %H:%M}Z  {r['workflow']:<16} {late:>12}  {'ok' if r['ok'] else 'LATE'}")
    bad = [r for r in rows if not r["ok"]]
    print(f"{len(rows) - len(bad)}/{len(rows)} slots on time in the last {hours:g} h")
    return 1 if bad else 0


def next_fire(now: datetime) -> datetime:
    """The next cron minute of any scheduled workflow after now (at most a day ahead)."""
    crons = [c for _, cs, _ in workflows() for c in cs]
    t = now.replace(second=0, microsecond=0) + timedelta(minutes=1)
    for _ in range(24 * 60):
        if any(matches(c, t) for c in crons):
            return t
        t += timedelta(minutes=1)
    return t


def loop_alive() -> bool:
    """True if another clock run has its `loop` job running or waiting (the self-renewing loop is alive)."""
    me = os.environ.get("GITHUB_RUN_ID", "")
    for st in ("in_progress", "queued", "pending", "waiting"):
        r = gh(f"repos/{REPO}/actions/workflows/clock.yml/runs?status={st}&per_page=20")
        if r.returncode:
            continue
        for run in json.loads(r.stdout).get("workflow_runs") or []:
            if str(run["id"]) == me:
                continue
            if run.get("name") == "clock (hand-over)":   # its loop job starts right after its check job
                return True
            j = gh(f"repos/{REPO}/actions/runs/{run['id']}/jobs")
            if j.returncode == 0 and any(x["name"] in ("loop", "tick") and x["status"] in ("in_progress", "queued", "waiting", "pending")
                                         for x in json.loads(j.stdout).get("jobs") or []):
                return True
    return False


def start_loop(handover: bool = False) -> bool:
    r = gh("-X", "POST", f"repos/{REPO}/actions/workflows/clock.yml/dispatches", "-f", "ref=main",
           *(["-f", "inputs[handover]=true"] if handover else []))
    return r.returncode == 0


def run_loop(minutes: float) -> int:
    """Inside clock.yml: stay up `minutes`, dispatching each slot ~30 s after its cron time (and checking at
    least every 15 min), then start the next clock run, which waits in the 'clock' concurrency group until
    this one ends. So one clock run is always alive without any outside service."""
    import time
    from reelmaker import notify
    end = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    alerted: set = set()
    while True:
        # pick up changed cron lines (shallow checkout: fetch the tip and move to it)
        code = [(ROOT / "reelmaker" / f).read_bytes() for f in ("clock.py", "notify.py")]
        if subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "main"], capture_output=True).returncode == 0:
            subprocess.run(["git", "reset", "-q", "--hard", "FETCH_HEAD"], capture_output=True)
            if [(ROOT / "reelmaker" / f).read_bytes() for f in ("clock.py", "notify.py")] != code:
                left = max((end - datetime.now(timezone.utc)).total_seconds() / 60, 0)
                print(f"clock code changed on main: restarting with it ({left:.0f} min left)")
                sys.stdout.flush()
                os.execv(sys.executable, [sys.executable, "-u", "-m", "reelmaker.clock", "--loop", f"{left:.1f}"])
        main([])
        now = datetime.now(timezone.utc)
        try:   # phone alert once per slot that is over its on-time limit (seen within ~16 min of that)
            for r in lateness(now, hours=2):
                key = (r["workflow"], r["slot"])
                limit = LATE.get(r["workflow"], LATE_DEFAULT)
                if r["ok"] or key in alerted or now - r["slot"] > limit + timedelta(minutes=16):
                    continue
                alerted.add(key)
                ist = r["slot"] + timedelta(hours=5, minutes=30)
                what = "did not start" if r["run"] is None else f"started {r['late_min']:.0f} min late"
                notify.push(f"reelmaker: {r['workflow'].removesuffix('.yml')} {ist:%H:%M} IST {what}",
                            "See the Actions tab. docs/17-scheduler.md")
        except Exception as e:
            print("lateness check failed:", str(e)[:150])
        sys.stdout.flush()
        if now >= end:
            break
        wake = min(next_fire(now) + timedelta(seconds=30), now + timedelta(minutes=15), end)
        time.sleep(max((wake - now).total_seconds(), 5))
    ok = start_loop(handover=True)
    print("next clock run " + ("dispatched" if ok else "dispatch FAILED (the Claude tick will restart it)"))
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    if "--report" in argv:
        return report(datetime.now(timezone.utc))
    if "--loop" in argv:
        return run_loop(float(argv[argv.index("--loop") + 1]))
    dry = "--dry" in argv
    now = datetime.now(timezone.utc)
    bad = 0
    if "--ensure-loop" in argv and not dry and not loop_alive():
        print("clock loop: not running -> " + ("restarted" if start_loop() else "restart FAILED"))
    for wf, crons, takes_flag in workflows():
        due = last_fire(crons, now)
        if due is None:
            print(f"{wf}: no slot in the last {LOOKBACK}")
            continue
        try:
            last = latest_run(wf)
        except RuntimeError as e:
            print(e); bad += 1
            continue
        if last and last >= due - SLACK:
            print(f"{wf}: slot {due:%H:%M}Z covered (run {last:%H:%M}Z)")
            continue
        args = [f"repos/{REPO}/actions/workflows/{wf}/dispatches", "-f", "ref=main"]
        if takes_flag:
            args += ["-f", "inputs[scheduled]=true"]
        if dry:
            print(f"{wf}: slot {due:%H:%M}Z missed -> would dispatch")
            continue
        r = gh("-X", "POST", *args)
        print(f"{wf}: slot {due:%H:%M}Z missed -> " + ("dispatched" if r.returncode == 0 else f"dispatch FAILED: {r.stderr.strip()[:200]}"))
        bad += r.returncode != 0
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
