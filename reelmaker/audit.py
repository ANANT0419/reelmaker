"""System audit: the checker of all things and the watchdog for the watchdog (owner, Dec 11; docs/21-system-map.md).

Reads config/system-map.yaml and the live repo (runs, branches, releases, status/*), and writes status/audit.json:
  consistency  settings vs workflow crons vs code vs docs (slots, limits, the dashboard's Instagram rules)
  meta         watchdog ran < 2 h ago, clock loop alive, cron-job.org ping < 15 min, tick heartbeat, ntfy up
  expiries     tokens and limits within 30 days (config/system-map.yaml `expiries`)
  recurring    a workflow failing >= 3 times in 7 days, even if it recovered
  leftovers    merged/finished branches, masters and review folders of fully posted reels, old previews,
               workflows not on main or never run, modules nothing uses, stale reports, repo size growth
  cost         runner time in the last 24 h (GitHub, Mac), Instagram publishing quota
Nothing is deleted here. Leftovers become `cleanup` proposals; only ids the owner approved in
status/audit-approvals.yaml ({id, approved_at}, written by the dashboard or a chat) are carried out by `cleanup`
(run by audit.yml when that file is pushed). Output format agreed with the dashboard chat: docs/08-studio.md 'System health'.

  python -m reelmaker.audit              run, write status/audit.json locally, print a summary
  python -m reelmaker.audit publish      (audit.yml) same, then ntfy for NEW real problems only
  python -m reelmaker.audit cleanup      carry out approved items that are still proposed; marks each entry done

Needs the gh CLI (GH_TOKEN in Actions). Never prints secrets.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

from reelmaker import posting

ROOT = Path(__file__).resolve().parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY") or "ANANT0419/reelmaker"
NOW = datetime.now(timezone.utc)
OUT = ROOT / "status" / "audit.json"
APPROVED = ROOT / "status" / "audit-approvals.yaml"   # dashboard Approve appends {id, approved_at}
MAP = ROOT / "config" / "system-map.yaml"
PROTECTED = {"main", "previews"}
F: list[dict] = []          # findings
P: list[dict] = []          # cleanup proposals


def add(fid: str, area: str, level: str, text: str, node: str | None = None) -> None:
    F.append({"id": fid, "area": area, "level": level, "text": text, "node": node})


def propose(pid: str, kind: str, target: str, reason: str, owner: str, needs_ok: bool = False, mb: float | None = None) -> None:
    P.append({"id": pid, "kind": kind, "target": target, "reason": reason, "owner": owner,
              "needs_ok": owner if needs_ok and owner not in ("auditor",) else None,
              **({"size_mb": round(mb, 1)} if mb else {})})


def ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def gh(path: str, method: str = "GET"):
    r = subprocess.run(["gh", "api", "-X", method, path], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"gh api {path.split('?')[0]}: {r.stderr.strip()[:160]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def safe(fn):
    """Run one check; a broken check is a finding, never a crash."""
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        add(f"check.{fn.__name__}", "audit", "warn", f"check '{fn.__name__}' could not run: {str(e)[:200]}", "mod.audit")


def ist_today(hm: str) -> datetime:
    h, m = map(int, hm.split(":"))
    d = NOW.astimezone(posting.IST).replace(hour=h, minute=m, second=0, microsecond=0)
    return d.astimezone(timezone.utc)


def crons(wf: str) -> list[str]:
    d = yaml.safe_load((ROOT / ".github" / "workflows" / wf).read_text())
    on = d.get(True) or d.get("on") or {}
    return [c["cron"] for c in (on.get("schedule") or [])] if isinstance(on, dict) else []


def read(p: str) -> str:
    f = ROOT / p
    return f.read_text() if f.exists() else ""


# ------------------------------------------------------------------------------------------------ consistency
def consistency() -> None:
    from reelmaker import clock
    cfg = posting.config()
    ig_slots, ig_cron, st_cron = cfg.get("instagram_slots_ist") or [], crons("instagram.yml"), crons("stats.yml")
    for hm in ig_slots:
        t = ist_today(hm)
        miss = [f"+{k} min" for k in (7, 67) if not any(clock.matches(c, t + timedelta(minutes=k)) for c in ig_cron)]
        if miss:
            add(f"cons.ig-cron.{hm}", "consistency", "bad", f"Instagram slot {hm} IST has no instagram.yml cron at {', '.join(miss)} "
                "(config instagram_slots_ist vs the workflow's cron): that slot never posts.", "wf.instagram")
        if not any(clock.matches(c, t - timedelta(minutes=k)) for c in st_cron for k in range(5, 46)):
            add(f"cons.stats-before.{hm}", "consistency", "warn", f"No stats.yml run 5-45 min before Instagram slot {hm} IST: "
                "the pick uses stale views per hour (docs/15-growth.md §10).", "wf.stats")
    for c in ig_cron:   # cron times that serve no slot (a slot was moved but the cron was not)
        hits = [hm for hm in ig_slots for k in (7, 67) if clock.matches(c, ist_today(hm) + timedelta(minutes=k))]
        if not hits:
            add(f"cons.ig-cron-orphan.{c}", "consistency", "warn", f"instagram.yml cron '{c}' matches no Instagram slot.", "wf.instagram")

    # The dashboard copies instagram.py's rules (studio/index.html igModel): compare the numbers both use.
    py, js = read("reelmaker/instagram.py"), read("studio/index.html")
    pairs = [("slot stays open (h)", r"SLOT_OPEN = timedelta\(hours=(\d+)\)", r"t - lastSlot >= (\d+)\*HOUR"),
             ("default delay after YouTube (h)", r"instagram_delay_hours\", (\d+)", r"instagram_delay_hours \?\? (\d+)"),
             ("default slots", r'"instagram_slots_ist"\) or (\[[^\]]*\])', r'instagram_slots_ist \|\| (\[[^\]]*\])')]
    for name, a, b in pairs:
        x, y = re.search(a, py), re.search(b, js)
        if not (x and y):
            add(f"cons.dash-ig.{name}", "consistency", "warn", f"Dashboard vs instagram.py: '{name}' not found in one of them "
                "(code moved?): check igModel in studio/index.html.", "dash.control-room")
        elif x.group(1).replace(" ", "") != y.group(1).replace(" ", ""):
            add(f"cons.dash-ig.{name}", "consistency", "warn", f"Dashboard forecast and instagram.py disagree on {name}: "
                f"{y.group(1)} vs {x.group(1)}.", "dash.control-room")
    if "(b.special - a.special) || byRank(a, b)" not in js or "_rank(r[0])" not in py or "not posting.upload_log(r[0]).get(\"youtube\", {}).get(\"special\")" not in py:
        add("cons.dash-ig.order", "consistency", "warn", "Dashboard and instagram.py may pick Instagram reels in a different order "
            "(specials first, then newest first / instagram_order).", "dash.control-room")

    # On-time limits: reelmaker/clock.py LATE vs the docs/17 table.
    d17 = read("docs/17-scheduler.md")
    for wf, mins in (("instagram", clock.LATE["instagram.yml"]), ("produce", clock.LATE["produce.yml"]), ("watchdog", clock.LATE_DEFAULT)):
        m = re.search(rf"^\| {wf}\b.*\| (\d+) min \|", d17, re.M)
        if m and int(m.group(1)) != int(mins.total_seconds() // 60):
            add(f"cons.late.{wf}", "consistency", "warn", f"docs/17 says {wf} is on time within {m.group(1)} min; clock.py uses "
                f"{int(mins.total_seconds() // 60)}.", "mod.clock")

    # Docs vs settings: YouTube slot lists, Instagram cadence, buffer, builder.
    yt = sorted(cfg["youtube_slots_ist"])
    for f in sorted((ROOT / "docs").glob("*.md")) + [ROOT / "CLAUDE.md"]:
        text = f.read_text()
        if f.name == "10-status.md":   # only "Now" must be current; older notes are history
            text = text.split("## Older notes")[0]
        for i, line in enumerate(text.splitlines(), 1):
            if "youtube_slots_ist" in line or re.search(r"public (slots?|times)", line):
                times = sorted(set(re.findall(r"\b([01]\d|2[0-3]):([0-5]\d)\b", line)))
                times = [f"{h}:{m}" for h, m in times]
                if len(times) >= 3 and not set(yt) <= set(times) and "Older notes" not in line:
                    add(f"cons.doc-yt.{f.name}:{i}", "docs", "warn", f"{f.relative_to(ROOT)}:{i} gives YouTube slots "
                        f"{' '.join(times)}; config has {' '.join(yt)}.", "data.config")
            if "instagram.yml" in line and re.search(r"every 15 ?min", line):
                add(f"cons.doc-ig15.{f.name}:{i}", "docs", "warn", f"{f.relative_to(ROOT)}:{i} says instagram.yml runs every 15 min; "
                    "it runs 7 and 67 min after each slot.", "wf.instagram")
    now = read("docs/10-status.md").split("## Older notes")[0]
    m = re.search(r"keep (\d+)-(\d+) scheduled", now)
    if m and (int(m.group(1)), int(m.group(2))) != (cfg["buffer_min"], cfg["buffer_max"]):
        add("cons.doc-buffer", "docs", "warn", f"docs/10 'Now' says keep {m.group(1)}-{m.group(2)}; config has "
            f"{cfg['buffer_min']}-{cfg['buffer_max']}.", "data.config")
    b = cfg.get("builder", "mac")
    if ("builds on the **Mac**" in now) != (b == "mac"):
        add("cons.doc-builder", "docs", "warn", f"docs/10 'Now' and config disagree on where builds run (config: {b}).", "data.config")


# ------------------------------------------------------------------------------------------------ watchdog of the watchdog
def meta() -> None:
    from reelmaker import clock
    w = (gh(f"repos/{REPO}/actions/workflows/watchdog.yml/runs?per_page=1").get("workflow_runs") or [None])[0]
    if not w or NOW - ts(w["created_at"]) > timedelta(hours=2):
        add("meta.watchdog-ran", "meta", "bad", "The hourly watchdog has not run for over 2 h"
            + (f" (last {w['created_at'][:16]}Z)" if w else "") + ": nothing is watching the pipeline.", "wf.watchdog")
    elif w.get("conclusion") == "failure":
        add("meta.watchdog-failed", "meta", "bad", f"The last watchdog run failed: {w['html_url']}", "wf.watchdog")
    if not clock.loop_alive():
        add("meta.loop", "meta", "bad", "The clock loop (clock.yml) is not running: timed jobs wait for cron-job.org or the tick.", "wf.clock")
    runs = gh(f"repos/{REPO}/actions/workflows/clock.yml/runs?per_page=40").get("workflow_runs") or []
    ping = [r for r in runs if not r["triggering_actor"]["login"].endswith("[bot]") and r.get("name") != "clock (hand-over)"]
    if not ping or NOW - ts(ping[0]["created_at"]) > timedelta(minutes=15):
        add("meta.pinger", "meta", "bad", "No cron-job.org ping (owner-triggered clock run) in 15 min"
            + (f"; last {ping[0]['created_at'][11:16]}Z" if ping else "") + ". Check the job on cron-job.org (token expired? "
            "25 failures disable it).", "svc.cronjob")
    try:
        beat = json.loads(read("status/tick.json"))
        age = NOW - ts(beat["at"])
        if posting.config().get("claude_tick", True) and age > timedelta(hours=float(posting.config().get("watchdog_stale_hours", 3))):
            add("meta.tick", "meta", "bad", f"Claude tick heartbeat is {age.total_seconds() / 3600:.1f} h old.", "claude.ticks")
    except (ValueError, KeyError):
        add("meta.tick", "meta", "bad", "status/tick.json missing or unreadable.", "claude.ticks")
    try:
        ok = json.loads(urllib.request.urlopen("https://ntfy.sh/v1/health", timeout=15).read()).get("healthy")
    except Exception:  # noqa: BLE001
        ok = False
    if not ok:
        add("meta.ntfy", "meta", "warn", "ntfy.sh is not answering: phone alerts may not arrive.", "svc.ntfy")
    try:
        wd = json.loads(read("status/watchdog.json"))
        for i, p in enumerate(wd.get("problems") or []):
            add(f"meta.wd-problem.{i}", "meta", "warn", "Watchdog: " + p[:240], "wf.watchdog")
    except ValueError:
        pass


# ------------------------------------------------------------------------------------------------ expiries
EXP: list[dict] = []


def expiries() -> None:
    for e in yaml.safe_load(MAP.read_text()).get("expiries") or []:
        d = e.get("date")
        if e.get("date_from"):
            try:
                d = (json.loads(read(e["date_from"])).get("expires") or None)
            except ValueError:
                d = None
        row = {k: e.get(k) for k in ("id", "what", "renew", "node", "url")}
        if not d:
            EXP.append({**row, "date": None, "days_left": None, "note": "no fixed expiry"})
            continue
        dd = d if isinstance(d, date) else date.fromisoformat(str(d)[:10])
        left = (dd - NOW.date()).days
        EXP.append({**row, "date": dd.isoformat(), "days_left": left, "approx": bool(e.get("approx"))})
        if left <= 30:
            add(f"exp.{e['id']}", "expiry", "bad" if left <= 7 else "warn",
                f"{e['what']} expires {'in ' + str(left) + ' days' if left >= 0 else 'EXPIRED'} ({dd}). Renew: {e['renew']}", e.get("node"))


# ------------------------------------------------------------------------------------------------ recurring failures
REC: list[dict] = []


def recurring() -> None:
    since = (NOW - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, page = [], 1
    while page <= 5:
        got = gh(f"repos/{REPO}/actions/runs?status=failure&created=>={since}&per_page=100&page={page}").get("workflow_runs") or []
        rows += got
        if len(got) < 100:
            break
        page += 1
    by: dict[str, list] = {}
    for r in rows:
        by.setdefault(r["path"].split("/")[-1].split("@")[0], []).append(r)
    for wf, rs in sorted(by.items()):
        if len(rs) < 3:
            continue
        branches = sorted({r["head_branch"] for r in rs})
        REC.append({"workflow": wf, "failures": len(rs), "branches": branches, "last": rs[0]["created_at"], "url": rs[0]["html_url"]})
        node = "wf." + wf.removesuffix(".yml")
        only_branches = all(b.startswith(("render/", "probe/")) for b in branches)
        add(f"rec.{wf}", "recurring", "warn", f"{wf} failed {len(rs)} times in 7 days (branches: {', '.join(branches[:6])}); "
            f"last {rs[0]['created_at'][:16]}Z {rs[0]['html_url']}" + (" (review builds: often a bad photo key or the Mac off)" if only_branches else ""), node)


# ------------------------------------------------------------------------------------------------ leftovers
def fully_posted(eid: str) -> bool:
    from reelmaker import cleanup
    return eid in cleanup.posted() and not cleanup.waiting_for(eid)


BRANCH_OWNER = [("render/trend-", "trends"), ("render/thumbs", "thumbnails"), ("probe/", "thumbnails"), ("render/editing", "editing"),
                ("render/cloud-test", "build"), ("render/mac-test", "build"), ("render/ig-test", "instagram"), ("render/", "ticks"),
                ("claude/control-room", "dashboard"), ("claude/studio", "dashboard"), ("claude/trends", "trends"),
                ("claude/growth", "growth"), ("claude/instagram", "instagram"), ("claude/cloud-builder", "build"),
                ("claude/editing", "editing"), ("claude/scenes", "editing"), ("claude/batch7", "ticks"), ("", "lead")]


def branch_owner(b: str) -> str:
    return next(o for p, o in BRANCH_OWNER if b.startswith(p))


def leftovers() -> None:
    posted_all = {e for e in (json.loads(read("episodes/published.json") or "[]"))}
    # Branches
    names, page = [], 1
    while True:
        got = gh(f"repos/{REPO}/branches?per_page=100&page={page}")
        names += [b["name"] for b in got]
        if len(got) < 100:
            break
        page += 1
    for b in names:
        if b in PROTECTED:
            continue
        c = gh(f"repos/{REPO}/compare/main...{b}?per_page=1")
        ahead, owner = c["ahead_by"], branch_owner(b)
        if ahead == 0:
            propose(f"branch:{b}", "branch", b, "fully merged into main (no commits of its own)", owner)
            continue
        last = ts(c["commits"][-1]["commit"]["committer"]["date"]) if c.get("commits") else None
        age = (NOW - last).days if last else None
        if b.startswith("render/") and not b.startswith(("render/trend-", "render/editing")):
            try:
                req = base64.b64decode(gh(f"repos/{REPO}/contents/review/request.txt?ref={b}")["content"]).decode()
                eps = re.findall(r"\b(\d{4})\b", "\n".join(l for l in req.splitlines() if not l.startswith("#")))
            except RuntimeError:
                eps = []
            if eps and set(eps) <= posted_all and (age is None or age >= 1):
                propose(f"branch:{b}", "branch", b, f"all its reels ({' '.join(sorted(set(eps)))}) are posted; {ahead} commits "
                        "not on main are review sheets/build history", owner, needs_ok=owner != "ticks")
                continue
        if age is not None and age >= 7:
            propose(f"branch:{b}", "branch", b, f"no commit for {age} days ({ahead} commits not on main)", owner, needs_ok=True)

    # Masters (release assets) of reels already on every platform: cleanup.py should have deleted them.
    rels, page = [], 1
    while True:
        got = gh(f"repos/{REPO}/releases?per_page=100&page={page}")
        rels += got
        if len(got) < 100:
            break
        page += 1
    keep = 0
    for r in rels:
        m = re.fullmatch(r"master-(\d{4})", r["tag_name"])
        mb = sum(a["size"] for a in r.get("assets") or []) / 1e6
        if not m:
            propose(f"release:{r['tag_name']}", "release", r["tag_name"], "release that is not a reel master", "lead", needs_ok=True, mb=mb)
        elif fully_posted(m.group(1)):
            propose(f"release:{r['tag_name']}", "release", r["tag_name"], "reel is on every platform in its settings; cleanup.py missed it", "lead", mb=mb)
            add(f"left.master.{m.group(1)}", "leftovers", "warn", f"master-{m.group(1)} still exists although the reel is fully posted "
                "(cleanup after posting did not run or failed).", "mod.cleanup")
        else:
            keep += 1
    add("left.masters-kept", "leftovers", "ok", f"{keep} masters kept for reels not yet on every platform.", "gh.masters")

    # review/<id>/ on main for fully posted reels
    for d in sorted((ROOT / "review").glob("[0-9][0-9][0-9][0-9]")):
        if fully_posted(d.name):
            mb = sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) / 1e6
            propose(f"review:{d.name}", "review", f"review/{d.name}/", "reel is on every platform; sheets no longer needed", "lead", mb=mb)

    # previews branch: 720p copies of reels already fully posted (dashboard 'Watch preview' loses them)
    try:
        tree = gh(f"repos/{REPO}/git/trees/previews").get("tree") or []
        old = [t for t in tree if re.fullmatch(r"\d{4}\.mp4", t["path"]) and fully_posted(t["path"][:4])]
        if old:
            propose("previews:posted", "previews", " ".join(t["path"] for t in old),
                    f"{len(old)} preview videos of reels already on every platform", "dashboard", needs_ok=True,
                    mb=sum(t.get("size", 0) for t in old) / 1e6)
    except RuntimeError:
        pass

    # Workflows: registered but not on main, or on main and never run in 30 days
    on_main = {f.name for f in (ROOT / ".github" / "workflows").glob("*.yml")}
    for w in gh(f"repos/{REPO}/actions/workflows?per_page=100")["workflows"]:
        fn = w["path"].split("/")[-1]
        if fn not in on_main:
            add(f"left.wf-branch.{fn}", "leftovers", "ok", f"{fn} runs only from branches (not on main).", None)
            continue
        last = (gh(f"repos/{REPO}/actions/workflows/{w['id']}/runs?per_page=1").get("workflow_runs") or [None])[0]
        node = "wf." + fn.removesuffix(".yml")
        LAST[node] = last
        if not last and not crons(fn):
            propose(f"workflow:{fn}", "code", f".github/workflows/{fn}", "never run, no schedule", "lead", needs_ok=True)

    # Modules nothing runs: roots are workflows, tests, scripts, the dashboard and docs' `python -m reelmaker.X`.
    mods = {f.stem for f in (ROOT / "reelmaker").glob("*.py") if f.stem != "__init__"}

    def refs(text: str) -> set[str]:
        out = set(re.findall(r"reelmaker[./](\w+)", text))
        for grp in re.findall(r"from (?:reelmaker|\.) import \(?([\w ,\n]+)\)?", text):
            out |= {x.strip() for x in grp.replace("\n", ",").split(",")}
        out |= set(re.findall(r"from \.(\w+) import", text))
        return out & mods
    alive = set()
    for f in [*(ROOT / ".github" / "workflows").glob("*.yml"), *(ROOT / "tests").glob("*.py"), *(ROOT / "scripts").glob("*"),
              ROOT / "studio" / "index.html"]:
        alive |= refs(f.read_text(errors="ignore"))
    for f in [*(ROOT / "docs").glob("*.md"), ROOT / "CLAUDE.md"]:
        alive |= set(re.findall(r"python3? -m reelmaker\.(\w+)", f.read_text())) & mods
    alive.add("audit")
    grow = True
    while grow:
        new = set().union(*(refs((ROOT / "reelmaker" / f"{m}.py").read_text()) for m in alive)) - alive
        alive |= new
        grow = bool(new)
    for m in sorted(mods - alive):
        users = sorted(o for o in mods if o != m and m in refs((ROOT / "reelmaker" / f"{o}.py").read_text()))
        propose(f"module:{m}", "code", f"reelmaker/{m}.py", "nothing runs it" + (f" (only {', '.join(users)}, itself unused)" if users else ""),
                "lead", needs_ok=True)

    # Reports nobody updated for 3 days
    for f in sorted((ROOT / "status" / "reports").glob("*.md")):
        dates = re.findall(r"^- (\d{4}-\d{2}-\d{2})", f.read_text(), re.M)
        if dates and (NOW.date() - date.fromisoformat(max(dates))).days >= 3:
            add(f"left.report.{f.stem}", "leftovers", "ok", f"status/reports/{f.name}: last line {max(dates)} (quiet chat?).", "status.reports")

    # Repo size (GitHub's count, KB) and growth over ~7 days
    size = gh(f"repos/{REPO}")["size"]
    hist = [h for h in PREV.get("size_history", []) if h[0] != NOW.date().isoformat()] + [[NOW.date().isoformat(), size]]
    SIZE.extend(hist[-90:])
    week = [h for h in hist if (NOW.date() - date.fromisoformat(h[0])).days >= 7]
    if week and size > week[-1][1] * 1.25:
        add("left.size-growth", "leftovers", "warn", f"Repo grew {size / week[-1][1] - 1:.0%} in a week to {size / 1024:.0f} MB.", "svc.github")
    if size > 1024 * 1024:
        add("left.size", "leftovers", "warn", f"Repo is {size / 1024:.0f} MB (GitHub suggests under 1 GB).", "svc.github")


# ------------------------------------------------------------------------------------------------ cost and limits
COST: dict = {}
LAST: dict = {}
SIZE: list = []
PREV: dict = {}


def cost() -> None:
    since = (NOW - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, page = [], 1
    while page <= 10:
        got = gh(f"repos/{REPO}/actions/runs?created=>={since}&per_page=100&page={page}").get("workflow_runs") or []
        rows += got
        if len(got) < 100:
            break
        page += 1
    mins: dict[str, float] = {}
    mac = 0.0
    for r in rows:
        if not r.get("run_started_at") or r["status"] != "completed":
            continue
        m = max((ts(r["updated_at"]) - ts(r["run_started_at"])).total_seconds() / 60, 0)
        wf = r["path"].split("/")[-1].split("@")[0]
        if wf == "render-check.yml":   # the build job may run on the Mac: count job by job
            for j in gh(f"repos/{REPO}/actions/runs/{r['id']}/jobs").get("jobs") or []:
                if j.get("started_at") and j.get("completed_at"):
                    jm = (ts(j["completed_at"]) - ts(j["started_at"])).total_seconds() / 60
                    if "reelmaker-mac" in (j.get("labels") or []) or "self-hosted" in (j.get("labels") or []):
                        mac += jm
                    else:
                        mins[wf] = mins.get(wf, 0) + jm
            continue
        mins[wf] = mins.get(wf, 0) + m
    COST.update({"window_h": 24, "runs": len(rows), "github_min": round(sum(mins.values())),
                 "mac_min": round(mac), "by_workflow_min": {k: round(v) for k, v in sorted(mins.items(), key=lambda x: -x[1])},
                 "note": "public repo: GitHub minutes are free; the clock loop holds one runner all day (not counted until it ends)"})
    if gh(f"repos/{REPO}").get("private"):
        add("cost.private", "cost", "bad", f"The repo is private: Actions minutes are billed (~{COST['github_min']} min/day).", "svc.github")
    ups = [l for l in (json.loads(f.read_text()) for f in posting.UPLOADS.glob("[0-9]*.json"))]
    COST["youtube_uploads_24h"] = sum(1 for l in ups if (l.get("youtube") or {}).get("at", 0) > NOW.timestamp() - 86400)
    COST["instagram_posts_24h"] = sum(1 for l in ups if isinstance(l.get("instagram"), dict) and l["instagram"].get("at", 0) > NOW.timestamp() - 86400)
    COST["youtube_quota"] = "not readable by API (Google Cloud console); uploads counted instead"
    tok, uid = os.environ.get("IG_TOKEN"), os.environ.get("IG_USER_ID")
    if tok and uid:
        api = (os.environ.get("IG_API") or "https://graph.instagram.com/v24.0").rstrip("/")
        api = api if api.startswith("http") else "https://" + api
        try:
            q = json.loads(urllib.request.urlopen(f"{api}/{uid}/content_publishing_limit?fields=quota_usage,config&access_token={tok}",
                                                  timeout=20).read())["data"][0]
            COST["instagram_quota"] = {"used": q.get("quota_usage"), "total": (q.get("config") or {}).get("quota_total")}
        except Exception as e:  # noqa: BLE001 (the token must never reach the log: print the type only)
            COST["instagram_quota"] = f"not readable ({type(e).__name__})"


# ------------------------------------------------------------------------------------------------ run
def node_health(nodes: list) -> dict:
    """{id: {health, note, url}} for the dashboard graph (docs/08-studio.md 'System health')."""
    rank = {"unknown": -1, "ok": 0, "warn": 1, "bad": 2}
    out = {n["id"]: {"health": "ok", "note": "", "url": None} for n in nodes}
    for n, r in LAST.items():
        if n in out and r:
            out[n]["url"] = r["html_url"]
            if r.get("conclusion") == "failure":
                out[n].update(health="warn", note=f"last run failed {r['created_at'][:16]}Z")
    for f in F:
        o = out.get(f["node"])
        if o and f["level"] != "ok" and rank[f["level"]] >= rank[o["health"]]:
            o.update(health=f["level"], note=f["text"][:140])
    return out


RISK = {"branch": "low", "review": "low", "release": "low", "previews": "med", "code": "high"}


def run() -> dict:
    for g in (F, P, EXP, REC, SIZE):
        g.clear()
    for g in (COST, LAST, PREV):
        g.clear()
    try:
        PREV.update(json.loads(OUT.read_text()))
    except (OSError, ValueError):
        pass
    for fn in (consistency, meta, expiries, recurring, leftovers, cost):
        safe(fn)
    nodes = yaml.safe_load(MAP.read_text())["nodes"]
    bad = [f for f in F if f["level"] == "bad"]
    warn = [f for f in F if f["level"] == "warn"]
    score = max(0, 100 - 20 * len(bad) - 4 * len(warn))
    pend = {x.get("id") for x in approvals() if not x.get("done")}
    if bad:
        summary = f"{len(bad)} problem{'s' * (len(bad) > 1)} need attention: {bad[0]['text'].split(':')[0][:90]}."
    elif warn:
        summary = f"Everything runs; {len(warn)} warnings and {len(P)} cleanup proposals to look at."
    else:
        summary = f"Everything runs; {len(P)} cleanup proposals."
    out = {
        "at": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "state": "bad" if bad else "warn" if warn else "ok", "summary": summary,
        "score": score,
        "nodes": node_health(nodes),
        "expiries": [{"what": e["what"], "expires": e["date"], "days_left": e["days_left"], "renew": e["renew"], "url": e.get("url"),
                      "node": e["node"]} for e in sorted(EXP, key=lambda e: (e["days_left"] is None, e["days_left"] or 0))],
        "cleanup": [{"id": p["id"], "what": f"delete {p['target'].count('.mp4')} preview videos" if p["kind"] == "previews" else f"delete {p['kind']} {p['target']}",
                     "why": p["reason"] + (f"; needs the {p['needs_ok']} chat's OK" if p["needs_ok"] else ""), "risk": RISK.get(p["kind"], "med"),
                     "owner": p["owner"], "needs_ok": p["needs_ok"], "size_mb": p.get("size_mb"), "approved": p["id"] in pend} for p in P],
        "failures": [{"what": r["workflow"], "count": r["failures"], "window": "7d", "last": r["last"],
                      "note": "branches: " + ", ".join(r["branches"][:6]), "url": r["url"]} for r in REC],
        "findings": sorted(F, key=lambda f: ({"bad": 0, "warn": 1, "ok": 2}[f["level"]], f["area"])),
        "cost": COST, "size_history": SIZE,
    }
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    return out


def summary(a: dict) -> None:
    print(f"System health {a['score']}/100 ({a['state']}): {a['summary']}")
    for f in a["findings"]:
        if f["level"] != "ok":
            print(f" {'!!' if f['level'] == 'bad' else ' -'} [{f['area']}] {f['text']}")
    for p in a["cleanup"]:
        print(f"  cleanup? {p['id']} [{p['risk']}]: {p['why']}" + (" (approved)" if p["approved"] else ""))


def publish(a: dict) -> None:
    """Phone alert only for real problems that are new since the previous audit."""
    from reelmaker import notify
    before = {f["id"] for f in PREV.get("findings", []) if f["level"] == "bad"}
    new = [f for f in a["findings"] if f["level"] == "bad" and f["id"] not in before]
    if new:
        notify.push(f"reelmaker audit: {len(new)} new problem(s)", "\n".join("- " + f["text"] for f in new)[:2500])


# ------------------------------------------------------------------------------------------------ cleanup (approved only)
def approvals() -> list[dict]:
    try:
        d = yaml.safe_load(APPROVED.read_text())
    except (OSError, yaml.YAMLError):
        return []
    d = d.get("approvals", d) if isinstance(d, dict) else d
    return [x if isinstance(x, dict) else {"id": x} for x in (d or [])]


def cleanup() -> int:
    """Carry out approved ids that the audit still proposes. Entries stay in the file, marked done."""
    from reelmaker import cleanup as cl
    items = approvals()
    if not items:
        print("nothing approved (status/audit-approvals.yaml)")
        return 0
    run()
    props = {p["id"]: p for p in P}
    for item in items:
        if item.get("done"):
            continue
        iid, p, res = item.get("id"), props.get(item.get("id")), None
        if not p:
            res = "skipped: no longer proposed (already gone, or not safe any more)"
        elif p["needs_ok"] and not item.get("chat_ok"):
            print(f"{iid}: waits for the {p['needs_ok']} chat's OK (chat_ok: true)")
            continue
        elif p["kind"] == "code":
            print(f"{iid}: code is removed by a chat, not by this job")
            continue
        elif p["kind"] == "branch":
            gh(f"repos/{REPO}/git/refs/heads/{p['target']}", "DELETE")
            res = "deleted"
        elif p["kind"] == "release":
            eid = p["target"].removeprefix("master-")
            if p["target"].startswith("master-") and not (eid in cl.posted() and not cl.waiting_for(eid)):
                res = "refused: reel not on every platform"
            else:
                r = subprocess.run(["gh", "release", "delete", p["target"], "--yes", "--cleanup-tag", "-R", REPO], capture_output=True, text=True)
                res = "deleted" if r.returncode == 0 else f"failed: {r.stderr.strip()[:120]}"
        elif p["kind"] == "review":
            shutil.rmtree(ROOT / p["target"], ignore_errors=True)
            res = "removed"
        elif p["kind"] == "previews":
            res = drop_previews(p["target"].split())
        print(f"{iid}: {res}")
        item.update(done=NOW.strftime("%Y-%m-%dT%H:%MZ"), result=res)
    APPROVED.write_text("# Cleanup approvals (docs/21-system-map.md). The dashboard appends {id, approved_at}; the audit marks done.\n"
                        + yaml.safe_dump(items, sort_keys=False, allow_unicode=True))
    summary(run())   # refresh status/audit.json after the removals
    return 0


def drop_previews(files: list[str]) -> str:
    """Remove files from the one-commit previews branch, keeping it one commit (force push)."""
    w = ROOT / ".previews-tmp"
    sh = lambda *a, **k: subprocess.run(a, cwd=k.get("cwd", ROOT), capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
    try:
        sh("git", "fetch", "-q", "origin", "previews")
        sh("git", "worktree", "add", "-q", "--detach", str(w), "FETCH_HEAD")
        sh("git", "rm", "-q", "--", *files, cwd=w)
        tree = sh("git", "write-tree", cwd=w)
        c = sh("git", "commit-tree", tree, "-m", "previews (old ones removed by the approved cleanup)", cwd=w)
        sh("git", "push", "-q", "-f", "origin", f"{c}:refs/heads/previews", cwd=w)
        return f"removed {len(files)} previews"
    except subprocess.CalledProcessError as e:
        return f"failed: {(e.stderr or '')[:120]}"
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(w)], cwd=ROOT, capture_output=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "cleanup":
        sys.exit(cleanup())
    res = run()
    summary(res)
    if cmd == "publish":
        publish(res)
