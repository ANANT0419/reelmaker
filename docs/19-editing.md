# Editing: what we adopt (Dec 11, editing chat)

Owner's ask (Dec 11): editing at least at @LENSGRAPHER's level. "We don't have many pictures, and every shot
is the same small zoom plus a smooth jiggle."

Studied: 4 LENSGRAPHER Shorts, frame by frame (`research/editing/lensgrapher.md`), and 3 of our latest
reels (`research/editing/ours.md`). Tools: `research/editing/analyse.py` (cuts, motion, contact sheet) and
`events.py`.

## The finding in one paragraph
LENSGRAPHER **barely cuts** (0.4-0.9 hard cuts per 10 s; we do 1.9-2.4). By raw frame change our reels are
*busier* than theirs. Theirs feel dynamic because **each sentence gets its own visual, and every change is
caused by a word**: "THIS Chile" → the country fills red; "2,650 miles" → a counter runs and Chile lies across
the US; "it went south" → the red strip grows south. Ours move all the time, but the same way, for no reason:
one photo, one framing, a small push and a shake. So "more cuts" is not the fix. **Motivated moves are.**

## Gaps, side by side
| | LENSGRAPHER | Ours (0043, 0047, 0053) | Fix |
|---|---|---|---|
| Hard cuts / 10 s | 0.4-0.9 | 1.9-2.4 | keep ours; it's not the gap |
| New visual idea | every 2-3 s, tied to a word | every 4-7 s (one per photo) | camera beats inside each photo (#1) |
| One picture used for | a whole minute (map base + overlays) | one shot, one framing | 3-4 framings per photo (#1), inset (#3) |
| Directing the eye | ring pulse, arrow + label, highlight fill | none | callouts (#2) |
| Camera | continuous eased moves with purpose (map flights) | identical slow push + shake | eased re-frames + drift (#1), punch-in on hits |
| Transitions | 0.2 s dissolves, map flight, prop exit | hard cut + fade | dip / whip / zoom-through, in turn (#4) |
| Numbers | big yellow count-up + comparison graphic | counter ring (some reels) | comparison cards (#6) |
| Hook, first 1.5 s | visual pun prop on the map, moves before 1 s | still photo + caption | settle + first re-frame before 2 s; prop hooks (#8) |
| End | loops to the first frame | question card | loop fade (#5) |
| Captions | one sentence, small, static | 2-3 words, pop per word | try sentence captions (#7, needs owner) |
| Music | plucky bed with a pulse, drops before punchlines | soft ambient pad | pulse layer (#9, needs owner) |
| SFX | pop/whoosh on every entry | whoosh on cuts, hand-placed hits | SFX from the edit plan (#4) |

## Techniques, ranked by impact vs effort
All built on HyperFrames in `reelmaker/compose.py` + `reelmaker/edit.py`; transforms and opacity only, eased
or keyframed, 60 fps (CLAUDE.md render rules).

| # | Technique | Impact | Effort | Status |
|---|---|---|---|---|
| 1 | ~~**Camera beats inside each photo.**~~ (owner: no, Dec 11; opt-in `camera: v2`) On caption-page starts (>= 1.25 s apart, gaps filled at 2.4 s) the camera re-frames: wide → detail → medium → next detail, a 0.5 s `expo.inOut` move, then a slow drift towards the next framing. Focus points from the episode (`focus:`) or found automatically (edge-energy grid). Zoom capped by the photo's real resolution. Replaces the uniform push, the jump-zoom and the shake. | high | done | **built** (`edit.py`, `camera_v2`) |
| 2 | **Callouts**: `callout: {at: WORD, x, y, label}`. The camera centres the point; a ring pops and pulses, an arrow draws on, an italic label lands on the word. The edit does the pointing, like their ring + "Chili ↘". | high | done | **built** |
| 3 | **Magnifier inset**: `inset: {at: WORD, x, y, zoom, label}`. Camera pulls wide, a round lens shows the detail: one photo, two views at once. | high | done | **built** (not yet in a sample) |
| 4 | **Transitions + SFX from one plan**: dip / whip left / zoom-through / whip right in turn (photo layer only, blurred, scaled so no edge shows; text stays put). `score.py` reads the same plan: whoosh on whips, soft swish on re-frames, pop on callouts. Hits become an eased punch-in instead of a shake. | medium | done | **built** |
| 5 | **Loop ending**: the last 0.45 s fades to the hook's first framing, so a replay is seamless (all 4 of theirs do this). | medium | done | **built** (`loop: false` to switch off) |
| 6 | **Comparison cards**: blueprint card, big yellow count-up, two shapes to scale (tower vs Qutub Minar vs a person; temple footprint vs a football pitch), a filling gauge. New pieces in `pieces.py`. | high | medium | next |
| 7 | **Sentence captions** (one line, small, static) instead of 2-3-word pops. Calmer, which suits a relaxed narrator, and it frees the screen for the visuals. | medium | low | **NEEDS OWNER** (style change) |
| 8 | **Prop hooks**: a cut-out object on the photo or map that is "wrong on purpose" and gets swept away by the real subject ("not this chili"). Needs per-episode ideas + a cut-out (rembg, free, CPU). | high | medium | idea; the batch chats write them into scripts |
| 9 | **Music with a pulse**: a soft plucked layer over the pad, dropping out for a beat before the payoff. | medium | low | **NEEDS OWNER** (owner wants relaxed) |
| 10 | **Map as a base layer** for "where" beats: highlight the region, fly between places with one eased move (we already have `map_zoom` tiles). | medium | medium | next, with the maps code |
| 11 | **Line draw-ons** on photos and maps (pilgrim route, sun line at the solstice, river course). | medium | low | next |
| 12 | Peg-doll character acting out history | low for us | medium | skip (their brand, too jokey for our narrator) |

## More visual variety per photo (what the code does now, and what to ask for)
- 3-4 framings per photo (auto) + optional `focus:` points per photo in the episode for the best details:
  `focus: {pillar: [[0.45, 0.53], [0.3, 0.2]]}` (image fractions, x then y).
- A callout or inset turns a detail into its own beat.
- Pick photos with **detail at high resolution**: the zoom cap means a 1920 px photo can only punch ~1.2x; a
  4000 px one can go to 1.9x. The photo scout should prefer big originals.
- Same photo, different grade for "then vs now" (desaturate/sepia for history), like their parchment beats.

## More sources of visuals
- **Maps**: our satellite tiles (`maptiles.py`), plus Natural Earth outlines (public domain) for country and
  region shapes, highlights and comparisons.
- **Old maps and engravings**: Wikimedia Commons, David Rumsey Map Collection (CC BY-NC-SA, check per use),
  Library of Congress (mostly public domain), British Library Flickr (public domain).
- **Museum open access** (CC0): The Met, Smithsonian, Rijksmuseum, Cleveland Museum of Art, Art Institute of
  Chicago: sculptures, bronzes, manuscripts, often 4000+ px, ideal for punch-ins and insets.
- **Openverse / Europeana**: keys pending with the owner (docs/10-status.md).
- **Cut-out props**: rembg (MIT, CPU) on CC0 objects for prop hooks and stickers.
- **Drawn diagrams** (our own SVG): plans, sections, timelines, scale comparisons. The best "show, don't tell" device in both channels.

## THE RULE: a visual for every sentence (owner, Dec 11: default for every new reel)
The owner watched the zoom-camera samples and said no: more zooming is not the answer, **more and better
visuals are**. Example that set the bar: 0047 Stonehenge on `render/editing-v2` (5 photos + 4 animated
scenes in 28 s). For every new episode:

1. **Every sentence gets its own visual.** Split each shot's `say:` by sentence (long sentences by clause) and
   give each part a visual under `visuals:`. A visual stays until the next one starts, so 2-3 s each is normal.
2. **Pick the visual in this order:**
   1. **The real thing** (the place, the object, the document). Credible original photos first.
   2. **A tagged stand-in** when the real one can't be photographed or found: a real photo of the same
      *kind* of thing from somewhere else (bones from another dig, a similar carving, the same animal).
      Always `tag: "ILLUSTRATIVE · <what it really is>"`. Never pass a stand-in off as the real one.
   3. **An animated scene** when the sentence is a number, a place, a time span or a mechanism: maps,
      counters, plans, calendars, comparisons. These should look rich, not basic: layers drawing on,
      icons in the hundreds, real geometry, colour that follows the meaning.
3. **Each visual is caused by a word**: `at: WORD` starts it on the word that motivates it.
4. **Give each visual its own headline** when the beat changes (`top:` inside the visual).
5. **Find 2-3x more photos**: list one `photos_wanted:` entry per visual (say `ILLUSTRATIVE:` in `need:`
   for stand-ins), push to a `render/*` branch, pick from the scout's sheets. Sources beyond Commons: museum
   open access (Met, Smithsonian, Rijksmuseum, Art Institute of Chicago, Cleveland: CC0), old maps
   (Library of Congress, British Library), our own drawings.
6. **No zoom tricks**: the old slow push stays; the re-framing camera is off (`camera: v2` opts in, not
   recommended). Sentence captions and the music pulse are on by default.
7. The build prints `note: shot X has N sentences on one picture` when a photo shot breaks the rule.
8. **Story beats get their own visual** (owner, Dec 12, on 0060): in a legend or story, every beat (who, what they asked, the answer, the result) changes the picture. No picture holds across beats for more than ~2.5 s. If you lack images, use a second framing of a painting, a print of a related artwork, or a scene.
9. **No label over a face or the subject** (owner, Dec 12): headlines, tags and stamps sit in free space. When you show and name a legend image (an idol, a painting), show it **whole** (`print: true`, `print_h: 800` keeps it below the headline with room for a stamp under it) and put the label above or below it. Check every frame of the sheet for this.

**Approved example (owner, Dec 11: "yeah, it looks good")**: `templates/episodes/visual-per-sentence-example.yaml` (0047 Stonehenge: 7 photos incl. 2 tagged stand-ins, 4 scenes, split screen). Copy its shot patterns.

### `visuals:` syntax
```yaml
  - id: pigs
    say: "Archaeologists found tens of thousands of bones there, mostly pigs, killed at about nine months old."
    template: photo
    image: pig                        # fallback underneath
    top: {kicker: "DURRINGTON WALLS", head: "THE BONES", color: emph}
    visuals:
      - {image: bones, piece: bone_count, count: 10000, label: "BONES FOUND", pig_at: PIGS,
         tag: "ILLUSTRATIVE · ANIMAL BONES AT ANOTHER DIG"}
      - {at: KILLED, image: pigjaw, tag: "ILLUSTRATIVE · A PIG SKELETON, MUSEUM",
         top: {kicker: "KILLED AT ABOUT", head: "9 MONTHS OLD", color: subject}}
```
Keys: `at` (word; omit = shot start), `image`, `split: [top, bottom]` + `labels`, `piece` (any scene or
set-piece, its own keys alongside), `grade: firelight`, `tag`, `top`.

### Animated scenes (`reelmaker/scenes.py`) and when to use them
| Scene | For a sentence about | Keys |
|---|---|---|
| `solstice_plan` | how a monument is aligned (sun, stars) | `sunrise_at`, `sunset_at` |
| `site_map` | where things are and how far apart: any site | `pins: [{name, lat, lon, ring?, small?, at?}]`, `lines: [{kind: river\|route, label, pts: [[lat, lon], …]}]`, `distance` (auto from the first two pins), `place_at`, `style: land\|desert\|night` |
| `count_field` | "how many": icons pour in, a counter runs, a share recolours | `icon: bone\|coin\|person\|lamp\|brick\|pot\|rat`, `count`, `plus`, `label`, `highlight_at`, `highlight_label`, `highlight_color`, `share` (`bone_count` = the bones defaults) |
| `year_ring` | a span of months (born → slaughtered, monsoon → harvest, a festival season) | `from_month`/`to_month` (months from 1 Jan, 2.66 = 21 Mar), `from_label`/`from_sub`, `to_label`/`to_sub`, `unit`, `count`, `icon: pig\|lamp\|dot`, `born_at`, `end_at` |
| `firelight` (as `grade:`) | feasts, rituals, lamps, night | none |
| split screen (`split:`) | either/or, two places | `labels` |
| **then vs now** (`then_now: [old, new]`) | a real old photo against today: aged old photo, a wipe to today, rings on what changed, wipes back (loops). Breakout study: the format behind a 354K-view series | `labels: ["1900s", "TODAY"]`, `swap_at`, `back_at`, `marks: [{x, y, label, at}]` (screen fractions). Scout both photos from the same angle |
| **print** (automatic; `print_h`, `print_y`) | a photo under ~1,100 px tall is shown as a framed print over a blurred copy of itself instead of a blurry full-screen crop | `print: false` to force full screen, `print: true` to force the print |
| **marks** (`marks:` on an image visual) | "look closely": red rings (+ label) land on details of a photo, each on its word | `marks: [{x, y, label, at, r}]` (screen fractions; r = ring radius px). Pick x/y by looking at the scout sheet |
| **truth stamp** (`stamp:` on a shot or visual) | the claim's status, slammed in on a word: FACT, TRADITION, CONTESTED?, LEGEND, ≈ ESTIMATE | `stamp: tradition` or `{kind, at, text, x, y}`. **Automatic** on shots whose claims are tradition / contested / estimate (`stamps: off` in the episode to switch off, `stamp: off` on a shot) |
Plus the older set-pieces in `reelmaker/pieces.py` (timeline, bars, height, workers, …). When a sentence
needs a scene that doesn't exist, ask the editing chat (or write one in `scenes.py` to the same standard).

## ON HOLD (owner, Dec 12): revisit only if quality improves. Proposal: where an animated beat earns its place
**Do not use animated beats (`piece: legend`) in any reel.** The standard is the approved second versions of 0056 and 0060 (rules #8 and #9): real photos, paintings and tagged stand-ins, one per story beat. The legend code and samples are kept on branch `claude/legend-looks` and `render/editing-legendbeat`, not on main.
Owner, Dec 12: not a whole animated reel; at most a short animated part inside a normal photo-led reel.
Sample: `render/editing-legendbeat` (0060 with ~4 s of paper-cut animation on "she asked Yama … Yama refused").

**Use an animated beat only when all three hold:**
1. The sentence is a moment **no camera saw and no credible picture shows**: a legend's action (a plea, a refusal, a
   transformation), an event before photography (a storm toppling the old Bodhi tree, a tower being carved
   downward), or a hidden process (how a pillar hangs, how water fills a stepwell).
2. There is **no real photo, painting or tagged stand-in** that shows it. A real old painting beats animation
   (e.g. the c. 1800 Pahari Yama painting).
3. It **moves the story** (an action happens), not decoration.

**How much:** max **one** animated beat per reel, **≤ 4-5 s** (about 10 % of the runtime), one look across the
channel (paper-cut, unless the owner picks shadow puppet). It enters and leaves on words, like every visual.

**Never:**
- in the hook (frame 0 is the poster and must be a real photo) or the closing question;
- in place of a photo that exists, or for facts, numbers and places (those are maps, counters, rings);
- deities' faces or real people: figures are silhouettes only; a deity is shown through its real idol photo;
- without the LEGEND / TRADITION stamp when the beat is a legend;
- as a whole reel, or two story beats in a row.

**Where it fits in our usual reels (examples):** legend turns (Karni Mata asks Yama; why a god left a temple),
lost moments (a temple carved top-down, a storm in 1876, a river changing course), mechanisms (a hanging pillar,
a musical pillar's resonance) — when no diagram or photo already does the job.

## Map reels (`format: map`; owner said yes to the sample and to merging, Dec 20)

One continuous camera over real relief, no cuts: the sea drains (or rises) on a live counter while the camera flies
between places, tilts into true 3D, and our overlays name what appears. Built by `reelmaker/drain.py`;
`python -m reelmaker.produce EPISODE.yaml` routes `format: map` episodes there instead of HyperFrames (narration,
music and captions are unchanged). CPU, about 35 min for 40 s at 60 fps on 4 cores. Render map reels locally or
on the GitHub runner, not the Mac queue.

Data (public domain, fetched and cached in `work/data/` on first build): NOAA ETOPO1 relief for the whole box,
NASA Blue Marble imagery for land (GIBS), and inside each close-up box NOAA ETOPO 2022 15" relief and 360 px/deg
imagery (a coastline mask is taken from that imagery). If a close-up server is down, the build falls back to the base data.

```yaml
format: map
map:
  box: [-28, 40, 42, 118]            # south, north, west, east: everything the camera will see
  closeups: {palk: [8.0, 11.2, 78.2, 81.2]}   # sharper data where the camera goes close (a few degrees)
  counter: "SEA LEVEL {v} M"         # {v} = the live level, signed
  shots:                             # one entry per narrated shot id
    palk: {view: [9.4, 79.6, 360, 38, 14], level: -35, at: DRY,
           labels: [[RAMESWARAM, 9.29, 79.31, u], [SRI LANKA, 8.6, 80.3]],
           lines: [[[[9.19, 79.42], [9.1, 79.88]], WALK, DRY]],
           head: ["35 M DOWN", "WALK TO SRI LANKA"], head_at: WALK, walkers: DRY}
```

- `view`: [lat, lon, width of view in km, tilt in degrees (0 = straight down), relief]. relief is the vertical
  exaggeration of the 3D terrain (0 = flat; 10-20 for tilted close-ups; above ~20 the sea floor looks spiky).
- `level`: the sea level (m) this shot reaches, on the word `at` (negative drains, positive floods).
- `labels`: [name, lat, lon, side?]: side `u` = above the point, `r` = to its right.
- `lines`: [[points], label, word]: drawn on from that word; a 2-point line gets its label under the middle.
- `head` / `head_at`: the yellow headline and its subline, popping on that word.
- Icons: `plug: [lat, lon]` (pulled out with a whirlpool, for the hook), `rig: [lat, lon]` (oil rig),
  `walkers: WORD` (three people walk the first line from that word).
- Real footage opener: `clip: {url, start, until: WORD, focus_x, credit}` plays from the shot start until the word,
  cropped to portrait, then dissolves into the map (public-domain footage only, e.g. NASA; credit shown).
- Drowned landmark: a shot with `drown: {photo, fit: width, base, top, x, height_m, water_m, today, name}` cuts to a
  real photo (in `photos:`) and raises water from today's line (`base`) to the true height, scaled from the
  structure's known `height_m` (from `base` to `top`). `submerge: true` when it goes fully under (underwater view).
  Tagged ILLUSTRATIVE; the depth is an estimate claim. Every build writes `review/<id>/drown-<photo>.jpg`, a grid
  in photo fractions, to read `base`/`top`/`x` off exactly. Example: episodes/0080-melt-all-ice.yaml.
- No counter / other counters (journey reels): `counter: null` hides it; a shot `count: 1911` (with `count_at: WORD`)
  makes the counter show that number instead of the sea level, eased from the previous shot's count
  (`counter: "YEAR {v}"`, `counter_plain: true` for years without a thousands comma). Shots without `level` keep
  the sea where it is.
- Journey: `route: {pts: [[lat, lon], ...], at: WORD, dur: s, icon: plane|ship|walker|dot, arc: km, follow: 0-1,
  dashed: true, color: "#FFD23F", stops: [[NAME, lat, lon, r|l?], ...], label: "1,300 KM"}` draws the line on from
  the word with the icon at its head (planes turn with the path), pops each stop as the line reaches it, and
  `follow` lets the camera track the head. Lines over sea need points over sea (add waypoints round coasts).
- Checks before a build: `python -m reelmaker.drain EP.yaml --still 3 10 20` writes PNG stills to `out/`.
  Keep labels clear of the counter and headline (top 420 px) and the caption (y 1400-1600).
- Facts as always: every number on screen is a claim with a source; the depths come from the data itself (cite NOAA).

## Handover for the next editing chat (Dec 22)

Read this first, then `status/reports/editing.md` (newest first) and `research/editing/refs/` (owner's references).

**Where things stand**
- Live standard (on main): photo reels with a visual for every sentence (THE RULE above), sentence captions, music
  pulse, truth stamps, then/now, scenes (scenes.py). Animated legend beats: ON HOLD.
- Map reels (`format: map`, reelmaker/drain.py, section "Map reels" above): relief + NASA imagery, sea counter,
  3D tilt, icons, `clip:` NASA footage opener, `drown:` real photo with water at true scale (+ underwater),
  `route:` journeys, other counters. **0080 Melt all the ice** is mastered and queued (owner: "Its good, post").
  Renders on the GitHub runner (~1 min per second of video), never the Mac queue.
- **Owner's new bar (Dec 22): Zack D. Films** ("we need to reach the same level, that should be our minimum"):
  full 3D, a new moving shot every 2-4 words, characters acting a mini story with a twist, numbers inside the
  scene, tiny centred captions, bright clean colour. Notes: research/editing/refs/zackd/.
- Blender study (branch `claude/blender-test`, research/editing/blender/README.md): a 12 s prop-only scene
  (Roman concrete heals itself) works but is clearly below Zack. Cloud CPU: 7 s/frame at 540x960 (21 h per 45 s
  reel at 1080p60). Owner chose **the Mac**: Blender 5.3.1 is installed there; `blender-mac-test.yml` renders
  on pushes to `blender/**` branches via the self-hosted runner (label reelmaker-mac). Mac timing: see the
  report line of Dec 22.
- Characters: MakeHuman MPFB2 (CC0) works headless: `character.py` builds a rigged, skinned, dressed human
  (assets: MPFB extension from extensions.blender.org + makehuman_system_assets_cc0.zip). Rigs accept Mixamo/CMU
  motion; Mixamo needs the owner's Adobe login on the Mac; CMU's site was down. Without mocap: pose-to-pose
  keyframes (Zack's shots are ~1 s each).

**Next (owner-approved direction)**: one ~15 s test at Zack's level, rendered on the Mac: "If the sea dropped
35 m, you could walk to Sri Lanka" (facts in research/editing/maps/9910-drain-india.yaml: Adam's Bridge, Ice Age):
a man at Rameswaram, the sea drains, he walks onto the seabed, "48 KM" in the scene, Sri Lanka on the horizon,
twist: 21,000 years ago it really was dry. Build the .blend in the cloud (Blender 5.3.1 Linux, MPFB), keep
render-time downloads to CC0 data, render on the Mac, finish with finish.py (captions + narration).

**Rules that bite**: no `request_computer_folder`; Claude must not download and run software on the Mac (the
owner installs tools); candidates are `# test` builds, never over a master; nothing into the live pipeline
without the owner's yes; don't commit third-party videos; facts sourced (fact/estimate/contested) for every
number on screen; usage is tight: keep chats short, report in status/reports/editing.md with NEEDS OWNER.

## Samples to compare
`render/editing-v2` (test builds: no masters, no previews, nothing on main): **0053 Lepakshi** (with a callout on
the gap under the pillar) and **0047 Stonehenge** (automatic focus only, no hand-placed marks). Old versions
of both are on the `previews` branch. Videos land on the owner's Mac as `~/Desktop/reelmaker/0053-lepakshi-editv2.mp4`
and `0047-stonehenge-editv2.mp4`, and as the run's artifact.

## Merging (**NEEDS OWNER**)
`edit: v2` becomes the default for every new build once merged; `edit: v1` in an episode keeps the old look.
Masters already made are not re-rendered (their fingerprint is the episode's video fields), so ready reels post
as they are.
