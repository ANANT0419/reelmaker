# Handover: dashboard chat (the control room)

Written Dec 25, 2026 by the dashboard chat, for the move into a Claude Project. Read this, then `docs/08-studio.md`.

## Role
Owns the owner's dashboard ("control room"): one static page, `studio/index.html`, hosted free on GitHub Pages at
**https://anant0419.github.io/reelmaker-studio/**. It replaced the old approve-each-reel Studio on Dec 10. It talks
only to `api.github.com` with the owner's fine-grained key (kept in that browser). The owner uses it on a laptop;
it also works on a phone. Owner's taste (Dec 11): calm and minimal, show what matters now, details one click away,
smooth eased motion, never cartoonish, no red/gold or Marvel clichés.

## Where it stands: v2026.12.11-3 (on main and live; hosted copy identical, commit c787beb in reelmaker-studio)
**It has NOT been touched since Dec 11. Two things asked for are not built (see "Half-done").**

Opens to: a status sentence, a short "needs you" list (red health problems first, then **NEEDS OWNER** report lines;
max 4; each opens its section), and the **Next on YouTube** / **Next on Instagram** cards (countdowns). Below, six
collapsible sections, each with a one-line summary and a coloured dot (open state is remembered in localStorage `rm.open`):
- **Health**: tick heartbeat, Mac builder, uploads (24 h, failures, queue low), watchdog; plus the **On time** layers
  (clock loop running, cron-job.org ping, hourly tick) and the ntfy subscribe hint (`ntfy_topic`).
- **Mac**: "Can I close my Mac?" verdict and ETAs (live render-check runs + jobs API start time; median / p80 / max of
  the last 30 successful runs; scaled per reel for multi-reel builds); "Where the work runs" (Mac vs GitHub run time,
  Claude ticks, today / 7 days). Top bar always shows "Safe to close at HH:MM (in N min)" with a live countdown, a
  progress ring, and a "Tell me" browser notification.
- **Schedule**: 48-hour view of YouTube slots plus an Instagram row (forecast, same rules as `reelmaker/instagram.py`),
  the "Coming up" queue with a **Hold** switch per not-yet-uploaded reel, and **Controls**.
- **Controls** (writes `config/pipeline.json`): YouTube public times, keep-scheduled min/max, pause, **Build reels on
  Mac/GitHub** (`builder`). Instagram times/delay are shown read-only. Also **Request reels** (writes `topics/requests.yaml`).
- **Production**: batches by ledger stage (docs/14 ledger), live Mac progress, ready / held / scheduled counts, render branches.
- **Library**: everything posted with YouTube links; views, % viewed, shares, subs (sortable) from `private/status/stats.json`; **Refresh stats** dispatches `stats.yml`.
- **Reports**: newest lines from every `status/reports/<chat>.md`.
The Instagram card turns red when the newest `instagram.yml` run failed (< 6 h) or a slot passed 2 h ago with a ready reel and no post.

## Files and what it writes
- `studio/index.html` (the page, one file; bump `const VERSION` on every change).
- `studio/test/control-room.js` + `studio/test/fixtures/` (tests). `studio/mockups/` (the two original directions; `built/` = screenshots). `docs/08-studio.md` (the feature/safety doc). `status/reports/dashboard.md` (my log).
- **Writes only**, via the contents API (re-read, send sha, retry up to 3 on conflict, show the commit): `config/pipeline.json` (only changed fields, rest kept), `episodes/settings/<id>.json` (`approved:false` = hold), `topics/requests.yaml`. **Never episode YAML.** It also dispatches workflows: `stats.yml` (needs Actions: write on the key).
- Reads: `status/{tick,watchdog,stats}.json`, `config/pipeline.json`, `episodes/**`, `docs/14-continuous.md` (ledger), `status/reports/*.md`, Actions runs/jobs, branches, issues (optional).
- Safety: strict CSP, js-yaml 4.1.0 pinned with integrity hash from cdnjs, `connect-src api.github.com` only, thumbnails only from `i.ytimg.com`. Key in localStorage (`rm.repo`, `rm.token`); "Forget key" in the gear menu. Old Studio keys (`studio.*`) are taken over automatically.
- Key needs: Contents read/write, Actions read/write. Issues read is optional (alerts come from `status/watchdog.json`).

