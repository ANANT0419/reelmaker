# The pipeline: from topic to posted reel

```
  1. RESEARCH + SCRIPT        Claude (tokens)       episodes/NNNN-slug.yaml   status: ready
  2. PHOTOS                   produce.py            Wikimedia Commons, credits saved
  3. MAP                      produce.py            EOX Sentinel-2 tiles (if a map shot)
  4. VOICE + WORD TIMES       narrate.py            Kokoro TTS + faster-whisper, local
  5. MUSIC + SFX              score.py              synthesised in numpy, −14 LUFS
  6. ANIMATION + RENDER       compose.py            HyperFrames, 1080×1920, 60 fps
  7. UPLOAD                   upload.py             YouTube Data API + Instagram Graph API
  8. RECORD                   produce.py            episodes/published.json, episodes/uploads/
```

Render once: the review build keeps its video as release asset `master-<id>` (`reelmaker/master.py`) and the post run uploads that file if nothing changed since; otherwise it renders. A 3D reel made in a cloud chat skips the review build: the approved file is handed over as the master (`reelmaker/handover.py`, steps in `reels3d/README.md`). Review builds can run on the owner's Mac instead of GitHub (`docs/11-mac-runner.md`). Only step 1 uses Claude. Steps 2–8 are one command, run on GitHub Actions at posting slots (08:03–22:03 IST, every 2 h):

    python -m reelmaker.produce --next --upload

`--next` takes only **due** episodes: `status: ready`, not held (`episodes/settings/<id>.json` `approved: false` holds one) and within the upload buffer. The owner watches and steers this from the control room dashboard: see `docs/08-studio.md`.

## Where builds run: the `builder` switch (Dec 10)
`config/pipeline.json` `"builder"` on **main** picks where `render-check` (photo scouting + rendering) runs; a tiny `pick` job reads it at the start of each build. Dashboard: "Build on: Mac / GitHub cloud".
- `mac` (default, on): the owner's Mac (`vars.REVIEW_RUNNER` = `reelmaker-mac`; unset = GitHub after all). Videos land in `~/Desktop/reelmaker`, plus everything below.
- `github`: GitHub's `ubuntu-latest` (free, the repo is public; no Mac needed). Mac-only steps are skipped. The owner gets the video from the `previews` branch (dashboard **Watch preview**), the run's artifact `review-<n>` (14 days) and the master release `master-<id>` as before. The watchdog stops warning "waiting for the Mac".
- Tested Dec 10 (`render/cloud-test`, run 48480227285): 0025 and 0028 rendered, plus a scout with CLIP. Per reel ~5.5 min on GitHub vs ~2.8 on the Mac; scout ~6 min (incl. CPU torch install) vs ~4. A 5-reel batch: ~30 min vs ~15. Output matches the Mac master: 1080×1920, 60 fps, same frame count and duration, same loudness (-14.3 / -14.7 LUFS), SSIM 0.98; the only visible difference is a caption fade a frame or two apart. First run downloads Chromium/models; they are cached after (`actions/cache`).
- Switch: dashboard, or edit `builder` on main. Back: set it to `mac`. Builds already queued keep their runner; push again to move one.
- Per-branch override for tests: `# builder: github` in `review/request.txt`. `# test` there = quiet build (no master release, no previews, nothing copied to main).

## Night render (Dec 22): the Mac renders while the owner sleeps
`config/pipeline.json` `mac_render: "night"` (alternative `"anytime"`; only matters while `builder` is `mac`). In night mode a build meant for the Mac is **held**: `render-check`'s `pick` job writes it to `status/night-queue.json` (the dashboard can list it) and the build is skipped. **Start night render** (workflow `night-render.yml`: dashboard button, Actions tab, or the lead chat when the owner says "render now") releases every held job in the order it was held, with `release=true`; each runs on the Mac with `caffeinate -i` (no sudo) so it can't sleep, then lets it sleep again. A failed night job is retried once; a second failure goes to the owner's phone (ntfy).
- **Fallback to GitHub:** a held job that can't wait (a special's `special_at` minus 2 h, or `night_max_wait_hours`, default 20) is sent to GitHub's cloud by the clock's 5-minute check (`reelmaker.night expire` -> `night-render.yml only=expired where=github`).
- **Settings:** `night_start_ist` (23:00; only used for the fallback maths), `night_max_wait_hours` (20). Back to normal: `mac_render: "anytime"`.
- **Other Mac jobs (Blender):** add boolean input `release` and string `where`, call `python3 -m reelmaker.night gate` in the first job with `BUILDER=mac KEY=<unique> WORKFLOW=<file> REF INPUTS EPISODES` (see `pick` in render-check.yml), and skip the Mac job when it prints `HOLD true`. Pushes to old `render/*` branches cut before Dec 22 run their own old workflow, which ignores night mode: cut new branches from `main`.
- Tested Dec 22 on `render/night-test`: held (queue entry written, build skipped), then released to GitHub and built. Not yet seen on the real Mac: the first night render is the test of `caffeinate`.

