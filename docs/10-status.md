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
| Ready (fact-checked, reviewed) | 0006 fax 1843, 0007 Civil War pension, 0009 guillotine 1977, 0010 dodo/Taj |
| Rebuilding after review fixes | 0005 mammoths (map → photo), 0008 Keiunkan (labels), 0011 samurai (label, shot) |

- Studio is hosted from the separate public repo `ANANT0419/reelmaker-studio` (a copy of `studio/index.html`). **After changing `studio/index.html`, copy it there too**, or the owner won't see the change.
- Review builds: push episodes to a `render/<name>` branch with `review/request.txt`; sheets land in `review/<id>/` on that branch and are copied to `main`; a 720p preview video goes to the `previews` branch (one commit, overwritten) for the Studio's **Watch preview** button.
- Photos: Wikimedia Commons first; Unsplash only as fallback (owner: use sparingly). Flickr needs a paid Pro account, Pexels has paused new keys: both unset.
- Secrets on the repo: `UNSPLASH_ACCESS_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`; variable `WIKIMEDIA_CONTACT`.

## Next (in this order)
1. **Render once, post that file.** Today a reel is rendered for review (~11 min) and rendered *again* when posted (~10–40 min). Instead: the review build uploads the full-quality `upload.mp4` as a release asset (tag `master-<id>`) with a fingerprint (hash of the episode YAML + `reelmaker/` + `style/`); `produce.py --upload` downloads it if the fingerprint matches and only re-renders if something changed. Same file the owner watched, about half the Actions minutes.
2. **Actions minutes.** The repo is private; the Free plan includes 2,000 min/month. Owner is deciding between: staying private + paying overage (a few dollars a month at 5–7 reels/day once step 1 is done), GitHub Pro, or a self-hosted runner on the laptop.
3. **More scripts** for 5–7 a day: leads in `python -m reelmaker.dots`; method in `docs/09-research-method.md` (two sources per hook number, score ≥ 12, `checks:` ticked before `status: ready`).
4. Known rough edge: the satellite `map_zoom` breaks near the date line / high Arctic (0005 used a photo instead).
