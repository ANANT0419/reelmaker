# Trends and specials (trend chat, from Dec 10, 2026)

Owner: "A branch that studies the trends we focus on. If a trend is very high in numbers, we go outside the
schedule: the regular schedule keeps running, but we make 4-5 special Shorts on that trend, in our own
version, and post them."

## 1. Trend radar
`reelmaker/trends.py`, run by `.github/workflows/trends.yml` every hour (about 1 min on GitHub; YouTube search every 6 h). Inputs: `research/trends.yaml` (topics, keywords, festival calendar). Output:
`status/trends.json` (written only when the fired/hot list changes, or daily). Free sources, no logins:

| Source | What we read | Cost |
|---|---|---|
| Calendar | `research/trends.yaml` events: festivals and dates, each with last year's Wikipedia peak | none |
| Wikipedia | per-article daily views for the watch list (30-day median vs yesterday), and the daily top-1000 list | ~15 calls |
| Google Trends | public daily trending RSS, India and US | 2 calls |
| YouTube | `yt-dlp` search (this week) per topic, then the 4 most-viewed results' metadata | ~10 calls |
| Reddit | not used: it now redirects unauthenticated JSON to a login | |

**"Very high in numbers" = the topic fires** when one of these holds:
- **Planned:** a calendar date 3–14 days away whose main article peaked at **20,000+ English-Wikipedia views/day** around last year's date.
- **Breaking:** **two independent hot signals** on the same topic in one run, or one extreme signal:
  - Wikipedia: yesterday ≥ **5×** the 30-day median and ≥ **20,000** views (extreme: 10× and 100,000);
  - Wikipedia top list: a niche article with ≥ **50,000** views yesterday;
  - Google Trends: ≥ **20,000** searches (extreme: 100,000+);
  - YouTube: a video under 72 h old with ≥ **5,000 views/hour** and views ≥ **3×** its channel's subscribers.

A firing topic opens one GitHub issue labelled `trend` (the owner gets a notification). Nothing is built.
Keywords match whole words (so "rama" is not "Obama"); `archaeolog*` is a prefix.

Run by hand: `python -m reelmaker.trends` (or `--no-youtube`). Wikimedia rate-limits shared cloud IPs now
and then; the code retries, and a failing source is listed in `source_errors`.

## 2. Specials flow
1. Radar fires (or a chat spots something). The trend chat checks the numbers and writes **4–5 angles**.
2. **Owner says yes** (always, for now; after a few batches, ask whether to make it automatic).
3. Research like any batch (`docs/09-research-method.md`): every line a sourced claim, original angle, never a copy of another video. **No** exploiting tragedies or deaths, **no** religious mockery, **no** communal angles.
4. Episodes get `special: true` at the top level of the YAML (and optionally `special_at: "<UTC ISO>"`). Build on `render/trend-<slug>` (the owner's Mac builds, as in `docs/14-continuous.md`), check every sheet, tick `checks:`, set `status: ready`, merge to `main`.
5. Log the batch in the ledger in `docs/14-continuous.md`.

## 3. Posting outside the schedule
`reelmaker/posting.py` + `reelmaker/upload.py` (tests: `python -m unittest discover tests`):
- A special goes public in its **own slots**: `special_slots_ist` in `config/pipeline.json`, default the **midpoints between regular slots** (with 08/13/19 IST since Dec 10: **01:30 10:30 16:00 IST**), one per slot, filling the first free one (a special pinned days ahead does not push the others back). Or at its `special_at` time, if that is 20+ min away, free, and not within 45 min of a regular slot.
- It is recorded as `youtube.special: true` in `episodes/uploads/<id>.json`.
- The regular queue ignores specials: `next_slot` and `scheduled_ahead` (the buffer, `buffer_max`) count regular reels only. So specials never move, delay or crowd out a regular reel.
- A due special uploads first, even when the regular buffer is full. `paused: true` and a hold in the dashboard (`approved: false`) stop specials too.
- `produce.yml` chaining is unchanged (`posting next` returns specials). Instagram (since Dec 10, growth chat) posts on its own slots (`instagram_slots_ist`, 12:00 18:30 21:30 IST) 24 h after YouTube; specials skip that delay and go **first** at the next Instagram slot (`instagram.due`).

## Sources in the radar (Dec 10, after the global study `reports/Global trend sources for Shorts.md`)
Calendar · Wikipedia per-article, top (en) and **top for India** · Google Trends RSS (IN, US) · **news and heritage RSS** (Archaeology Magazine, Live Science, ScienceDaily, UNESCO WHC, The Hindu, Indian Express, Times of India, PIB English) · **YouTube Data API** with the channel's own login (4 searches an hour; page scraping removed, it breaks YouTube's terms) · **Instagram roundups** (Virlo daily; Later, SocialBee, Metricool weekly; Buffer monthly; SocialKetchup for India), refreshed daily, songs named on 2+ lists flagged · owner tips. An **exclusion list** (`exclude_keywords` in `research/trends.yaml`) drops politics, communal angles, crime and tragedies before anything counts.
Next candidates (owner decisions): Reddit API approval, Google Trends API alpha, GDELT volume spikes, Bluesky/Mastodon trend lists, a computed festival calendar.

