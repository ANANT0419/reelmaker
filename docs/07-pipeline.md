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

Render once: the review build keeps its video as release asset `master-<id>` (`reelmaker/master.py`) and the post run uploads that file if nothing changed since; otherwise it renders. Review builds can run on the owner's Mac instead of GitHub (`docs/11-mac-runner.md`). Only step 1 uses Claude. Steps 2–8 are one command, run on GitHub Actions at posting slots (08:03–22:03 IST, every 2 h):

    python -m reelmaker.produce --next --upload

`--next` takes only **due** episodes: `status: ready`, approved in the Studio (`episodes/settings/<id>.json`) and past their publish time. Platforms, privacy and text overrides also come from that file. The owner controls all of this from the phone dashboard: see `docs/08-studio.md`.

## Step 1: what a script session does (Claude)

Per topic, in one sitting:
0. **Read `topics/requests.yaml`** (requests from the Studio) and script those first; set each one's `status: done` with `episodes: [ids]`.
1. **Pick topics** worldwide with a real "wait, what?" fact and good free photos: lost engineering, ancient science, places that shouldn't exist, and **dots** (overlaps, inversions, "older than", living links, still running). Method and scoring: `docs/09-research-method.md`. Leads: `python -m reelmaker.dots` over `research/anchors.yaml` (add anchors as you research).
2. **Research from sources**, not memory. Wikipedia (raw wikitext: `index.php?title=X&action=raw`) and the sources it cites. Every narrated line maps to a claim labelled `fact`, `estimate`, `tradition` or `contested`. Drop any number you can't find in the cited source.
3. **Script**: about 25–45 s, 75–135 words, Kokoro speed 1.16. Photos: list what each shot needs under `photos_wanted:` (query and what it must show), push the episode to a `render/*` branch, and the review build writes candidate sheets to `review/<id>/photos/`. Pick by eye, move the refs to `photos:`, then tick the `checks:`. Hook in the first line. One idea per shot. End with a question.
4. **One signature animation** per reel. Pick a set-piece from `reelmaker/pieces.py`, or write a new one when the idea needs it.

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
1. console.cloud.google.com → new project "reelmaker" → APIs & Services → Library → **YouTube Data API v3** → Enable.
2. OAuth consent screen → External → app name, your email → Scopes: skip → Test users: add the channel's Google account. Then **Publish app** ("In production"). In Testing mode the login expires every 7 days. You'll see an "unverified app" warning when you sign in, which is fine for your own channel.
3. Credentials → Create credentials → OAuth client ID → **Web application** → Authorised redirect URI: `https://developers.google.com/oauthplayground` → copy the Client ID and Client secret.
4. developers.google.com/oauthplayground → gear icon → tick "Use your own OAuth credentials" → paste both → Step 1: type `https://www.googleapis.com/auth/youtube` (full scope: uploading *and* scheduling already-uploaded videos; `youtube.upload` alone can only upload) → Authorize APIs → sign in with the channel account → Step 2: **Exchange authorization code for tokens** → copy the **Refresh token**.
5. Optional but needed for public auto-posting: submit the YouTube API Services audit form (until it passes, API uploads are locked to private).

### Instagram (about 20 minutes)
1. Instagram app → Settings → Account type → switch to **Professional** (Creator or Business).
2. Link it to a **Facebook Page** (create an empty Page if needed): Meta Business Suite or Instagram → Settings → Linked accounts.
3. developers.facebook.com → My Apps → Create app (type Business) → add the **Instagram** product (API setup with Facebook Login). Development mode is fine for your own account.
4. Tools → Graph API Explorer → choose your app → Get User Access Token with `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management` → Generate.
5. Same Explorer: run `me/accounts?fields=instagram_business_account` → the number inside `instagram_business_account` is **IG_USER_ID**.
6. Access Token Debugger → paste the token → **Extend Access Token** → copy the long-lived token (about 60 days) = **IG_TOKEN**. The app's App ID and App Secret (Settings → Basic) let the pipeline renew it.

### Photo platforms (optional, about 5 minutes each, all free)
Wikimedia Commons needs no key; it is still the best source for exact historical spots. These add more, often higher-resolution, photos. Find them with `python -m reelmaker.photos search "<place>" --min-height 1900` and reference them in an episode as `flickr:<id>`, `pexels:<id>` or `unsplash:<id>`.
- **Flickr** (CC BY / BY-SA / CC0 / PD only): `FLICKR_API_KEY`. *Status Dec 2026: Flickr only issues keys to paid Pro accounts, so this is unset.*
- **Pexels**: `PEXELS_API_KEY`. *Status Dec 2026: Pexels has paused new keys, so this is unset.*
- **Unsplash**: unsplash.com/developers → *New application* → *Access Key* → `UNSPLASH_ACCESS_KEY`. (Set, Dec 2026. Demo app, 50 requests an hour. The owner asked to use it sparingly: `photos.search` only asks Unsplash when Commons has fewer than 4 frame-filling results. We report each download as their terms ask.)
- Stock sites mislabel places: check every pick against Commons or a known photo before it goes in a script.

### Put them in GitHub (never in chat)
Repo → Settings → Secrets and variables → Actions → New repository secret:
`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, `IG_USER_ID`, `IG_TOKEN`, `FB_APP_ID`, `FB_APP_SECRET`, and optionally `FLICKR_API_KEY`, `PEXELS_API_KEY`, `UNSPLASH_ACCESS_KEY`.

### Platform rules to know

- **YouTube:** uploads from an *unaudited* API project are locked to **private**. Apply for the free audit (YouTube API Services audit form) before scheduled posting. Until then, flip each video to public in YouTube Studio. The default quota allows 100 uploads a day.
- **Instagram:** the Graph API allows 100 published posts in 24 h. Long-lived tokens last 60 days; `python -m reelmaker.upload refresh-instagram` extends one, so put the new value back in the secret.
- **Credits:** CC BY-SA photos need attribution. The upload text carries it (YouTube description; Instagram caption points there).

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

- Posting (owner, Dec 9): a reel posts **as soon as it is `status: ready`** (YouTube private; the owner makes it public by hand). No time slots: each run posts one and starts the next while more are due (YouTube's daily upload quota is the only limit; the 2-hourly cron retries). After a reel is posted, `reelmaker/cleanup.py` deletes its master release and `review/<id>/`; the Mac drops its Desktop copy and work files. The episode YAML, `episodes/uploads/<id>.json` and `<id>-upload.md` stay.
- Going public (owner, Dec 9): (updated Dec 10) each upload gets the next free public slot: 4 in the morning and 4 in the evening, 75 min apart, India time (07:00 08:15 09:30 10:45 · 18:00 19:15 20:30 21:45; `SLOTS_IST` in `reelmaker/posting.py`, owner Dec 10). Uploads keep **10–15 reels scheduled ahead**: they pause at 15 and resume as each goes public (`python -m reelmaker.posting buffer`). That is 8 a day, so the ticks must make about 8 reels a day (`YT_SCHEDULE=off` turns scheduling off). Recorded as `publish_at` in `episodes/uploads/<id>.json`. If YouTube drops the time (unaudited API project), the log says so and the owner publishes by hand.