## Hosted copy and sync
`ANANT0419/reelmaker-studio` (public) holds `index.html` (a copy of `studio/index.html`) and `privacy.html` (needed by Google's consent screen). To publish:
1. Change `studio/index.html`, bump `VERSION`, run the tests, merge to main.
2. `add_repo anant0419/reelmaker-studio` (push access) and clone it, `cp studio/index.html <clone>/index.html`, commit, push to main (or `gh api -X PUT repos/ANANT0419/reelmaker-studio/contents/index.html` with the current sha). Pages rebuilds in ~1-2 min; check with `curl -s https://anant0419.github.io/reelmaker-studio/ | grep VERSION`. (The Pages build-status API is blocked by the proxy.)
The page warns when the hosted copy is older than the repo copy.

## Tests
`node studio/test/control-room.js [outdir]` (Playwright is preinstalled; `PAGE=https://anant0419.github.io/reelmaker-studio/` tests the hosted copy). A fake `api.github.com` is built from the repo's real files plus `studio/test/fixtures/` (real run history); writes go to memory only. About 40 checks across: normal, Dec 9 pinned snapshot (fixed clock, so it doesn't drift), conflicts, trouble, stats, reports, Mac/usage, on-time, Instagram forecast and failed run, empty, loading, key refused, connect, phone (no sideways scroll). Screenshots land in `studio/test/shots/` (git-ignored; copy keepers to `studio/mockups/built/`). Run it before every publish.

## Half-done (the owner expects these)
1. **System health section: NOT BUILT.** The auditor's data has been on main since Dec 11 and I never got its message (send_message was refused). Real `status/audit.json` keys: `at, state (ok|warn|bad), summary, score, nodes{id:{health,note,url}}, expiries[{what,expires,days_left,renew,url,node}], cleanup[{id,what,why,risk,owner,needs_ok,size_mb,approved}], failures[{what,count,window,last,note,url}], findings, cost, size_history`; graph in `config/system-map.yaml` (nodes `{id,label,kind,ref}`, edges `{from,to}`: "to depends on from"). Owner wants it as one of the MAIN parts: overall state, clickable dependency graph (click a node = highlight what it affects, coloured by health), expiries countdown, cleanup proposals with **Approve** buttons, recurring failures. Plan: first drawer above Health; one-line summary plus dot; adds a "needs you" line when `state` is `bad` (and optionally `warn`). **Approve** = append `{id, approved_at, by: "owner via dashboard"}` to `status/audit-approvals.yaml` (re-read, sha, retry); the push runs the cleanup in `audit.yml` and marks the entry `done`. Entries with `needs_ok` also need the owning chat's `chat_ok: true` (the owner already said "yes to all" on Dec 11 for the first batch; the 37 new proposals need fresh approval). Show already-`done` entries as finished. Optional "Run audit now" button = dispatch `audit.yml`. See `docs/21-system-map.md` and `status/reports/auditor.md`.
2. **"Start night render" button: NOT BUILT.** `docs/handover/build.md` describes night mode (`mac_render: night`, held jobs in `status/night-queue.json`, currently `[]`). Button = dispatch `night-render.yml` (inputs `only=all`, `where` blank = Mac); show the number of held jobs from `status/night-queue.json` and when they were held. Put it in the Mac section. Not yet verified on the real Mac (caffeinate).
3. **My pending cleanup OK:** the auditor proposed deleting old finished-reel preview videos on the `previews` branch ("Watch preview" loses them). The owner said yes to all on Dec 11, but it waits for this chat's `chat_ok`. The new page no longer uses previews (no Watch preview button), so it is safe to approve: add `chat_ok: true` to that entry in `status/audit-approvals.yaml`.
4. Possible quirk: the Mac card goes red ("asleep?") if any render-check run has been queued over an hour, including a stale queued run for a branch that no longer exists. If it shows red while the Mac is fine, look for such a run.

## Branches
Working branch `claude/control-room` was merged to main (all work is on main); it was deleted by the auditor's approved cleanup on Dec 11. Old pre-dashboard branches `claude/studio-dashboard` / `claude/studio-fixes` (Studio v1, obsolete) were also cleaned up. Branches still on the remote that are not mine and I did not touch: `art/channel-banner`, `blender/mac-test`, `claude/adoring-newton-fhvf0z`, `claude/blender-test`, `claude/editing-v2`, `claude/legend-looks`, `claude/map-journeys`, `claude/marks`, `claude/thennow-stamps`, `probe/thumbs-traffic`, `previews`, and 34 `render/*` branches. Nothing deleted by me in this handover.

## NEEDS OWNER
- Say "go" (or tell the lead) to build **System health** and the **Start night render** button; both are quick now that the data exists.
- Make sure the dashboard key has **Actions: Read and write** (Refresh stats, Run audit, Start night render all dispatch workflows). The old Studio key already has it.
- Still open from earlier: subscribe to the ntfy topic in `config/pipeline.json` (`ntfy_topic`).

## How a fresh chat continues: first 3 steps
1. Read this file, `docs/08-studio.md`, `status/reports/dashboard.md`, and `docs/handover/build.md` (night render). Run `node studio/test/control-room.js` to confirm all checks pass.
2. If this chat can't message the lead: tap the two owner cards (`confirm_repository_trust`, digest comes from the refusal) once, or just report through `status/reports/dashboard.md` (always works).
3. Build **System health** (drawer, graph, expiries, cleanup + Approve, failures) from the real `status/audit.json`, then the **Start night render** button; add fixtures and test scenarios; bump `VERSION`; copy to `reelmaker-studio`; log in `status/reports/dashboard.md`; show the owner before/after screenshots.