## Step 1: what a script session does (Claude)

Per topic, in one sitting:
0. **Read `topics/requests.yaml`** (requests from the Studio) and script those first; set each one's `status: done` with `episodes: [ids]`.
1. **Pick topics** worldwide with a real "wait, what?" fact and good free photos: lost engineering, ancient science, places that shouldn't exist, and **dots** (overlaps, inversions, "older than", living links, still running). Method and scoring: `docs/09-research-method.md`. Leads: `python -m reelmaker.dots` over `research/anchors.yaml` (add anchors as you research).
2. **Research from sources**, not memory. Wikipedia (raw wikitext: `index.php?title=X&action=raw`) and the sources it cites. Every narrated line maps to a claim labelled `fact`, `estimate`, `tradition` or `contested`. Drop any number you can't find in the cited source.
3. **Script**: about 25–45 s, 75–135 words, Kokoro speed 1.16. Photos: list what each shot needs under `photos_wanted:` (query and what it must show), push the episode to a `render/*` branch, and the review build writes candidate sheets to `review/<id>/photos/`. Pick by eye, move the refs to `photos:`, then tick the `checks:`. Hook in the first line. One idea per shot, one visual per sentence (list a `photos_wanted:` entry for each). End with a question.
4. **A visual for every sentence** (owner, Dec 11; the rule and syntax are in `docs/19-editing.md`): real photo first, then a stand-in tagged `ILLUSTRATIVE`, then an animated scene (`reelmaker/scenes.py`: maps, counters, calendars, plans). Use `visuals:` in each shot. Plus at least one signature animation: a set-piece from `reelmaker/pieces.py`, or a new one when the idea needs it.

   | Set-piece | What it shows |
   |---|---|
   | `iso_carve` | a hill carved top-down |
   | `timeline` | a year ruler with a race between two dates |
   | `workers` | a crowd of N people |
   | `balance` | which side takes more effort |
   | `bars` | a comparison |
   | `height` | an object vs stacked people |
   | `rustfilm` | a microscope view |
   | `section` | a stepwell cross-section with a dive or silt fill |
   | `invert` | an upside-down temple |

   Overlays for photo shots: `keycap` (CTRL+Z) and `impact` (cannonball).
5. **Photos**: search Commons (`reelmaker.commons.search`). Keep only CC0, CC BY, CC BY-SA or PD. List them under `photos:`.
6. Set `status: ready`, write `description:`, commit. It appears in the Studio as *held* until the owner approves and schedules it.

**Batch it:** a week of scripts in one session is far cheaper than one session per reel. A scheduled Claude session can do this weekly (see "Automating step 1").

## Review before it goes public

- **Here:** `python -m reelmaker.compose EP.yaml --draft` uses placeholder photos. Preview frames with Playwright (`tl.seek(t, false)` so counters update).
- **On GitHub:** push the episode to a branch named `render/<anything>`. The `render-check` workflow builds it with real photos and commits contact sheets to `review/` on that branch, without uploading.

## One-time setup (the owner)

### YouTube (about 15 minutes, all in the browser)
1. console.cloud.google.com → new project "reelmaker" → APIs & Services → Library → **YouTube Data API v3** → Enable, and **YouTube Analytics API** → Enable (for stats).
2. OAuth consent screen → External → app name, your email → Scopes: skip → Test users: add the channel's Google account. Then **Publish app** ("In production"). In Testing mode the login expires every 7 days. You'll see an "unverified app" warning when you sign in, which is fine for your own channel.
3. Credentials → Create credentials → OAuth client ID → **Web application** → Authorised redirect URI: `https://developers.google.com/oauthplayground` → copy the Client ID and Client secret.
4. developers.google.com/oauthplayground → gear icon → tick "Use your own OAuth credentials" → paste both → Step 1: type both, separated by a space: `https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/yt-analytics.readonly` (full YouTube access: upload, reschedule, read stats; plus Analytics. `youtube.upload` alone can only upload). Then GitHub → Settings → Secrets → Actions → `YT_REFRESH_TOKEN` → Update. Check with the `stats` workflow (Actions → stats → Run): its log lists the scopes → Authorize APIs → sign in with the channel account → Step 2: **Exchange authorization code for tokens** → copy the **Refresh token**.
5. Stats: `reelmaker/stats.py` (workflow `stats.yml`, daily 07:53 IST) writes `private/status/stats.json`: live views/likes per reel, plus watch time, % viewed, shares and subscribers from the Analytics API (about 2 days behind). Studio-only Shorts numbers (viewed vs swiped) are not in the API.
6. Optional but needed for public auto-posting: submit the YouTube API Services audit form (until it passes, API uploads are locked to private).

