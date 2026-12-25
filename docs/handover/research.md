# Handover: Research & scripts chat (final, 25 Dec 2026)

Chat: "Research & scripts" (session_01JivD56MrG6GMb3vTWgwFwh), 11-25 Dec 2026. Written for the move to a Claude Project.
**State: idle. All new research is stopped (owner, Dec 22) until the owner says so. Nothing is half-built.**

## 1. Role
Turn a title the owner has picked into a finished, fact-checked episode:
research → claims → script → photos → build → check every frame → `ready` on main. Uploading is automatic after that.
- Not this chat's job: choosing topics (trend chat shortlists, owner picks), render code (editing chat), posting, stats.
- Never: change render code, commit third-party videos, put credentials in the repo, attach the owner's computer.
- Updates to the owner: short, plain, decisions marked **NEEDS OWNER**.

## 2. Process now
1. The GitHub competitor tracker writes `status/competitors.md`; the trend chat turns it into `status/shortlist.md`.
2. The owner picks 2-4 by number. Only those get researched. **No batches** (`research_new_batches: false`).
3. Aim to post the same or next day, as a special (`special: true`, `special_at`).
4. Competitor Shorts give the TOPIC only. Own research, script, structure, title and visuals. Don't retell their video.
5. English, for a US/English viewer first.

## 3. Method and rules
Full versions: `docs/09-research-method.md` (research), `docs/15-growth.md` §11 (script and titles),
`docs/20-breakout.md` §4 (checklist), `docs/19-editing.md` (visual rule), `docs/07-pipeline.md` (builds), `docs/24-attention-science.md`.

**Claims.** Every narrated line lists claim ids. Each claim has one status and its sources (URLs):
| Status | Use for | On screen |
|---|---|---|
| `fact` | sources agree | none |
| `estimate` | counts, computed or rounded figures; say "about" | stamp |
| `tradition` | legend, folk history, popular stories | TRADITION stamp |
| `contested` | scholars disagree | CONTESTED? stamp |
- Two independent sources for any number that carries the hook. Read the page, not the search snippet. Listicles are leads only.
- If a popular claim has no good source, drop it or label it. Examples: "British cut a Hampi pillar open" (0091, tradition);
  "1870 first mention of cookies for Santa" (0090, dropped); Saraswati = Ghaggar-Hakra (0092, contested).
- `checks:` stays an empty list; put what was read, and what was left out, in the comment beside it.

**Script.**
- First line ≤ 9 words: a flat, impossible-sounding fact about what is on screen. Date goes in line 2.
- One hard fact, visible in frame 1. Gloss every unfamiliar name in ≤ 3 words. The hook must land for someone who knows nothing about India.
- Then evidence, a re-hook around the middle, a twist, and a question people can answer.
- Length: recent specials 27-35 s. The owner's Dec 12 rule says 35-50 s (40-60 s for stories). See NEEDS OWNER 3.
- Voice `am_michael`, speed 1.16 (photo reels), 1.12 (map reels). Numbers written as words in `say`.

**Title.** The same fact in ≤ 8 words, active physical verb. Statement titles (the question/statement test was never run; see §6).
Avoid "tells the story", "is carved on", "vanished", "connection".

**Breakout rules** (docs/20): a question people already have, a concrete visible answer, frame 0 works as a poster, and a double-down:
if a reel hits 5x the usual views, 2-3 follow-ups on the same place, person or format within 48 h (`python -m reelmaker.doubledown list`).

**Visuals.** One visual per sentence. Real photo first, else a stand-in tagged `ILLUSTRATIVE`, else an animated scene.
Look at every contact sheet and every frame of `review/<id>/sheet.jpg`. Never trust a file name.

## 4. Build recipe (what actually works)
1. Write `episodes/NNNN-slug.yaml`, `status: draft`. Next id = **0093**. Copy 0092 (photo reel) or 0087 (map reel) as the pattern.
2. Time it: `scripts/get-models.sh` once, then `python -m reelmaker.narrate episodes/<file>.yaml` prints the length.
3. Commit to main, cut `render/trend-<slug>`, put the full episode name in `review/request.txt` (plus `# builder: github` to force the cloud), push.
   Any `photos_wanted` key missing from `photos` makes that run a **scout** only: pick from `review/<id>/photos/`, fill `photos:`, push again to build.
4. Check the sheet. Fix and push again until clean.
5. Set `status: ready`. Check that the fingerprint matches the master:
   `python3 -c "from pathlib import Path; from reelmaker.master import fingerprint; print(fingerprint(Path('episodes/X.yaml')))"`
   against `gh api repos/ANANT0419/reelmaker/releases/tags/master-<id> --jq .body`.
