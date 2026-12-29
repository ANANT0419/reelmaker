# reelmaker: START HERE (master handover, Dec 25 2026)

This is the entry point for any new chat, including chats in the reelmaker Claude Project. Everything the project has done lives in this repo (ANANT0419/reelmaker); no chat holds anything that isn't written down here. Read in this order:
1. This file.
2. `CLAUDE.md` (project rules).
3. `docs/22-lead-handover.md` (the lead's running log; the "Update Dec 22" section is the latest).
4. `docs/handover/*.md`: one handover per working area (see §6).
5. `status/reports/*.md`: each chat's mailbox to the lead. "**NEEDS OWNER**" lines are decisions waiting for the owner.

---

## 1. What the project is
- **Goal:** original, fact-checked, non-cringe YouTube Shorts and Instagram Reels, made by an automated pipeline, posted 3/day on YouTube and 3/day on Instagram.
- **History of the content:**
  - Dec 2026, start: Indian temples and history, in a "connecting the dots" style.
  - Dec 20: the owner asked for less temple content and mass-appeal "best info" genres (ancient tech, then vs now, time-scale shocks, lost and found, myths corrected), plus trend specials (solstice, Christmas, New Year).
  - **Dec 22: the channel will commit to ONE niche** (being chosen; see §4).
- **Audience:** always **English, US/English viewers first** (highest ad value). Foreign topics are fine with a US-relatable angle.
- **Editing bar (Dec 22):** **Zack D. Films**: full 3D animation, a new shot every 2-4 words, a camera that is always moving, a story with a twist, numbers shown inside the scene, tiny captions. Study: `research/editing/refs/zackd/`. Earlier bars: Stories Unarchived (`docs/01`), LENSGRAPHER (`docs/19`), animated elevation-map "what if" reels (`research/editing/refs/notes.md`).
- **Results so far (Dec 18):** about 42,900 channel views and 136 subscribers; about half the viewers are in the US; 6 Instagram posts. The best reels were 27-32 s long, showed one visible wonder and used statement titles (`docs/23-next-directions.md`, `docs/20-breakout.md`).

## 2. Owner rules (must follow)
- **Ask before starting anything.** "Pause" means nothing runs unprompted. (A research run on Dec 18 started without a clear go, and the owner was upset.)
- **Keep Claude usage low.** The owner is on the Claude **Pro** plan; balance quality against limits. Move long chats to fresh ones with a handover note.
- **Short, plain updates**, in simple words. Tell the owner proactively about failures.
- **The lead routes work to module chats** and doesn't do module work itself.
- **Study the real thing**, never assumptions; ask the owner when they might have the answer.
- **Security:**
  - Never print or commit credentials. Tokens are pasted by the owner into GitHub secrets or cron-job.org, never into chat.
  - Don't retry or work around safety blocks.
  - No paid GitHub.
  - Never commit third-party videos (frame sheets and notes are OK).
  - Don't handle the owner's Mac password.
  - Branch chats never attach the owner's Mac (request_computer_folder); Mac work goes through the self-hosted runner.

## 3. How it works (machinery)
**Pipeline (source of truth: `docs/07-pipeline.md`; module map: `docs/12-modules.md`, `docs/21-system-map.md`):**
1. Research → `episodes/NNNN-slug.yaml` (claims labelled fact, tradition, estimate or contested, with sources; `docs/09-research-method.md`).
2. Build: `python -m reelmaker.produce`. Photos come from Commons and other sources (`scout.py`, `photos.py`), the voice is Kokoro TTS (`voice.py`, `narrate.py`), the video is put together by `compose.py`, `pieces.py`, `scenes.py`, `drain.py` (maps), `edit.py` and `master.py`, and the cover by `cover.py`.
3. Review renders: push to a `render/*` branch → `render-check.yml` → frame sheets come back in `review/`.
4. Upload and schedule on YouTube (`upload.py`, `posting.py`, `schedule-public.yml`); covers via `covers-set.yml`; Instagram via `instagram.yml` (24 h after YouTube, on Instagram's own time slots).

**Settings: `config/pipeline.json`** (the owner or the dashboard can change these). Values on Dec 25:

| Setting | Value |
|---|---|
| YouTube slots (IST) | 08:00, 18:00, 20:00 |
| Instagram slots (IST) | 08:00, 18:00, 20:00; `instagram_delay_hours` 24 |
| `research_new_batches` | **false** (no batches; owner, Dec 22) |
| `claude_tick` | false (the Claude tick is off) |
| `builder` | **mac** |
| `mac_render` | **night** (Mac renders wait for "Start night render"; `night-render.yml`, `status/night-queue.json`; `night_start_ist` 23:00, with a GitHub fallback if a deadline is near) |
| `ntfy_topic` | reelmaker-aea68c433066 (phone alerts) |

**Workflows (`.github/workflows/`):**

| Workflow | What it does |
|---|---|
| produce | Builds and uploads the next ready episode (2-hourly fallback) |
| clock | Self-renewing on-time loop; the owner's cron-job.org ping every 5 min keeps it alive (token expires around Dec 2027) |
| schedule-public | Makes scheduled videos public at their slot |
| covers-set | Sets YouTube thumbnails |
| instagram, instagram-check, instagram-token | Instagram posting, checks, and monthly token refresh |
| stats, traffic, ytcheck | Analytics into `private/status/stats*.json` and `traffic.json` |
| watchdog, audit | Health checks; ntfy alerts |
| trends | Hourly trend scan → `status/trends.json` |
| competitors | Competitor tracker (`config/competitors.yaml` → `status/competitors.md`); **schedule paused** until a niche is picked |
| render-check, masters, night-render | Review builds, final masters, night render queue |

**The Mac runner:** the owner's M1 MacBook Air is a self-hosted GitHub runner (launchd service `actions.runner.ANANT0419-reelmaker.anants-macbook-air`, folder `~/actions-runner`; `docs/11-mac-runner.md`).
- If jobs sit queued, restart it on the Mac with `launchctl kickstart -k gui/$(id -u)/actions.runner.ANANT0419-reelmaker.anants-macbook-air`.
- Blender 5.3.1 is installed (Dec 22).
- The Mac must be awake to render.

**Dashboard:** `studio/index.html` (`docs/08-studio.md`), hosted copy in the public repo `reelmaker-studio`. It writes only `config/pipeline.json`, `episodes/settings/`, `topics/requests.yaml`.

## 4. Where things stand (Dec 25)
- **Posting:** episodes up to about 0091 exist (92 episode files). Christmas specials 0064-0067 were scheduled for Dec 24-25. Batch 9 (0072-0079), New Year (0068-0071), map reels and the trend picks were built from Dec 20-22. Check `episodes/published.json` and `private/status/stats.json` for what actually went out.
- **Paused by the owner (Dec 22):**
  - **No new research:** finish and upload only what was already planned.
  - **No daily trend picks** until the niche is chosen.
- **Niche decision:** the niche-study chat delivered `docs/24-niche-study.md` (~20 niches → 5-7 scored, top 2 recommended). **NEEDS OWNER: pick a niche.** The owner is also scouting channels themselves.
- **Planned once the niche is picked:**
  1. A one-page niche guide (tone, reel formula, title style, length).
  2. A reusable 3D/motion kit (characters, sets, camera moves, counters, captions, logo in the scenes, sound effects).
  3. Write 7-10 reels at once each week, render them at night, post on the schedule.
  4. Narrow the competitor tracker to the niche's channels; the owner picks 2-4 ideas a day from its shortlist.
- **Editing:** the Blender test in Zack's style was run in the cloud and through the Mac runner (branches `claude/blender-test`, `blender/mac-test`). Results and the editing handover are in `docs/19-editing.md` § "Handover for the next editing chat (Dec 22)" and `status/reports/editing.md`.

## 5. Owner to-dos
- Pick a niche (`docs/24-niche-study.md`).
- Optional: `sudo pmset -a sleep 0 disksleep 0` on the Mac, so it never sleeps on power.
- Subscribe to the ntfy topic for phone alerts.
- Renew the YouTube interaction limit by 2027-06-10; the cron-job.org token expires around Dec 2027.
- In the Claude app: archive the old Instagram chat and the old temple-batch chat (they only accept that from the owner's device).

## 6. Chats: history and handovers
Handovers live in `docs/handover/<area>.md` (written Dec 25 by each live chat; if one is missing, read that area's `status/reports/` file and its doc).

| Area | Old chat | Status Dec 25 | Handover |
|---|---|---|---|
| Lead #1 | this chat (session_01JivD5232a2FZqUmyd8fBtv) | retiring | this file + docs/22 |
| Lead #2 | session_01JivD521T4iUPFR8dJW49Zw | idle | docs/22 |
| Research & scripts | session_01JivD56MrG6GMb3vTWgwFwh | asked for handover | docs/handover/research.md, docs/14 |
| Trends + competitor tracker | session_01JivD54o13EAAsKtiUDkfaD | asked for handover | docs/handover/trends.md, docs/16 |
| Build runner / night render | session_01JivD52bF48ZD3rpHFp8vTr | asked for handover | docs/handover/build.md, docs/07, docs/11 |
| Dashboard | session_01JivD552c6qHttsbPjSakM7 | asked for handover | docs/handover/dashboard.md, docs/08 |
| Growth / analytics | session_01JivD56ZLpZkTsunwhvnjb2 | asked for handover | docs/handover/growth.md, docs/15 |
| Editing | session_01JivD55ceiegPUhV6DVoiaN | archived | docs/19 § Handover (Dec 22) |
| Niche study | session_01JivD53PmX5MwaZy7AurfF5 | done | docs/24-niche-study.md |
| Pipeline tick | session_01JivD544Cp1m92G9icir1rU | trigger off | status/reports/ticks.md |
| Thumbnails, breakout, auditor, scheduler | archived Dec 22 | done | docs/18, docs/20, docs/21-system-map, docs/17 |
| Instagram | session_01JivD56La7cLyn61TxRX5jw | owner to archive | docs/15-instagram-setup.md |

**Scheduled tasks (Claude):** pipeline tick trig_01JXyzphdzn9u46RBhGo9KxP (off), trend check-in trig_016MATm4cpDYyVnRUHzKsGYK (off), old tick trig_01HPh95U3KXK9aPNmyVLzwdn (off). No Claude job runs by itself now; the GitHub workflows keep posting.

## 7. Branch inventory (Dec 25; nothing deleted)
**Merged into main:** claude/map-journeys, claude/marks, claude/thennow-stamps.

**Open:**
- Lead branch: claude/adoring-newton-fhvf0z.
- Editing studies: claude/editing-v2, claude/legend-looks, claude/blender-test, blender/mac-test, art/channel-banner.
- Previews (videos for the owner): previews.
- Thumbnail probes: probe/thumbs-traffic, render/thumbs-covers, render/thumbs-firstframe.
- Review renders (`render/*`): these hold review builds and frame sheets. Keep them until the owning area's handover says they're safe to delete.
  - batch3, batch4, batch9;
  - temples4, temples6, temples7;
  - scout1, scout2;
  - remaster, mac-test, cloud-test, ig-test, night-test;
  - editing-v2, editing-legendbeat;
  - maps-sample, maps-howrah, melt-0080;
  - holiday-map-1 to holiday-map-4;
  - trend-christmas, trend-newyear, trend-solstice, trend-longest-night, trend-ramayana, trend-vaikuntha;
  - trend-picks, trend-picks-2, trend-picks-3, trend-picks-4.

## 8. Docs index
| Doc | What it holds |
|---|---|
| 01 | Reference study (style bar) |
| 02, 03, 04 | Early drafts: content bible, tools, roadmap (partly outdated) |
| 06 | What we adopt from tutorials |
| 07 | Pipeline |
| 08 | Dashboard |
| 09 | Research method |
| 10 | Status |
| 11 | Mac runner |
| 12 | Modules |
| 13 | Chats |
| 14 | Continuous research |
| 15 | Growth; Instagram setup |
| 16 | Trends |
| 17 | Scheduler and alerts |
| 18 | Thumbnails |
| 19 | Editing (+ editing handover) |
| 20 | Breakout study |
| 21 | Shower thoughts; system map |
| 22 | Content options; lead handover |
| 23 | Next directions (Dec 18) |
| 24 | Attention science; **niche study** |

## 9. How a new Project chat starts
1. Read this file, then `docs/22` (Dec 22 update), then the handover for your area.
2. `git pull`; read `status/reports/` for NEEDS OWNER lines; check `config/pipeline.json`.
3. Tell the owner, in 3-5 plain lines, what you see and what's waiting on them. **Do nothing else until they say go.**
