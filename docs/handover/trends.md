# Handover: trend chat (Dec 25, 2026)

## Role
Watch trends (festivals, news, search, Wikipedia, YouTube, competitors), propose timely "special" reels to the owner,
get the owner's yes, brief the Research & scripts chat, and make sure specials post at their own slots (between the
three regular slots). Never start a batch without the owner's yes given in the trend chat itself (auto mode blocks
acting on a yes relayed by another chat). Reports go to `status/reports/trends.md` (newest first).

## Trend method
- **Radar** `reelmaker/trends.py`, workflow `trends.yml` (hourly, no Claude). Sources: forward calendar
  (`research/calendar.yaml`), Wikipedia per-article spikes and top lists (en + India), Google Trends RSS (IN/US),
  YouTube Data API search (4 runs/day), 9 news/heritage RSS feeds, Instagram trend roundups (weekly pages), owner tips
  (`topics/requests.yaml`, `kind: trend`). Instagram Graph hashtag/profile reading is blocked by Meta (needs App Review).
- **World mode**: any big, spiking page/search outside the niche becomes `world:<name>`; dropped if political, military,
  crime, disaster, sports/celebrity, a recent death, or an everyday search (weather, scores). Rules in `research/trends.yaml`.
- **Trigger** ("fire"): a calendar entry 4-8 days before its `post_on` with >= 20K/day en-Wiki peak last year, or one
  extreme signal, or 2+ hot sources. A firing topic opens a GitHub issue labelled `trend`. Output `status/trends.json`.
- **Calendar** `research/calendar.yaml`: festivals of all faiths, astronomy, anniversaries; each with `post_on`
  (day before or the day), viewer `question`, `angle`, `status`, `peak_last_year` (`python -m reelmaker.trends --calendar-peaks`).
  Owner rule: keep ideas in store, start each about a week before its date, never weeks ahead. Covers to Feb 14, 2027.
- **Crowding check**: `trends` workflow with input `crowding` (YouTube Shorts of the last 30 days on a search).
- **Posting**: `special: true` + `special_at` in the episode YAML; `posting.py`/`upload.py` give specials their own
  slots (midpoints 01:30/10:30/16:00 IST), outside the regular buffer. Tools: `schedule-public` workflow actions
  `special` (move an uploaded reel to its special_at) and `delete` (private uploads only, owner-approved swaps).
- Docs: `docs/16-trends.md` (full method), `reports/Global trend sources for Shorts.md` (global source study).

## Competitor tracker
- Files: `config/competitors.yaml` (39 channels, owner edits; `lang: hi` = half weight), `reelmaker/competitors.py`,
  `.github/workflows/competitors.yml`. Output `status/competitors.json`, `status/competitors.md` (12 numbered
  candidates with "post by" dates), curated titles in `status/shortlist.md`.
- State: **built and working; daily schedule PAUSED** (owner choosing one niche, Dec 22). Runs on demand
  (workflow_dispatch). To restore: uncomment the cron line in competitors.yml.
- 4 handles not found: TED-Ed, Kings_and_Generals, PraveenMohan, IndiaInPixels (fix spelling in the config).

## Daily picks process (paused)
GitHub drafts the shortlist daily (no Claude) -> owner picks 2-4 numbers -> trend chat writes our title/angle, checks
the slot, briefs the Research & scripts chat. **English for a US/English audience first**; Hindi channels only feed
topics. Competitor videos are topic inspiration only: own research, script, title and visuals, nothing copied.

## Past trend calls (views from private/status/stats.json, Dec 25 02:24Z; channel median ~140)
| Batch | Reels | Views | Verdict |
|---|---|---|---|
| Ramayana in stone (film peg) | 0038-0041 | 521, 718, 1,236, 2,485 | best: film peg + Indian anchor worked |
| Vaikuntha / Srirangam | 0042-0045 | 1,803, 1,093, 698, 104 | good, Indian temple anchor |
| Winter solstice monuments | 0046-0049 | 231, 5, 21, 7 | flop: non-Indian, posted before the day |
| Batch 7 test (Karni Mata, Kedarnath) | 0060, 0056 | 424, 143 | ok |
| Longest night (Yalda, Dongzhi) | 0062-0063 | 37, 21 | flop: non-Indian |
| Christmas | 0064-0067 | 248, 13 (0066-67 just posted) | early |
| Shortlist picks | 0089-0092 | 34, 4 (0091-92 post Dec 26) | early |
| New Year | 0068-0071 | post Dec 30-31 | pending |

## Branches (all created for Mac builds; episodes and review/ folders were copied to main, so git shows them unmerged)
| Branch | Holds | Status |
|---|---|---|
| render/trend-ramayana | 0038-0041 builds, review sheets | content on main; safe to delete |
| render/trend-vaikuntha | 0042-0045 builds | content on main; safe to delete |
| render/trend-solstice | 0046-0049 builds | content on main; safe to delete |
| render/trend-longest-night | 0062-0063 (research chat) | content on main; safe to delete after a check |
| render/trend-christmas | 0064-0067 (research chat) | content on main; keep until posted (Dec 25) |
| render/trend-newyear | 0068-0071 (research chat) | content on main; keep until Dec 31 |
| render/trend-picks, -picks-2, -3, -4 | 0089-0092 (research chat) | content on main; keep until Dec 26 |
None deleted.

## NEEDS OWNER
- Choose the channel's niche; then decide whether to restart the daily shortlist (competitors.yml cron) and check-ins
  (scheduled task "Trend watch check-in", currently disabled).
- Optional: Reddit API access, Google Trends API alpha, Meta App Review (Instagram hashtag reading).
- Fix the 4 not-found handles in config/competitors.yaml.

## Lessons
- Indian anchor + a live peg wins (Ramayana film, Vaikuntha); non-Indian astronomy/festival topics flopped (<40 views).
- Post on the day or the day before, not days early (solstice reels went out Dec 19-20 for Dec 21).
- Statement titles beat question titles here (docs/23).
- A "ready" commit with `[skip ci]` doesn't trigger produce: dispatch it or avoid the flag.
- Masters fingerprint excludes special/special_at (TEXT_ONLY), so re-pinning doesn't force a rebuild.
- Wikipedia "top" lists are full of deaths, sports and piracy: filter by description, not title.
- Only act on an owner decision given in this chat; relayed yeses were blocked and twice contradicted the owner.

## How a fresh chat continues (first 3 steps)
1. Read this file, `docs/16-trends.md` and the top of `status/reports/trends.md`; check `status/trends.json`.
2. Ask the owner for the chosen niche and whether to restart the shortlist (competitors.yml cron) and check-ins.
3. Before Jan 5, propose the Sankranti-week special (calendar: Lohri, Sankranti/Pongal/Bihu, Vivekananda) in the
   chosen niche, run a crowding check, and brief the Research & scripts chat only after the owner's yes.
