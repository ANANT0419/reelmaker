# Status and next steps (handoff, 9 Dec 2026)

Read this first in a new session, then `CLAUDE.md`, `docs/07-pipeline.md`, `docs/09-research-method.md`.

## Owner
- Uses the Studio dashboard **on a laptop only** (never a phone).
- Makes YouTube uploads public by hand in YouTube Studio (API uploads stay private until Google's audit).
- Wants 5–7 Shorts a day eventually, posted when ready, spaced out (no bursts). Quality first.
- Instagram: later, on a separate account.

## Where things are
| | |
|---|---|
| Posted (YouTube, public) | 0002 Kailasa, 0003 Iron Pillar, 0004 Rani ki Vav |
| Ready (fact-checked, reviewed; previews on the `previews` branch) | 0005 mammoths, 0006 fax 1843, 0007 Civil War pension, 0008 Keiunkan, 0009 guillotine 1977, 0010 dodo/Taj, 0011 samurai |

- Studio is hosted from the separate public repo `ANANT0419/reelmaker-studio` (a copy of `studio/index.html`). **After changing `studio/index.html`, copy it there too**, or the owner won't see the change.
- Review builds: push episodes to a `render/<name>` branch with `review/request.txt`; sheets land in `review/<id>/` on that branch and only the episodes that run built are copied to `main` (copying every folder once overwrote fresh sheets with stale ones); a 720p preview video goes to the `previews` branch (one commit, overwritten) for the Studio's **Watch preview** button.
- Photos: Wikimedia Commons first; Unsplash only as fallback (owner: use sparingly). Flickr needs a paid Pro account, Pexels has paused new keys: both unset.
- Secrets on the repo: `UNSPLASH_ACCESS_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`; variable `WIKIMEDIA_CONTACT`.

## Next (in this order)
1. **Render once: done (Dec 9).** The review build keeps the full-quality `upload.mp4` as release asset `master-<id>` with a fingerprint (episode YAML + tracked files in `reelmaker/` and `style/`), via `reelmaker/master.py`. `produce.py --upload` downloads it when the fingerprint matches and renders only if something changed (any code edit changes the fingerprint, so masters made before it re-render once). Reels reviewed before this change have no master and render once at posting.
2. **Actions minutes: decided (Dec 9): split, Mac part paused.** Review builds can go to the owner's M1 MacBook Air (self-hosted runner `anants-macbook-air`, label `reelmaker-mac`, installed in `~/actions-runner` as a login service; Python from `~/.reelmaker/venv`; `docs/11-mac-runner.md`). Posting stays on GitHub and skips the render toolchain when the master matches. **Blocked on ffmpeg:** the Mac runs macOS 14, where Homebrew has no ready-made ffmpeg and its source build fails (x265 vs. Apple's build tools 16.2, already the newest for Sonoma); HyperFrames also needs `ffprobe`, so PyPI's imageio-ffmpeg is not enough. `REVIEW_RUNNER` is therefore **unset** (reviews run on GitHub). The owner stays on Sonoma (storage, speed) and won't pay GitHub. To finish: the owner runs the conda-forge command in `docs/11-mac-runner.md` (Claude sessions are blocked from downloading it); then set `REVIEW_RUNNER=reelmaker-mac` and rebuild `render/mac-test` (0006). Until Dec 9 no `master-<id>` release existed (the `render/batch*` branches predated master.py): cut review branches from current `main`.
3. **More scripts** for 5–7 a day: leads in `python -m reelmaker.dots`; method in `docs/09-research-method.md` (two sources per hook number, score ≥ 12, `checks:` ticked before `status: ready`).
4. Known rough edge: the satellite `map_zoom` breaks near the date line / high Arctic (0005 used a photo instead).
