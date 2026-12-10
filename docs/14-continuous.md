# Continuous mode (from Dec 9, 2026)

The owner wants the pipeline to run around the clock: 10–20 researched scripts always waiting,
batches of 5–7 reels built on the Mac, and every finished reel uploaded to YouTube as **private**
straight away. **Auto-public (owner decision, Dec 9, confirmed that night):** each upload gets the next free public slot: 4 in the morning and 4 in the evening, 75 min apart, India time (07:00 08:15 09:30 10:45 · 18:00 19:15 20:30 21:45; `SLOTS_IST` in `reelmaker/posting.py`, owner Dec 10). Uploads keep **10–15 reels scheduled ahead**: they pause at 15 and resume as each goes public (`python -m reelmaker.posting buffer`). That is 8 a day, so the ticks must make about 8 reels a day. The owner reviews after publishing and takes down anything wrong, so the tick's own checks (every sheet, every claim sourced) are the last gate before the public channel: when in doubt, leave a reel as draft and say why. (`schedule-public` with `action: unschedule` can remove a schedule once the YouTube token has the full `youtube` scope; today it has only the upload scope.)

## How it runs
| Part | What | Where |
|---|---|---|
| **Pipeline tick** | A scheduled Claude session (fresh each time, every hour; owner, Dec 9: don't wait 4 h) runs the steps below. Scheduled task "reelmaker pipeline tick". | Claude cloud |
| **Builds** | Push to a `render/<batch>` branch: scouts photos, then builds reels; videos go to `~/Desktop/reelmaker`. | Owner's Mac (self-hosted runner) |
| **Upload** | `produce.yml` (lead chat, Dec 9): a push that makes an episode `status: ready` starts a run; it uploads **private** and chains to the next due one. 16 uploads went through on Dec 9, so quota is not the limit at 8 a day; a quota stop retries at the 2-hourly fallback. The Studio can hold one (`approved: false`). Each upload is also given a public slot (`publishAt`, see above; `YT_SCHEDULE=off` turns it off; unaudited API projects may keep it private anyway), so a `ready` reel may go public without the owner watching it: keep the checks strict. | GitHub Actions |
| **Instagram** | `instagram.yml` every 15 min posts each reel to Instagram when its YouTube public slot passes (Dec 10; `docs/15-instagram-setup.md`). The master is kept until then. Live on @aporia3.14 since Dec 10 (first post 0023). | GitHub Actions |

## One tick (do as much as fits; never wait more than ~20 min on a run)
Read `CLAUDE.md`, `docs/10-status.md`, this file's ledger, `docs/07-pipeline.md`, `docs/09-research-method.md`.
00. **Heartbeat.** Every tick, even an idle one, ends by writing `status/tick.json` (`{"at": "<UTC ISO>", "by": "tick", "summary": "<one line>"}`) and pushing it to `main`. The hourly `watchdog.yml` opens a GitHub issue ("reelmaker needs attention") if it is over 3 h old, a build waits over an hour for the Mac, an upload failed, or the queue is running dry; it closes the issue when healthy.
0. **Claim before you work.** Ticks run hourly and can overlap. Before starting a batch's step, set its ledger Stage to e.g. `researching (tick 2026-12-09 17:30Z)` and push to `main` at once; skip any batch another tick claimed under 2 h ago. If nothing is due, end in a few lines (keep idle ticks cheap).
1. **Finished builds → ready.** For each batch in the ledger at *building*: when its latest `render-check` run on the branch is done, fetch the branch and LOOK at each `review/<id>/sheet.jpg`. Wrong photo or broken text: fix the episode and push again. Good: tick the `checks:`, set `status: ready`, merge only `episodes/<id>*` and `review/<id>/` to `main`. It uploads private at the next slot.
2. **Scouted → build.** For each batch at *scouting*: when the run is done, look at every contact sheet in `review/<id>/photos/` and fill `photos:` (real place = real photo of that place; every `photos_wanted` key needs an entry, or it scouts again). Merge `origin/main` into the branch first, commit, push: the Mac builds.
3. **Buffer.** If `research_new_batches` in `config/pipeline.json` is false, skip this step (finish what is in the ledger, research nothing new). Otherwise: The channel needs about **3 reels a day** (owner, Dec 10). **What to research (owner, Dec 10): Indian temples only for now**, following `docs/15-growth.md` (its Strategy and §5): "Why…?" behind a living tradition, then-vs-now with a real old photo, hidden details; ~30% pegged to that week's festival or temple news; 35–50 s; question titles; skip saturated topics (Kailasa 'one rock', Angkor, Abu Simbel, Göbekli Tepe). Leads: 'Growth leads' in `research/leads-temples.md`. Count reels scheduled on YouTube (`python -m reelmaker.posting buffer`) + ready + building + scripts not yet ready. If under 10, or no batch is at *researching*/*scouting*, research a new batch of 5–7 (method: `docs/09-research-method.md`, leads: `research/leads-temples.md`, `python -m reelmaker.dots`; temple/religion "connection" reels do best). Commit the drafts to `main`, cut `render/<batch>` from `main` with `review/request.txt` listing them, push (it scouts).
4. **Mac off?** The owner's Mac is offline every weekday about 08:25–08:50 IST (02:55–03:20 UTC; owner, Dec 10: travelling to college). Builds queued then are normal; a build running at 08:25 IST may fail: re-push it once the Mac is back. Otherwise: If a `render-check` run has sat *queued* for over 30 min, the Mac is off or asleep: don't push more builds; say so in the ledger.
5. Update the ledger below and 1–2 lines in `docs/10-status.md`. Commit and push to `main`.

Rules: don't change render code (`reelmaker/compose.py`, `pieces.py`, templates, `style/`) in a tick; that is a module chat's job. Don't commit third-party videos. Next episode id = highest in `episodes/` + 1.
Pausing: the owner can say "pause" to any chat (it disables the scheduled task), or hold a reel in the Studio.

## Ledger
| Batch | Branch | Episodes | Stage | Notes |
|---|---|---|---|---|
| Temples 1 | `render/temples` | 0012–0017 | ready, posting (Dec 9) | owner approved |
| Temples 2 | `render/temples2` | 0018–0022 | ready, uploading (Dec 9) | weak spots: 0020 `plots` is a 1953 b/w aerial (low-res), 0020 `carpentry` shows the new 2013 shrine, not carpenters; 0022 is short (~20 s) |
| Temples 3 | `render/temples3` | 0023–0028 | 0023–0027 **ready** (tick 2026-12-10 04:10Z); rebuilding 0028 (lion shot retitled "LOST CARVINGS") | every sheet looked at. Fixed: 0025 and 0027 timeline labels overlapped (shortened, 0027 dropped the 1905 mark), 0027 end title wrapped into the CTA. 0028: no free photo of the tsunami lion on Commons after two scouts; that line plays over a Mahabalipuram beach photo. Weak spots: 0023 credit line in the upload text starts "orobudur" (Unsplash title cut by the credits code; a module chat should look); 0027 flag photo |
| Temples 4 | `render/temples4` | 0029–0032 | building (re-run 04:10Z: the 02:19 run failed at "commit review sheets" when the Mac went offline at 08:25 IST) | photos picked for 0030-0032 (every sheet looked at); 0029 re-scouting: no candidate showed the langar itself (only the temple), new queries name the Amritsar langar. Weak spots: 0032 has no close-up of the crown (uses the upper stupa); 0030 exterior is a wide 2030-px-tall shot; 0031 "one of the biggest" (largest disputed) |
| Temples 5 | `render/temples5` | 0033–0037 | 0034, 0036 **ready** (tick 2026-12-10 04:10Z); rebuilding 0033 (red title on red chariot, temple photo mostly sky), 0035 (counter stuck at 0 until the last word), 0037 ("12 skeletons" over a tourist on a camel) | photos picked (every sheet looked at; 0034's "cliff" candidates were all wrong places, used a Commons Ellora cliff). Watch: 0033 "under the wheels" is labelled a traveller's tale; 0035 counts vary (2,200–2,300) |

### Special batches (trend chat, `docs/16-trends.md`)
Trend specials run beside the regular batches: episodes with `special: true`, built on `render/trend-<slug>`, public at the midpoints between regular slots (03:00 09:00 15:00 21:00 IST). They don't count against the buffer and aren't paused by `research_new_batches: false`. Ticks treat a `render/trend-*` batch like any other at *building* (look at every sheet), but **never start one**: only the trend chat does, after the owner's yes.

| Special batch | Branch | Episodes | Trend (numbers) | Stage |
|---|---|---|---|---|
| (none yet) | | | | |

## How the tick is wired (fixed Dec 10)
The scheduled task "reelmaker pipeline tick" (`trig_01JXyzphdzn9u46RBhGo9KxP`, hourly at :05) sends "tick" into one standing session, "Reelmaker: pipeline ticks (24/7)" (`session_01JivD544Cp1m92G9icir1rU`), which has the repo attached. Do **not** set it up as "new session on each fire": those sessions start without repo access and fail in 30 s (that is what failed every hour on the night of Dec 9; the old task `trig_01HPh95U3KXK9aPNmyVLzwdn` is disabled). If the standing session is ever archived, create a new one with the repo as its source and point a new task at it.

## Settings the owner/dashboard can change
`config/pipeline.json`: `youtube_slots_ist` (public times, India time; since Dec 10: 00:00 06:00 12:00 18:00 = 4 a day, 6 h apart), `buffer_min`/`buffer_max` (reels kept scheduled ahead), `paused` (true = upload nothing new; already-scheduled reels still go public; also stops Instagram posts), `instagram_since` (null = Instagram off), `watchdog_stale_hours`. `special_slots_ist` (optional; public times for trend specials, default the midpoints between `youtube_slots_ist`). A push to it starts an upload check at once.