### Instagram
Owner's click-path: `docs/15-instagram-setup.md` (Instagram API with Instagram Login, no Facebook Page; only the secret `IG_TOKEN` is needed, `SECRETS_PAT` optional for auto-renewal).
Instagram cannot schedule, so `instagram.yml` (every 15 min) posts each reel when its YouTube slot passes (`reelmaker/instagram.py`); `produce.yml` uploads only to YouTube.

### Photo platforms (optional, about 5 minutes each, all free)
Wikimedia Commons needs no key; it is still the best source for exact historical spots. These add more, often higher-resolution, photos. Find them with `python -m reelmaker.photos search "<place>" --min-height 1900` and reference them in an episode as `flickr:<id>`, `pexels:<id>` or `unsplash:<id>`.
- **Flickr** (CC BY / BY-SA / CC0 / PD only): `FLICKR_API_KEY`. *Status Dec 2026: Flickr only issues keys to paid Pro accounts, so this is unset.*
- **Pexels**: `PEXELS_API_KEY`. *Status Dec 2026: Pexels has paused new keys, so this is unset.*
- **Unsplash**: unsplash.com/developers → *New application* → *Access Key* → `UNSPLASH_ACCESS_KEY`. (Set, Dec 2026. Demo app, 50 requests an hour. The owner asked to use it sparingly: `photos.search` only asks Unsplash when Commons has fewer than 4 frame-filling results. We report each download as their terms ask.)
- Stock sites mislabel places: check every pick against Commons or a known photo before it goes in a script.

### Put them in GitHub (never in chat)
Repo → Settings → Secrets and variables → Actions → New repository secret:
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_TOKEN` (+ `SECRETS_PAT` to renew it), and optionally `FLICKR_API_KEY`, `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY`.

### Platform rules to know

- **YouTube:** uploads from an *unaudited* API project are locked to **private**. Apply for the free audit (YouTube API Services audit form) before scheduled posting. Until then, flip each video to public in YouTube Studio. The default quota allows 100 uploads a day.
- **Instagram:** 50 API posts per 24 h (Meta's docs say 50 or 100; we post at most 8). Tokens last 60 days; `instagram-token.yml` renews monthly if `SECRETS_PAT` is set, and the watchdog warns 10 days before expiry.
- **Credits:** CC BY-SA photos need attribution. YouTube: full list in the description. Instagram: authors and licences in one line of the caption.

## Automating step 1 (later)

A scheduled Claude Code session, weekly, with the prompt: "research and script 7 new episodes following docs/07-pipeline.md step 1; commit to main". It writes the YAMLs and GitHub Actions does the rest. Cost: one session of tokens a week.

## Cost and capacity

| Resource | Use | Free limit |
|---|---|---|
| GitHub Actions, private repo | ~15–25 min a reel (2 CPU, 60 fps) | 2,000 min/month ≈ 80–130 reels/month |
| YouTube | 100 uploads/day | |
| Instagram | 100 posts/24 h | |

For 7–15 reels a day, either make the repo public (unlimited Actions minutes) or run the same command on your own computer with cron.

- Photo scouting (Dec 9): `python -m reelmaker.scout episodes/<ep>.yaml` ranks candidates (exact place via Wikidata, then Commons, The Met, Library of Congress, Openverse, Unsplash) and writes `review/<id>/photos/suggested.yaml`; check by eye, then copy into `photos:`.

- Posting (owner, Dec 9): a reel posts **as soon as it is `status: ready`** (YouTube private; the owner makes it public by hand). No time slots: each run posts one and starts the next while more are due (YouTube's daily upload quota is the only limit; the 2-hourly cron retries). After a reel is on every platform in its settings (YouTube, and Instagram at its slot), `reelmaker/cleanup.py` deletes its master release and `review/<id>/`; the Mac drops its Desktop copy and work files. The episode YAML, `episodes/uploads/<id>.json` and `<id>-upload.md` stay.
- Going public (owner, Dec 9): (updated Dec 10) each upload gets the next free public slot: 4 in the morning and 4 in the evening, 75 min apart, India time (07:00 08:15 09:30 10:45 · 18:00 19:15 20:30 21:45; `SLOTS_IST` in `reelmaker/posting.py`, owner Dec 10). Uploads keep **10–15 reels scheduled ahead**: they pause at 15 and resume as each goes public (`python -m reelmaker.posting buffer`). That is 8 a day, so the ticks must make about 8 reels a day (`YT_SCHEDULE=off` turns scheduling off). Recorded as `publish_at` in `episodes/uploads/<id>.json`. If YouTube drops the time (unaudited API project), the log says so and the owner publishes by hand.
- Trend specials (trend chat, Dec 10): an episode with top-level `special: true` goes public in its own slots (midpoints between regular slots, with 08/13/19 IST: 01:30 10:30 16:00 IST; or its `special_at`), outside the regular queue and its buffer. Radar, trigger and flow: `docs/16-trends.md`.
