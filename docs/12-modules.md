# Modules: how the project is divided (Dec 2026)

Each process is one module with its own inputs, outputs and files. To upgrade something, find its
module here, change only that module, and check the modules listed under "affects".
The contract between modules is **files** (episode YAML, `work/<id>/…`, `out/<id>/…`), so a module can be
rewritten without touching the others as long as it reads and writes the same files.

| # | Module | What it does | Files | Reads | Writes | Affects |
|---|---|---|---|---|---|---|
| 1 | **Ideas** | Finds "connect the dots" leads | `reelmaker/dots.py`, `research/anchors.yaml`, `research/leads-*.md`, `topics/requests.yaml` | anchors, owner requests | lead lists | 2 |
| 2 | **Research & script** | Facts with two sources, labelled; the narration | `docs/09-research-method.md`, `episodes/NNNN-*.yaml` (`claims`, `shots.say`, `checks`) | leads, web sources | episode YAML (`status: draft`) | 3, 5, 6 |
| 3 | **Photos** | Finds, picks and downloads licensed images | `reelmaker/photos.py` (download), `reelmaker/sources.py` (museums, LoC, Openverse, Wikidata), `reelmaker/scout.py` (ranked sheets; outside the fingerprint), `reelmaker/commons.py`, `review/<id>/photos/` | `photos_wanted` | candidate sheets; `photos:` refs; `work/<id>/img/` + credits | 6, 9 (credits in description) |
| 4 | **Maps** | Satellite zoom layers | `reelmaker/maptiles.py` | `map` in YAML | `work/<id>/map/` | 6 |
| 5 | **Voice** | Narration and exact word times | `reelmaker/voice.py`, `reelmaker/narrate.py`, `models/` | `shots.say`, voice, speed | `work/<id>/voice.wav`, `timeline.json` | 6, 7 |
| 6 | **Visuals** | Templates and set-pieces as HyperFrames HTML | `reelmaker/compose.py`, `reelmaker/pieces.py`, `reelmaker/templates/reel.css`, `style/stylesheet.yaml`, `assets/fonts` | YAML, timeline, images | composition | 8 |
| 7 | **Sound** | Original music bed, SFX, final mix | `reelmaker/score.py` | timeline, `hits` | `work/<id>/mix.wav` | 8 |
| 8 | **Render** | HyperFrames → 60 fps video, mux | `reelmaker/compose.py` (`render`), `reelmaker/build.py`, `reelmaker/produce.py` | composition, mix | `out/<id>/upload.mp4` | 9, 10 |
| 9 | **Review** | Contact sheets, preview, owner sign-off | `reelmaker/review.py`, `.github/workflows/render-check.yml`, `review/`, `previews` branch, `~/Desktop/reelmaker` | the render | sheets, preview, `checks:` ticked | 10 |
| 10 | **Masters** | Render once, post the reviewed file | `reelmaker/master.py`, releases `master-<id>` | `upload.mp4`, fingerprint | release asset | 11 |
| 11 | **Posting** | Queue, schedule, upload | `reelmaker/posting.py`, `reelmaker/upload.py`, `.github/workflows/produce.yml`, `episodes/settings/` | ready episodes, settings | YouTube (later Instagram) | – |
| 12 | **Studio** | Owner dashboard | `studio/index.html` (copy to `reelmaker-studio`), `docs/08-studio.md` | repo files | settings, requests | 1, 11 |
| 13 | **Runners** | Where work runs | Mac runner (`docs/11-mac-runner.md`), GitHub-hosted for posting | – | – | 8, 9, 10 |
| 14 | **Instagram text** | Captions and hooks for IG | `.claude/skills/ig-*`, `templates/instagram/` | episode | drafts | – |

Legacy: `reelmaker/render.py` (v0 ffmpeg Ken Burns) is superseded by module 6/8; keep until nothing imports it.

## Rules for upgrades
- **Render once (owner rule, Dec 9):** a saved master is posted as is. Its fingerprint covers only the
  episode's video fields (shots, photos, voice, map…), not the code, so upgrading any module never
  re-renders approved reels. To re-render one on purpose: `masters` workflow with `drop`, then build it again.
- A module may add new fields to the YAML; it must ignore fields it doesn't know.
- Each module should be runnable alone on one episode (most are: `python -m reelmaker.<module> episodes/…`).

## Weakest module now: Photos (module 3). Upgrade plan
**Status (Dec 9): steps 1-4 built** (`scout.py`, `sources.py`); CLIP installs itself on the Mac at the first scouting run. Openverse images are often only 1024 px tall (Flickr's mid size), so they rank below big Commons photos. Problems seen in the temple batch: keyword search returns off-topic images (fish for "Lake Nasser", stupas
from Nepal for "Nalanda cells"), no historic photos (Abu Simbel's 1960s move), and picking from sheets
by hand takes most of the review time. Plan, in order:
1. **Exact subject first.** Look up the place on Wikidata (`P18` image, `P373` Commons category) and search
   *inside that Commons category* before free text. Fixes most off-topic hits.
2. **More open sources**, each behind the same `search(q) -> candidates` interface in `photos.py`:
   Openverse (CC search over Flickr, museums, Commons; free token), The Met (CC0, no key, `v1.1/search`),
   Smithsonian Open Access (CC0, free api.data.gov key), Library of Congress (`?fo=json`, no key),
   Europeana (free key). Museums and archives are where historic photos and paintings are.
3. **Auto-rank** candidates with CLIP (open_clip, CPU, runs on the Mac) against the `need:` text, plus
   resolution and portrait-crop fit; write the top pick into the YAML as a suggestion. The sheet then
   shows "suggested + alternatives", so review is approve/swap instead of choosing from scratch.
4. **No repeats:** a perceptual hash drops near-duplicates across shots and across recent reels.
5. **Fallbacks stay labelled:** flat illustration for legends, AI render only for what can't be
   photographed (visual truth code in `style/stylesheet.yaml`).

See `research/tools-survey.md` for the repos and APIs behind this.