6. Copy the episode file to main and push **without** `[skip ci]`; that push starts the upload. Confirm `episodes/uploads/<id>.json` has the right `publish_at`.

## 5. Episodes (checked against upload records, 25 Dec 06:10Z)
| Episodes | What | Made by | Status |
|---|---|---|---|
| 0001 | Kailasa, first prototype | setup chat | never uploaded; 0002 replaced it |
| 0002-0055 | first reels, temples 1-6, Ramayana, Vaikuntha, solstice | lead, ticks, trend chat | all posted (0006, 0007 by hand) |
| 0056-0060 | Batch 7: Kedarnath, Sabarimala, TN emblem, Mahabodhi, Karni Mata | **this chat** | all posted |
| 0061 | Bicycle carving | **this chat** | **dropped**, scripted (see §6) |
| 0062-0063 | Longest night: Yalda, Gaocheng | **this chat** | posted Dec 21 |
| 0064-0067 | Christmas: Bom Jesus/Taj, Santa the bishop, Kerala 52 AD, Nativity door | **this chat** | 0064-0066 posted; 0067 queued Dec 25 16:00 IST |
| 0068-0071 | New Year: March start, India's New Years, Akitu, skipped days | **this chat** | queued Dec 30 10:30, 16:00; Dec 31 10:30, 16:00 IST |
| 0072-0079 | Batch 9: Roman concrete, Antikythera, Liberty's arm, Eiffel, Cleopatra, T. rex, Terracotta Army, Vikings | **this chat** | posted Dec 21-23 |
| 0080 | Melt all the ice (first map reel) | editing chat | posted Dec 23 |
| 0081-0084 | Christmas map reels: Christmas Island, Santa's Finland, Santhome, Kerala coast | **this chat** | 0081-0083 posted; 0084 queued Dec 25 21:30 IST |
| 0085-0088 | New Year map reels: Kiritimati, Sydney Opera, Big Ben, Liberty | **this chat** | queued: 0088 Dec 30 21:30, 0085 Dec 31 06:00, 0086 Dec 31 21:30, 0087 Jan 1 06:00 IST |
| 0089-0092 | Owner's picks: Thai kings Rama, Santa's cookies, Hampi pillars, lost river | **this chat** | 0089, 0090 posted; 0091 Dec 26 10:30, 0092 Dec 26 16:00 IST |

- Built but not queued: none. Scripted but not built: none, except the dropped 0061.
- **There was no "batch 8".** Its rules (docs/15 §11) were approved, but the batch was overtaken; the rules were used from batch 9 on.
- After Dec 23 there are no regular reels. Dec 27-29 is empty, and nothing is scheduled after Jan 1.

## 6. Half-done or parked
- **0061 bicycle carving:** fully scripted, photos picked except the one that matters. No free photo of the carving exists on Commons, Openverse or Unsplash.
  It can be revived if the owner has or gets a usable photo. The fuller version from `render/temples7` is now on main.
- **Title test (question vs statement):** planned for batch 8, never run. `reelmaker/titletest.py` exists.
- **Unpicked ideas:** `status/shortlist.md` 3 (Africa splitting), 4 (zero's journey), 7 (Draupadi's vow); `docs/23-next-directions.md` §5
  (7 ranked genres); reserve: "Napoleon wasn't short". None is researched to script level.

