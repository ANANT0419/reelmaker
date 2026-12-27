# Handover: growth chat (Dec 25, 2026)

Session `session_01JivD56ZLpZkTsunwhvnjb2`. Full log of what happened, newest first: `status/reports/growth.md`.

## Role
Platform algorithms and growth. The growth chat:
- studies how the Shorts feed and Instagram Reels distribution work, and how our niche performs;
- owns YouTube stats and analytics;
- turns numbers into rules for the research and scripts chat, and decisions for the owner;
- never changes render code.

It reports to the lead chat (send_message plus `status/reports/growth.md`).

## Findings so far
Main doc: `docs/15-growth.md` (Strategy at the top, §0–§11, sources at the end).

**Platforms** (§1–2, §10)
- Each Short is tested on its own, on non-subscribers first. Posting time and frequency barely matter on YouTube.
- YouTube's "template / mass-produced" monetization rule is the main risk for a formula channel.
- Instagram weighs watch time, sends per reach and likes per reach. It shows "majority text" frames less and allows max 5 hashtags.

**Niche** (§3, Dec 10)
- Indian sacred places win. The formats that beat a channel's own median: "Why…?" behind a living tradition, then-vs-now with a real old photo, question titles.
- Stories Unarchived: median 132K views per Short at ~3 posts a week.
- Kailasa "one rock", Angkor, Abu Simbel and Göbekli Tepe are saturated.
- Raw data: `research/growth/*.csv`.

**Strong vs weak** (§11, Dec 12; batch 8 rules approved by the owner)
- Winners open with a ≤ 9-word impossible-sounding fact about what's on screen, with an active-verb title.
- Weak ones open on a date or a "links to the Ramayana" clause.
- Length, posting time and retention didn't separate them.

**Stuck reels**
- 0009, 0011, 0018–0022 and 0028 got 0–1 Shorts-feed views: the feed never tested them.
- The Data API shows no setting difference against healthy reels (checked with `ytcheck`).
- Still unexplained.

**Audience** (Analytics, all-time to Dec 25)
- India 17,506, US 12,393, UK 776, Canada 690.
- On Dec 11 the US led (5,814 vs 2,505); India has since overtaken it.

**Channel** (02:24 UTC Dec 25)
- 46,405 views, 140 subscribers, 85 videos.
- Daily views have fallen hard: Dec 9 ≈ 10.9K, Dec 10 7.8K, Dec 11 4.3K, Dec 17 2.9K, Dec 18 1.4K, Dec 19–22 200–450 a day.
- Double-down baseline is now a median of 96 views, so the trigger is 480.
- **This decline is the most important open question.**

**Batch 7 style test** (0060 Karni Mata and 0056 Kedarnath, new editing style)
- Both finished below every old-style reel at 24 h: 0060 395 and 0056 84, against old style 297–1,253.
- Now 0060 424 (52% viewed) and 0056 143 (56% viewed).
- Mixed with 44 s length and question titles, so the cause isn't separated.
- The 48 h verdict reminders (Dec 14–15) never produced a report: treat the verdict as **not delivered**.

**Title test** (batch 8, `python -m reelmaker.titletest`)
- Only 1 question-title reel so far against 13 statements (ratio 1.39×, no conclusion).
- The research chat did not alternate titles as planned.

## Files and tools owned
| Path | What |
|---|---|
| `docs/15-growth.md` | The growth study and every rule/decision since |
| `research/growth/` | Niche CSVs (Dec 10) and the public-page scripts in `tools/` (yt.py, chan.py, search.py, discover.py, chanstats.py, analyse.py) |
| `reelmaker/stats.py`, `.github/workflows/stats.yml` | Stats 4× a day (07:53, 11:45, 18:15, 21:15 IST). Writes `private/status/stats.json` (live views and likes per reel; Analytics % viewed, countries and traffic sources; channel totals and views per day) and appends `private/status/stats-history.jsonl` |
| `reelmaker/doubledown.py` | Breakout detection after each stats run → `private/status/doubledown.json` plus a phone alert; tick step 0b in `docs/14-continuous.md` makes up to 3 follow-ups |
| `reelmaker/titletest.py` | Question vs statement titles, views at 24 h from the history |
| `reelmaker/ytcheck.py`, `.github/workflows/ytcheck.yml` | Read-only Data API diagnosis for given episode ids |
| `reelmaker/instagram.py` (slot logic), `reelmaker/watchdog.py` (missed-slot check) | Instagram on its own slots (12:00, 18:30, 21:30 IST), 24 h after YouTube, best YouTube views/h first; specials exempt |
| `config/pipeline.json` keys | `youtube_slots_ist` (08:00, 13:00, 19:00), `instagram_slots_ist`, `instagram_delay_hours` |
| `research/leads-temples.md` "Growth leads" | Topic leads from the study |
| `status/reports/growth.md` | The growth chat's report log |

## Half-done
1. **Batch 7 style verdict** (48 h) was never written. Numbers are above; it needs a line in `docs/15` §11 and a decision on whether to keep the new editing style.
2. **The title test barely ran** (1 question title). It needs batch 9 to really alternate question and statement titles.
3. **Stuck reels:** the re-upload test (0018 set private, re-uploaded as new) was proposed but never run.
4. **Daily-views decline since Dec 11:** not yet analysed. Check per-reel views per hour by publish date, Shorts-feed share, and whether the stuck rate rose.
5. **`traffic.yml`** (another chat's) fails with a 400 on `day,insightTrafficSourceType` plus `creatorContentType==SHORTS`. Reported, but not fixed by this chat.
6. **`upload.py unschedule`** cannot clear a publishAt (YouTube keeps it). Rescheduling needs Studio or a direct new publishAt.

## Branches
- `claude/growth-study`: the Dec 10 study, already merged into `main`; keep it, nothing pending on it.
- Everything since went straight to `main`.

## NEEDS OWNER
1. Decide on the batch 7 editing style (keep or drop) once the verdict is written.
2. The stuck reels: check the Restrictions column for 0028 in Studio, and approve or decline the 0018 re-upload test.
3. Subscribe to the ntfy topic (`config/pipeline.json` `ntfy_topic`), or breakout alerts won't reach the phone.

## How a fresh chat continues
1. Read `docs/15-growth.md` (Strategy and §11), the top of `status/reports/growth.md`, and this file.
2. Run the stats workflow (Actions → stats → Run, or `gh api -X POST repos/anant0419/reelmaker/actions/workflows/stats.yml/dispatches -f ref=main`), pull `main`, and read `private/status/stats.json` (`channel`, `channel_days`, per-video `analytics` and `sources`).
3. Work the decline first (half-done 4): compare views/h at 24 h by publish date, using `python -m reelmaker.titletest 0002 9999` as a 24 h table. Then write the batch 7 verdict and report both to the lead.
