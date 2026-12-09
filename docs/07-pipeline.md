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

Only step 1 uses Claude. Steps 2–8 are one command, run on GitHub Actions at posting slots (08:03–22:03 IST, every 2 h):

    python -m reelmaker.produce --next --upload

`--next` takes only **due** episodes: `status: ready`, approved in the Studio (`episodes/settings/<id>.json`) and past their publish time. Platforms, privacy and text overrides also come from that file. The owner controls all of this from the phone dashboard: see `docs/08-studio.md`.

## Step 1: what a script session does (Claude)

Per topic, in one sitting:
0. **Read `topics/requests.yaml`** (requests from the Studio) and script those first; set each one's `status: done` with `episodes: [ids]`.
1. **Pick topics** with a real "wait, what?" fact and good free photos. Niche: lost engineering, ancient science, places that shouldn't exist.
2. **Research from sources**, not memory. Wikipedia (raw wikitext: `index.php?title=X&action=raw`) and the sources it cites. Every narrated line maps to a claim labelled `fact`, `estimate`, `tradition` or `contested`. Drop any number you can't find in the cited source.
3. **Script**: about 40–46 s, 120–135 words, Kokoro speed 1.16. Hook in the first line. One idea per shot. End with a question.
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

### GitHub secrets (repo → Settings → Secrets and variables → Actions)

| Secret | Where it comes from |
|---|---|
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET` | Google Cloud console → new project → enable **YouTube Data API v3** → OAuth consent screen (External, add yourself as a test user) → Credentials → OAuth client ID → type **TVs and Limited Input devices** |
| `YT_REFRESH_TOKEN` | run `python -m reelmaker.upload auth-youtube` with the two values above set, open the link, sign in with the channel's Google account |
| `IG_USER_ID`, `IG_TOKEN` | Instagram **professional** (Creator or Business) account linked to a Facebook Page → developers.facebook.com → app with Instagram (Facebook Login for Business) → Graph API Explorer: token with `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement` → exchange for a long-lived token. Get the IG user id from `GET /me/accounts?fields=instagram_business_account` |
| variable `IG_API` (optional) | only if you use Instagram Login instead of a Facebook Page: `https://graph.instagram.com/v21.0` |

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
