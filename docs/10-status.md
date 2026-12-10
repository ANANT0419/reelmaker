# Status and next steps (handoff, 9 Dec 2026)

Read this first in a new session (chats are split by job: `docs/13-chats.md`), then `CLAUDE.md`, `docs/07-pipeline.md`, `docs/09-research-method.md`.

## Owner
- Uses the control room dashboard on a laptop (it also works on a phone).
- Wants the pipeline running 24/7, every day (`docs/14-continuous.md`). Uploads go public in fixed slots, 4 morning + 4 evening IST, 75 min apart, keeping 10–15 scheduled ahead (owner, Dec 10); the owner reviews after publishing. If YouTube keeps them private (unaudited API project), the upload log says so and the owner publishes by hand.
- Wants 5–7 Shorts a day eventually, posted when ready, spaced out (no bursts). Quality first.
- Instagram: later, on a separate account.

## Where things are
| | |
|---|---|
| Posted (YouTube, public) | 0002 Kailasa, 0003 Iron Pillar, 0004 Rani ki Vav |
| Ready (fact-checked, reviewed; previews on the `previews` branch) | 0005 mammoths, 0006 fax 1843, 0007 Civil War pension, 0008 Keiunkan, 0009 guillotine 1977, 0010 dodo/Taj, 0011 samurai |
| Approved by the owner Dec 9; posting as soon as ready (0013 posted; the rest follow one after another) | Temple/religion "connection" batch: 0012 Ajanta graffiti, 0013 Angkor vs Notre-Dame, 0014 Sanchi vs Colosseum, 0015 Brihadeeswarar vs Hastings, 0016 Nalanda vs Oxford, 0017 Abu Simbel moved. Owner reviews the videos in `~/Desktop/reelmaker/` on the Mac; then tick `checks:` and set `status: ready`. Weak photo spots: 0012 `cave10` (a panorama, not cave 10), 0017 `cutting`/`sanctuary` (modern photos; the "sun" shot shows the small Nefertari temple, not the Great Temple's sanctuary). |
| Ready Dec 9, uploading private (branch `render/temples2`; Claude checked every frame, owner reviews on YouTube) | Batch 2: 0018 Göbekli Tepe, 0019 Hagia Sophia, 0020 Ise rebuilt every 20 years, 0021 Lalibela (pairs with Kailasa), 0022 Konark chariot. Weak spots: 0020 `plots` (1953 b/w aerial, low-res) and `carpentry` (new 2013 shrine, no carpenters); 0022 is short (~20 s). |
| Continuous mode (Dec 9, owner) | Scheduled task "reelmaker pipeline tick" hourly keeps 10–20 scripts waiting and moves batches to ready: `docs/14-continuous.md`. |
| Scouting (tick Dec 10, 01:40Z) | Batch 3 `render/temples3`: 0023 Borobudur, 0024 Khajuraho, 0025 Hampi, 0026 Karnak, 0027 Ashoka lions, 0028 Mahabalipuram. Batch 4 `render/temples4`: 0029 Golden Temple langar, 0030 Ranakpur, 0031 Tōdai-ji, 0032 Shwedagon. Note: Britannica, UNESCO and worldhistory.org now refuse automated fetches; second sources come from other outlets (listed per claim). |

- **Control room (Dec 10)**: the new dashboard replaced the Studio (`studio/index.html`, live at anant0419.github.io/reelmaker-studio, `docs/08-studio.md`). The owner's key needs **Issues: Read** added for watchdog alerts. Test: `node studio/test/control-room.js`.
- The control room is hosted from the separate public repo `ANANT0419/reelmaker-studio` (a copy of `studio/index.html`). **After changing `studio/index.html`, bump `VERSION` and copy it there too**; the page shows a banner when the hosted copy is older.
- Review builds: push episodes to a `render/<name>` branch with `review/request.txt`; sheets land in `review/<id>/` on that branch and only the episodes that run built are copied to `main` (copying every folder once overwrote fresh sheets with stale ones); a 720p preview video goes to the `previews` branch (one commit, overwritten) for the Studio's **Watch preview** button.
- Photos: Wikimedia Commons first; Unsplash only as fallback (owner: use sparingly). Flickr needs a paid Pro account, Pexels has paused new keys: both unset.
- Secrets on the repo: `UNSPLASH_ACCESS_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`; variable `WIKIMEDIA_CONTACT`.

## Next (in this order)
1. **Render once: done (Dec 9).** The review build keeps the full-quality `upload.mp4` as release asset `master-<id>` with a fingerprint (episode YAML + tracked files in `reelmaker/` and `style/`), via `reelmaker/master.py`. `produce.py --upload` downloads it when the fingerprint matches and renders only if something changed (any code edit changes the fingerprint, so masters made before it re-render once). Reels reviewed before this change have no master and render once at posting.
2. **Actions minutes: done (Dec 9).** Review builds run on the owner's M1 MacBook Air (macOS 14 Sonoma, staying on it): self-hosted runner `anants-macbook-air`, label `reelmaker-mac`, in `~/actions-runner` as a login service; Python from `~/.reelmaker/venv`; ffmpeg + ffprobe from conda-forge in `~/.reelmaker/conda` (Homebrew can't provide ffmpeg on Sonoma); setup in `docs/11-mac-runner.md`. A review takes ~3 min there (10–25 on GitHub). `REVIEW_RUNNER=reelmaker-mac` is set; delete it to fall back to GitHub (e.g. Mac away for long). Posting stays on GitHub and, with a matching master, skips the render toolchain. Paying GitHub is not an option for the owner.
   - Masters exist for every ready reel (0005–0011), all built on the Mac Dec 9 and matching `main`'s fingerprints, so posting them is download + upload. Any change to render code (anything in `reelmaker/` except master/posting/upload/review/dots/score, or `style/`) makes them miss: re-run their reviews on the Mac (free) before they post.
   - Cut review branches from current `main` (`render/mac-test` is current; the old `render/batch*` branches predate master.py).
   - Dec 9 cleanup on the Mac: a failed Homebrew ffmpeg build was removed, and Homebrew's autoremove also took ~70 orphaned packages from an earlier source build (cmake, meson, ninja, pkgconf, bison, python@3.15, openssl@4, glib, gnupg, …). Nothing found that uses them; reinstall on request (they compile from source on Sonoma).
3. **More scripts** for 5–7 a day (owner, Dec 9: temple/religion "connection" reels do best; leads in `research/leads-temples.md`): leads in `python -m reelmaker.dots`; method in `docs/09-research-method.md` (two sources per hook number, score ≥ 12, `checks:` ticked before `status: ready`).
4. **Photo module upgrade (Dec 9, built):** `reelmaker/scout.py` + `reelmaker/sources.py` (see `docs/12-modules.md`, `research/tools-survey.md`). Masters no longer depend on code (fingerprint = the episode's video fields only, `reelmaker/master.py`); existing masters 0005-0017 were relabelled by the `masters` workflow, no re-render. The interrupted `render/remaster` branch is obsolete. Openverse API credentials were registered on the owner's email and verified; **the owner must add them as repo secrets `OPENVERSE_CLIENT_ID` / `OPENVERSE_CLIENT_SECRET`** (an automated permission check blocked Claude from setting secrets); anonymous Openverse works meanwhile, throttled. Smithsonian (api.data.gov) and Europeana keys: owner to sign up (automated sign-up was blocked).
5. Known rough edge: the satellite `map_zoom` breaks near the date line / high Arctic (0005 used a photo instead).
