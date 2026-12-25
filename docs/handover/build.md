# Handover: build chat (build-runner), written Dec 25, 2026

## Role
Owned: where and how episodes are built (`render-check.yml`: photo scouting + rendering + review sheets), the
Mac self-hosted runner, the GitHub-cloud fallback and its switch, night-render mode, and build bugs. Handed
over (not mine any more): cron / clock / triggers -> the scheduler chat (`docs/17-scheduler.md`).
Reports: `status/reports/build.md` (newest first).

## How builds work
- Trigger: push to a `render/<name>` branch (episodes + `review/request.txt`, one episode per line; `#` lines are
  options), or dispatch `render-check.yml` (blank episode = that branch's request.txt).
- Output: `review/<id>/sheet.jpg` + photos committed to the branch and copied to `main` (only the episodes that
  run built); master video kept as release asset `master-<id>` (`reelmaker/master.py`); 720p preview on the
  `previews` branch; 14-day artifact `review-<n>` (optional: the step retries once and can't fail the run).
- Request options (`review/request.txt`): `# builder: mac|github` (override), `# test` (quiet: no master,
  no previews, nothing copied to main), `# hold: <why>` (skip the build).
- **Mac runner:** GitHub self-hosted runner `anants-macbook-air`, label `reelmaker-mac`, folder
  `~/actions-runner`, a login/launchd service installed with `./svc.sh install && ./svc.sh start`
  (service name `actions.runner.ANANT0419-reelmaker.anants-macbook-air`). Restart: `cd ~/actions-runner && ./svc.sh stop && ./svc.sh start`
  (`./svc.sh status` to check). Tools: venv `~/.reelmaker/venv`, ffmpeg in `~/.reelmaker/conda`, models/photos
  in `~/.reelmaker/{models,work}`. Variable `REVIEW_RUNNER=reelmaker-mac` (unset = GitHub). Full setup: `docs/11-mac-runner.md`.
  One build at a time. ~2.8 min per reel.
- **GitHub cloud fallback:** `ubuntu-latest`, free (public repo). ~5.5 min per reel (a 5-reel batch ~30 min).
  Tested Dec 10: same output as the Mac (1080x1920, 60 fps, same frames/duration/loudness, SSIM 0.98; a caption
  fade can land a frame or two apart). Caches: models, Chromium, npm, CLIP weights (`actions/cache`), photos.
- **Switch:** `config/pipeline.json` `builder`: `mac` | `github`, read from **main** by the `pick` job at
  the start of every build (`# builder:` in request.txt overrides per branch). Now: **mac**. Mac-only steps
  (copy to ~/Desktop/reelmaker, tidy ~/.reelmaker) are skipped on GitHub; the watchdog's "waiting for the
  Mac" alert applies only when builder is mac. Docs: `docs/07-pipeline.md` 'Where builds run'.

## Night render (Dec 22)
State: `mac_render: "night"`, `night_start_ist: "23:00"`, `night_max_wait_hours: 20` in `config/pipeline.json`
(only while builder is mac; `"anytime"` turns it off). Mac builds are **held**: the `pick` job writes them to
`status/night-queue.json` and skips the build. **Owner starts them:** dashboard button "Start night render"
(requested from the dashboard chat, not confirmed built), or Actions tab -> `night-render`, or tell the lead
"render now" (`gh api -X POST repos/ANANT0419/reelmaker/actions/workflows/night-render.yml/dispatches -f ref=main`).
Jobs run in order held, Mac kept awake by `caffeinate -i` (no sudo), failure retried once then ntfy
(`after` job). A held job past its deadline (special's `special_at` minus 2 h, or 20 h) goes to GitHub:
the clock's check step runs `python3 -m reelmaker.night expire` -> `night-render.yml only=expired where=github`.
Code: `reelmaker/night.py` (stdlib; `gate`, `release`, `expire`). Tested on GitHub (hold -> release -> build);
**not yet on the real Mac** (caffeinate). Another Mac job (Blender) must copy the `gate` call (docs/07 'Night render').
Branches cut before Dec 22 run their own old workflow and ignore night mode.

## Workflows and files I own
- `.github/workflows/render-check.yml` (jobs `pick`, `build`, `after`), `.github/workflows/night-render.yml`
- `reelmaker/night.py`, `reelmaker/master.py` (masters), `tests/test_photo_cache.py`
- config keys `builder`, `mac_render`, `night_start_ist`, `night_max_wait_hours`; `status/night-queue.json`
- Small edits I made elsewhere: `reelmaker/watchdog.py` (no Mac alert on github; flags silent cron), `reelmaker/produce.py`
  (photo cache keyed by file), `.github/workflows/clock.yml` (one `night expire` line), docs 07, 14.

## Known failures and fixes
- Photo cache reused an old photo after a key was pointed at a new file (0033): fixed, `produce.py` records `ref` in the
  sidecar and re-fetches when it changes.
- Artifact upload failed `ECONNRESET` at the final call on big Mac batches (render/temples4): step is now
  optional with one retry.
- Mac asleep/off: builds wait in the queue; ticks must not push more (docs/14 step 4). Use builder `github`
  or `mac_render` night fallback.
- Interaction limit "collaborators only" protects the Mac runner from strangers' PRs; expires 2027-06-10.
- Dispatch inputs through `gh api` must be `-f "inputs[name]=value"` (plain `-f name=value` gives 422).
- GitHub cron barely fires on this repo: the scheduler chat's clock replaces it (`docs/17-scheduler.md`).

## Branches I created
Remote: `render/cloud-test` (cloud test build: 0025, 0028 + a scout copy; not merged; **safe to delete**, my delete was
refused by the proxy) and `render/night-test` (held/released test; not merged; **safe to delete**). My working
branches `claude/cloud-builder`, `claude/clock`, `claude/build-bugs`, `claude/report`, `claude/handoff`,
`claude/night`, `claude/handover` no longer exist on the remote; their work is on `main`. Nothing deleted
by me beyond that.

## NEEDS OWNER
- Tap "Start night render" before bed once the dashboard button exists (until then: Actions tab or ask the lead).
- Dashboard chat needs the request in `status/reports/build.md` (button + queue list); my messages to it were refused.
- Watch the first real night render on the Mac (caffeinate). If it sleeps, check Battery options (docs/11 step 5).
- Renew the interaction limit by 2027-06-10; cron-job.org token expires ~Dec 2027 (scheduler chat).

## How a fresh chat continues (first 3 steps)
1. Read `CLAUDE.md`, `docs/10-status.md` ('Now'), this file, `status/reports/build.md`, `docs/07-pipeline.md` ('Where builds run', 'Night render').
2. Check health: latest `render-check` runs (`gh api repos/ANANT0419/reelmaker/actions/workflows/render-check.yml/runs?per_page=5`),
   `status/night-queue.json` (what is held), `config/pipeline.json` (`builder`, `mac_render`).
3. Messages to the lead/dashboard chats may be refused (untrusted device): write to `status/reports/build.md` and push to main.
