# reelmaker: context for Claude sessions

An automated pipeline for original, well-researched, non-cringe YouTube Shorts and Instagram Reels. The first uploads are manual; later a scheduled bot posts 7–15 a day.

## Read first
- `docs/10-status.md`: where things stand and what is next (handoff between sessions).
- `docs/01-reference-study.md`: frame-by-frame study of our style reference (Stories Unarchived, "Is This the World's First Shiva Temple?"). This is the quality bar.
- `docs/02-content-bible.md`, `docs/03-tools-and-free-options.md`, `docs/04-roadmap.md`: drafts written *before* the real study. Parts are outdated (they assume a still-image slideshow style). Update them, don't trust them blindly.
- `research/`: study material (contact sheets, spectrograms). `research/tutorials/`: notes on tutorial videos the owner shares; `docs/06-what-we-adopt.md` summarises what we take from them.

## Current direction
- Research and scripting: Claude. Every narrated line maps to a claim labelled fact, tradition, estimate or contested, with a source.
- Visuals: motion graphics from code as reusable templates, built with **HyperFrames** (`heygen-com/hyperframes`, Apache-2.0, CPU render; chosen over Remotion by the owner, Dec 2026). Disable its telemetry. See `docs/06-what-we-adopt.md`. Real photos for real places, AI renders only for what can't be photographed, flat illustration for legends.
- **A visual for every sentence** (owner, Dec 11): real photo first, else a stand-in tagged ILLUSTRATIVE, else an animated scene. No zoom tricks. Rule and syntax: `docs/19-editing.md`.
- Voice: free TTS. Kokoro works (via `kokoro-onnx`, since Python 3.13 breaks the torch package). The owner wants a **relaxed, amused** narrator, so test CosyVoice2 and Orpheus.
- Free and offline preferred; no GPU in cloud sessions.

## Instagram skills
`.claude/skills/ig-*` (MIT, from `Jakeschincariol/instagram-agent-skill`) are for the owner's own upload account: hooks and scripts, captions, a slop check, niche research, plans and audits. They only write drafts; the owner posts. Fill in `templates/instagram/voice.md` once.

## Control room (owner's dashboard; laptop first)
`studio/index.html` + `docs/08-studio.md`: health, schedule, hold, controls (`config/pipeline.json`), requests, production and library for the 24/7 pipeline. It writes only `config/pipeline.json`, `episodes/settings/<id>.json` and `topics/requests.yaml` (never the episode YAML). Hosted as a copy in the public repo `reelmaker-studio`; test with `node studio/test/control-room.js`.

## Style and study tools
- `style/stylesheet.yaml`: fonts, colours, layers, rhythm, visual truth code and audio levels. Every template reads it.
- `.claude/skills/video-fetcher` (MIT, patched for CPU Whisper): transcript plus frames from a video link or file. Needs `pip install yt-dlp whisper-ctranslate2`.

## Working rules (from the owner)
- **This repo is public.** Channel stats and unreleased scripts live in the private repo `reelmaker-private`: `docs/25-private-repo.md`.
- **Study the real thing.** Never build on assumptions from a title, transcript or thumbnail. If a source is blocked, find a route (public downloader sites, etc.) or ask the owner.
- Ask the owner whenever they might have a solution or a decision to make; don't push ahead on guesses.
- Keep updates short and plain.
- Don't commit third-party videos (copyright); keep them local or in scratch.

## Pipeline (current)
`docs/07-pipeline.md` is the source of truth: research → `episodes/NNNN-slug.yaml` (`status: ready`) → `python -m reelmaker.produce --next --upload` (GitHub Actions `produce.yml`, scheduled). Set-pieces live in `reelmaker/pieces.py`; review renders by pushing to a `render/*` branch (sheets come back in `review/`). Renders are 60 fps; animate transforms only (never `top`/`left`/letter-spacing), and use eased or keyframed motion, not 0.04 s yoyo shakes.

## Code (v0, superseded in style)
`reelmaker/` builds a short from `episodes/*.yaml`: Commons photos, Kokoro voice, ffmpeg Ken Burns and ASS captions. Run `scripts/get-models.sh` once for the voice model.