## Instagram watch (owner, Dec 10: trends move fastest on Instagram)
**Status Dec 10: parked.** Tested live: Meta refuses hashtag search ("To use 'Instagram Public Content Access', your use of this endpoint must be reviewed and approved by Facebook") and reading other accounts ("Application does not have permission for this action"). Both need Meta **App Review** with business verification, a privacy-policy URL and a screencast; that is the owner's call. Until then Instagram trends come from the owner's tips, and the other sources (Google Trends, Wikipedia, YouTube) stand in. The code below stays ready: restore the lists in `research/trends.yaml` once approved.

The radar runs **every hour** (YouTube search only every 6 h, to save Actions minutes) and reads Instagram through the Graph API with our own account:
- **Hashtags** (`research/trends.yaml` → `instagram.hashtags`): each one's top posts; a post under 72 h old with 50,000+ likes is hot. Meta allows 30 unique hashtags per 7 days, so the list stays short and fixed.
- **Profiles** (`instagram.profiles`): business/creator accounts in our niche; a post with 5× that account's median likes (and 10,000+) is hot. Empty for now: add handles the owner or the growth chat names.
- **Patterns**: a hashtag that appears in the top posts of 3+ watched hashtags at once (a format or topic spreading) is listed under `patterns` in `status/trends.json`.
- **Songs and dances**: the API does not expose a reel's audio, and reels posted through the API cannot use Instagram's music library. So trending audio comes from the owner's tips, and we adapt a trend's *format or idea* in our own style rather than copying a dance or a song.
- **Owner tips**: a trend the owner reports (dashboard → `topics/requests.yaml`, `kind: trend`, with `topic`, optional `link` and `note`) fires at once as a proposal; the trend chat checks it and proposes 4–5 angles.

## World mode and the forward calendar (owner, Dec 11)
Owner: "trend can be for anything ... all over the world, there are various trends or things that if we upload a day
prior or on that day would be a hit." So the radar is no longer temple-only:

- **World mode.** A page or search outside our niche becomes `world:<name>` when it is big *and* spiking: en-Wikipedia
  top list >= 150,000 views/day, India's top list >= 40,000, or a Google Trends query >= 100,000, and (for Wikipedia)
  >= 5x the page's 30-day median. A Google query and a Wikipedia page on the same name merge into one topic, so a
  world topic fires with 2 sources. The exclusion list still applies, plus `world_exclude_descriptions` (Wikipedia's
  one-line description: politicians, military, crime, disasters...), and a page is dropped when Google's story on the
  same name is excluded (a death, a crime). The trend chat still judges every world topic for a "connecting the dots"
  angle before proposing it; celebrity news without a history angle is skipped.
- **Forward calendar** `research/calendar.yaml`, 4-8 weeks ahead: festivals of every major faith and culture,
  astronomy, anniversaries and big events. Each entry has `post_on` (the day before or the day itself), an angle, a
  status, and last year's demand (`python -m reelmaker.trends --calendar-peaks` fills `peak_last_year`). An entry fires
  4-8 days before `post_on` when last year's peak was >= 20,000/day, unless it is already decided
  (`yes`/`done`/`deferred`/`no`). The trend chat extends it every week. Owner (Dec 11): **keep ideas in store; start each special about a week before
  its date** (research, Mac build, check, schedule), not weeks ahead, so newer trends can still change the plan.
- The old `events:` list in `research/trends.yaml` moved into the calendar.

- **Pegs and questions (breakout study, docs/20 §6 #5, A2, A4).** A peg (a film, a festival, temple news like the
  Konark drilling) supplies the question viewers already have, the strongest common factor in the 16 breakouts.
  Live pegs: publish within 24-48 h; a film or news peg fades after about 3 weeks (UGPOCKET's Ramayana run: 8.6M,
  7.9M, then 0.8M). Calendar entries carry a `question` (the title). Before proposing any topic, run a **crowding
  check**: `python -m reelmaker.trends --crowding "<search>"` (needs the YouTube secrets, so on GitHub: run the
  `trends` workflow with the `crowding` input). It lists last-30-day Shorts on the search with their views and says
  open / busy / crowded; for a busy or crowded topic, pick an angle nobody took.
- World mode also drops pages whose description shows a life span ending this year or last (a death is the news).