## 7. Files
| Path | What |
|---|---|
| `episodes/NNNN-*.yaml` | scripts, claims, photo picks (0056-0092 except 0080 are this chat's) |
| `episodes/uploads/<id>.json` | upload records, written by the pipeline: read only |
| `docs/14-continuous.md` | the ledger (batches, stages, weak spots). Shared with ticks and trend chat |
| `docs/09-research-method.md`, `docs/23-next-directions.md`, `docs/24-attention-science.md` | method, idea bank, attention research |
| `status/reports/research.md` | this chat's dated log, newest first |
| `research/anchors.yaml`, `research/calendar.yaml`, `research/leads-temples.md` | dated facts, calendar pegs (trend chat keeps it), temple leads |
| `reelmaker/scout.py`, `photos.py`, `commons.py`, `sources.py` | photo search and fetching (module code: use, don't change here) |
| `reelmaker/dots.py`, `doubledown.py`, `titletest.py` | find "X is older than Y" pairs, list breakouts, title test |
| `docs/handover/research-tools/` | small helpers saved from this chat's scratch space: `elevation.py` (NOAA height at a point), `map_episode.py` (writes a map-reel YAML), `map-stills.sh` (quick stills of a map reel), `wikitext.sh` (Wikipedia wikitext) |

## 8. Branches this chat created
Every episode on them is identical to main (compared 25 Dec). Master videos are not on branches: they sit in the GitHub release `master-<id>` until a reel is posted
on every platform, then `reelmaker/cleanup.py` deletes them (owner, Dec 9). All queued reels still have theirs; a posted reel can be rebuilt from its YAML.
None was merged as a branch; finished files were copied to main. All are **safe to delete once the owner agrees**. None was deleted.
| Branch | Holds |
|---|---|
| `render/temples7` | 0056-0061 (also has editing-chat commits; all of that code is on main) |
| `render/trend-longest-night` | 0062-0063 |
| `render/trend-christmas` | 0064-0067 |
| `render/trend-newyear` | 0068-0071 |
| `render/batch9` | 0072-0079 |
| `render/holiday-map-1`, `-2`, `-3`, `-4` | 0081-0082, 0083-0084, 0085-0086, 0087-0088 |
| `render/trend-picks`, `-2`, `-3`, `-4` | 0089, 0090, 0091, 0092 |

If in doubt, keep them until 0087 has posted (Jan 1). Other `render/*` and `claude/*` branches belong to other chats; ask them first.

## 9. NEEDS OWNER
1. **Views have dropped a lot. Look at this before making more reels.** Median views per public reel, stats of 25 Dec 02:24Z, only reels at least 36 h old:
   | Reels | Median | Best |
   |---|---|---|
   | 0002-0017 | 1,024 | 1,719 |
   | 0023-0037 | 650 | 2,366 |
   | 0038-0049 | 610 | 2,485 |
   | 0050-0055 | 219 | 730 |
   | 0056-0063 | 143 | 424 |
   | 0072-0080 | 44 | 186 |

   Newer reels have had less time, but earlier ones got most of their views in the first day (0034 had 1,253 at 24 h). The cause is **not known**: it could be
   how YouTube is distributing the channel, the number of uploads, the topics or the style. New topics and shorter statement reels did not fix it. A growth question, not a script one.
2. **When does research restart,** and do the daily picks go on? Until then: no posts Dec 27-29 or after Jan 1, and no low-queue warning (`buffer_min` is 0, owner Dec 22).
3. **Which length rule holds?** Dec 12: 35-50 s. The picks brief of Dec 22: 27-35 s.
4. **OK to delete the 13 branches above?**
5. Optional: a photo of the Woraiyur bicycle carving would revive 0061.

Settled, though older notes still say NEEDS OWNER: the Christmas upgrade to map style (owner kept them as built and added 0081-0088), batch 9 titles, genre choice.

## 10. Lessons
- **`[skip ci]`** stops every workflow on that push. Never use it on a commit that marks an episode ready (no upload) or on a push meant to build. Fine for report-only commits.
- **Headlines over about 16 characters** wrap onto the photo card or the comment line. Stay at 16 or fewer.
- **Stamps follow claims.** A shot that lists a contested claim gets the stamp, even if its line is a plain fact. List only the claims that line uses.
  Put stamps below the caption: `stamp: {kind: tradition, x: 0.5, y: 0.9}`.
- **Licences:** a photo being on Commons is not enough. GODL-India (most ASI photos) is not on our allowed list and fails the build.
- **Small photos** (under ~1,000 px) go in as prints (`print: true`, `print_h: 680` or `800`), never full screen.
- **Wikimedia blocks this cloud often (429).** Let the GitHub scout find and fetch photos; for text use `index.php?title=X&action=raw`, wait, and retry.
- **One branch per reel or pair.** A new push cancels the running build on the same branch.
- **Pushing main:** the bots push often, so fetch, rebase and retry. A rejected first push is normal.
- **Map reels** (`format: map`): only for sea-level or geography stories. `head` needs two items; keep ≥ 2.5° of box around every view; no views under ~40 km wide;
  check heights with `elevation.py`, because the data includes buildings and false peaks (Kiritimati shows a false 228 m).
- **Uploaded reels can't be swapped.** There is no replace step for a scheduled YouTube video, so get it right before `ready`.
- **Take times from the clock** (`date -u`), not from memory, when writing dated reports.

## 11. How a fresh chat continues
1. Read this file, then `docs/10-status.md`, the latest lines of `status/reports/research.md`, and `docs/22-lead-handover.md` ("Update Dec 22").
2. Check that research is allowed again: ask the owner or lead, and look at `status/shortlist.md` for picked numbers. If nothing is picked, stop there. Raise NEEDS OWNER 1 first.
3. For each picked title: research and write `episodes/0093-<slug>.yaml` using §3, then follow §4 through to a confirmed `publish_at`.
