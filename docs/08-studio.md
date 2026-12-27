# Control room: the owner's dashboard (laptop first, works on a phone)

`studio/index.html` is one static page that shows the 24/7 pipeline at a glance and holds its few controls. It replaced the old approve-each-reel Studio on Dec 10, 2026 (the owner picked design "A · Night Shift" from `studio/mockups/`). It talks only to `api.github.com`, using the owner's key, which stays in that browser.

Live at `https://anant0419.github.io/reelmaker-studio/` (a copy of `studio/index.html` in the public repo `ANANT0419/reelmaker-studio`, next to `privacy.html`, which the Google consent screen links to).

## Layout (owner, Dec 11: minimal, details on demand)
The page opens on what matters now: the status line, a short "needs you" list (red health problems, then **NEEDS OWNER** lines; max 4, each opens its section), and Next on YouTube / Next on Instagram. Everything below is in quiet, collapsible sections (Health, Mac, Schedule, Production, Library, Reports). Each shows a one-line summary and a coloured dot when closed, opens smoothly, and the page remembers which ones you opened. Motion is calm fades and slides only, and is off with reduced motion.

## What it shows
| Section | What | From |
|---|---|---|
| Status line + pill | One sentence: is everything running, what's scheduled through when | all below |
| **Health** | Pipeline tick (heartbeat age and summary), Mac builder (building / idle / builds waiting; waiting > 1 h = asleep), uploads (last 24 h, failures in 6 h, queue low), watchdog (open "watchdog" issue) | `status/tick.json`, Actions runs, issues |
| **Goes public next** | Countdown, thumbnail, links to YouTube and YouTube Studio | `episodes/uploads/*.json` `publish_at` |
| **Next 48 hours** | Every public slot with the reel in it; ready reels in their likely slot (same rule as `posting.next_slot`); open slots dashed | `config/pipeline.json`, uploads |
| **Coming up** | Next 15: scheduled, ready, held. **Hold** switch on reels not yet uploaded | uploads, episode `status`, `episodes/settings/<id>.json` |
| **Controls** | Public times (IST; count = reels a day), keep-scheduled min/max, pause uploads; says what a change means before saving | `config/pipeline.json` |
| **Request reels** | One topic, or N in a niche | `topics/requests.yaml` (same format as before) |
| **Production** | Batches by ledger stage (researching / photos / building), time in stage, live Mac run with progress, ready count, scheduled buffer, render branches | `docs/14-continuous.md` ledger, render-check runs, branches |
| **On time** | The three layers (docs/17-scheduler.md): clock loop running (a `clock.yml` run in progress, with hand-over time), last cron-job.org ping (newest clock run started by a non-bot account; amber after 12 min, red after 30), hourly tick heartbeat. Phone-alert hint with `ntfy_topic` (copy + link) | clock.yml runs, `status/tick.json`, config |
| **Controls extras** | Instagram times and delay (read-only: the Instagram workflow's cron must match), **Build reels on** Mac / GitHub (writes `builder`; on GitHub the Mac indicator says safe) | `config/pipeline.json` |
| **Top bar: safe to close** | Always visible: "✓ Safe to close now" or "Safe to close at HH:MM (in N min)" with a live countdown; hover names the build; "Tell me" sends a browser notification when it ends (keeps checking every minute while the tab is open, even in the background). Uses the Mac job's real start time (jobs API) and, for multi-reel builds, per-reel durations | render-check runs + jobs |
| **Can I close my Mac?** | Verdict from live render-check runs: close now (queued builds just wait), or wait ~N min for the build in progress (expected length from the last 30 successful runs: median, then p80, then max), with ETAs after the current one and after all queued. Notes the daily 08:25–08:50 IST offline window | render-check runs |
| **Where the work runs** | Today / 7 days: run time on the Mac (render-check) vs GitHub servers (everything else, top workflows named), share of each; Claude cloud as the number of tick heartbeats (its time isn't recorded) | Actions runs, commits to `status/tick.json` (refreshed every 10 min) |
| **Next on Instagram** | Slot + countdown, the reel that will post (same rules as `reelmaker/instagram.py`: ready `instagram_delay_hours` after its YouTube public time, specials at once; at each slot specials first, then most YouTube views/h from `private/status/stats.json`), the next 2-3, the last posted with its link; an Instagram row in the 48-hour schedule | uploads, `private/status/stats.json`, config |
| **Reports** | Newest lines from every chat's `status/reports/<chat>.md`; **NEEDS OWNER** lines from the last 48 h show in an amber strip above Health | `status/reports/` |
| **Library** | Everything posted, with YouTube links; per reel views, % viewed, shares, subscribers gained (sortable). **Refresh stats** starts `stats.yml`. Without the full YouTube login it says "Stats need the full YouTube login (docs/07, step 4)"; analytics run about 2 days behind | `episodes/published.json`, uploads, `private/status/stats.json` |

## What it writes (only these, via the contents API)
- `config/pipeline.json`: only the fields changed on the page, applied to a fresh read, so edits made elsewhere survive. A push here starts an upload check.
- `episodes/settings/<id>.json`: `approved: false` = hold, `true` = release; other keys kept (format in `reelmaker/posting.py`).
- `topics/requests.yaml`: appends a request.

It never writes episode YAML. Every write re-reads the file and sends its sha; if someone else wrote in between (409/422) it re-reads and retries (3 tries), then shows the commit it made.

## Freshness
- Reads GitHub every 60 s while the tab is visible, and on return to the tab; "updated N s ago" in the header. Requests use `cache: no-store`.
- File contents are cached in the browser by git blob sha only (content-addressed, so never stale).
- `VERSION` in the page: the page reads `studio/index.html` from the repo once per load and shows a banner if the repo's copy is newer than the hosted one (i.e. someone forgot the copy step).

## Key (fine-grained token)
github.com → Settings → Developer settings → Fine-grained tokens → the reelmaker key (or a new one): Only select repositories → `reelmaker`; permissions **Contents: Read and write**, **Actions: Read and write** (write only for Refresh stats). **Issues: Read** is optional: without it the watchdog card reads `status/watchdog.json`, which the hourly watchdog rewrites whenever its verdict changes. Keys saved by the old Studio are picked up automatically (same address). Expiry: when it expires the page says so and shows the connect screen.

## Safety
- Strict content policy: scripts only inline + js-yaml 4.1.0 from cdnjs (pinned, integrity hash); network only `api.github.com`; images only `i.ytimg.com` (YouTube thumbnails, no key sent). No referrer.
- The key never leaves the browser except to `api.github.com`. "Forget key on this device" (⚙︎) removes it and the cached files.
- Never paste the key into chat or commit it.

## Updating the page (the copy step)
1. Change `studio/index.html`, bump `VERSION`, run `node studio/test/control-room.js` (Playwright, fake GitHub API built from the repo's real files and `studio/test/fixtures/`; screenshots of every section and state to `studio/test/shots/`, ignored by git).
2. Merge to `main`, then copy the file to `ANANT0419/reelmaker-studio` as `index.html` (`gh api -X PUT repos/ANANT0419/reelmaker-studio/contents/index.html` with the old sha, or a commit in a clone). GitHub Pages updates within a few minutes.


## System health (planned, for the System auditor chat)
Placement: the first section under the top bar, above Health. It shows the overall state, a dependency graph you can click (a node lights up what it affects; colour = health), expiry countdowns, cleanup proposals with **Approve**, and recurring failures.

Proposed data (the auditor writes it; the dashboard only reads it):

`config/system-map.yaml`: the graph.
```yaml
nodes:                       # id: short, stable
  - {id: clock, label: "Clock loop", kind: workflow, ref: .github/workflows/clock.yml}
  - {id: yt_token, label: "YouTube token", kind: secret}
edges:                       # from -> to = "to depends on from" (a broken "from" affects "to")
  - {from: clock, to: produce}
```
`status/audit.json`: the latest audit.
```json
{"at": "2026-12-11T09:00:00Z", "state": "ok|warn|bad", "summary": "one plain line",
 "nodes": {"clock": {"health": "ok|warn|bad|unknown", "note": "short", "url": "https://..."}},
 "expiries": [{"what": "cron-job.org token", "expires": "2027-12-10", "renew": "how, one line", "url": "https://..."}],
 "cleanup": [{"id": "c1", "what": "delete branch render/batch1", "why": "merged, 2 days idle", "risk": "low|med|high"}],
 "failures": [{"what": "instagram.yml", "count": 3, "window": "7d", "last": "2026-12-11T04:40:00Z", "note": "Meta block", "url": "https://..."}]}
```
**Approve** appends `{id, approved_at}` to `status/audit-approvals.yaml` (re-read, sha, retry, like every other write). The auditor carries out approved items and drops them from `cleanup`. The dashboard never deletes anything itself.