- **Who does what (Dec 11):** the trend chat runs the radar and calendar, proposes, and gets the owner's yes; the
  Research & scripts chat researches and scripts approved specials (brief: angle, question, dates, sources).
  Check-ins at 07:47 and 19:47 IST.

- **Competitor tracker (Dec 22, owner):** `config/competitors.yaml` (big Shorts channels; owner edits),
  `reelmaker/competitors.py`, workflow `competitors.yml` (daily + on demand; YouTube Data API channels/playlistItems/videos,
  ~3 units a channel, no search, no Claude). Output `status/competitors.json` + `status/competitors.md`: each channel's
  Shorts of the last 7 days, breakouts (views/hour vs the channel's median of its last 50 uploads; rough), and words
  3+ channels used this week. The trend chat reads it with the radar and proposes 'come right beside them' reels.
  Owner rules (Dec 22): English for a US/English audience first; the owner picks from a numbered shortlist
  (status/shortlist.md); a competitor video is topic inspiration only: our own research, script, title and visuals,
  never their footage, wording, music or sequence (copyright).

## Daily picks (owner, Dec 22; replaces batches)
1. **GitHub, daily 06:11 IST, no Claude:** `competitors.yml` runs the tracker and writes `status/competitors.md`
   with a numbered shortlist of 12 competitor breakouts (English/US channels first, Hindi at half weight), each with
   its numbers and a 'post by' date (4 days after the competitor posted).
2. **Owner picks 2-4 numbers a day** (to the trend chat, or in the dashboard once it has a box for it).
3. **Trend chat (Claude, only on a pick):** writes our own title and angle for each pick (status/shortlist.md),
   checks the slot and sends the brief to the Research & scripts chat with the competitor links and posting window.
   Competitor videos are topic inspiration only: own research, script, title and visuals.
4. Research & scripts chat builds; specials post at their pinned slots.
Claude reads the shortlist only when the owner asks, so the daily cost is zero until a pick.

## 4. Dashboard (note for the Mission Control chat; trend chat doesn't edit `studio/`)
- A **Trends** card reading `status/trends.json`: fire/hot topics with their numbers (`topics[].signals`), the next calendar dates, and the time of the last run.
- In Schedule/Production, mark reels with `youtube.special` (upload log) or `special: true` (YAML) as **Special**, and leave them out of the regular projection: the "likely slots" model in `studio/index.html` uses every scheduled reel's time; it should use only non-special ones (same rule as `posting.next_slot`).
- Optional later: `special_slots_ist` in the Controls card.
- **Report a trend** button: append `{kind: trend, topic, link, note, status: open}` to `topics/requests.yaml` (the owner's own trend sightings: a reel, a song, a profile, a format). Show `patterns` from `status/trends.json` on the Trends card.

## Candidates log
| Date | Topic | Numbers | Owner decision |
|---|---|---|---|
| Dec 10 | Winter solstice monuments (Dec 21) | en-Wiki "Winter solstice" peaked 72,271/day on Dec 21, 2025 (32× its base); Stonehenge 10,424, Newgrange 4,489 | yes (Dec 10): ready by ~Dec 18 |
| Dec 10 | Vaikuntha Ekadashi / Srirangam (Dec 20) | en-Wiki peak 33,233/day on Dec 30, 2025 (186× base); YouTube: Tirumala "record registrations" videos at 10–24k views in days | yes (Dec 10): ready by ~Dec 17 |
| Dec 10 | Ramayana film (out Nov 5) → the Ramayana in stone across Asia | "Ramayana (2026 film)" still #10 on en-Wiki in week 5 (125,585 views in a day); box office past ₹1,700 crore (Outlook, day 19) | yes (Dec 10): build now, 0038–0041 |
| Dec 11 | Christmas history (Dec 25) | planned: en-Wiki "Christmas" peaked 94,674/day last year; fires 14 days out. Outside the core niche; only a history angle (e.g. India's oldest churches) | later (Dec 11): ask again by Dec 18 (last day to build for Dec 23–24) |
| Dec 11 | Longest night: Yalda (Iran) + Dongzhi (China), Dec 21 | en-Wiki peaks last year: Yalda Night 28,159/day, Dongzhi 20,819 | started Dec 13 (week-before rule); brief sent to Research & scripts chat: 2 reels, Dec 21 10:30 + 16:00 IST |
| Dec 11 | New Year: why Jan 1? | en-Wiki "New Year's Day" 225,008/day | stored: start ~Dec 23 |
| Dec 11 | Sankranti week: Lohri, Sankranti/Pongal/Bihu, Vivekananda (Jan 12-15) | Makar Sankranti 110,609/day, Lohri 51,335, Vivekananda 49,962 | stored: start ~Jan 5 |
