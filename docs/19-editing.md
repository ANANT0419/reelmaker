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
| 1 | **Camera beats inside each photo.** On caption-page starts (>= 1.25 s apart, gaps filled at 2.4 s) the camera re-frames: wide → detail → medium → next detail, a 0.5 s `expo.inOut` move, then a slow drift towards the next framing. Focus points from the episode (`focus:`) or found automatically (edge-energy grid). Zoom capped by the photo's real resolution. Replaces the uniform push, the jump-zoom and the shake. | high | done | **built** (`edit.py`, `camera_v2`) |
| 2 | **Callouts**: `callout: {at: WORD, x, y, label}`. The camera centres the point; a ring pops and pulses, an arrow draws on, an italic label lands on the word. The edit does the pointing, like their ring + "Chili ↘". | high | done | **built** |
| 3 | **Magnifier inset**: `inset: {at: WORD, x, y, zoom, label}`. Camera pulls wide, a round lens shows the detail: one photo, two views at once. | high | done | **built** (not yet in a sample) |
| 4 | **Transitions + SFX from one plan**: dip / whip left / zoom-through / whip right in turn (photo layer only, blurred, scaled so no edge shows; text stays put). `score.py` reads the same plan: whoosh on whips, soft swish on re-frames, pop on callouts. Hits become an eased punch-in instead of a shake. | medium | done | **built** |
| 5 | **Loop ending**: the last 0.45 s fades to the hook's first framing, so a replay is seamless (all 4 of theirs do this). | medium | done | **built** (`loop: false` to switch off) |
| 6 | **Comparison cards**: blueprint card, big yellow count-up, two shapes to scale (tower vs Qutub Minar vs a person; temple footprint vs a football pitch), a filling gauge. New pieces in `pieces.py`. | high | medium | next |
| 7 | **Sentence captions** (one line, small, static) instead of 2-3-word pops. Calmer, which suits a relaxed narrator, and it frees the screen for the visuals. | medium | low | **built**, owner OK Dec 11 (`captions: words` keeps the old pops) |
| 8 | **Prop hooks**: a cut-out object on the photo or map that is "wrong on purpose" and gets swept away by the real subject ("not this chili"). Needs per-episode ideas + a cut-out (rembg, free, CPU). | high | medium | idea; the batch chats write them into scripts |
| 9 | **Music with a pulse**: a soft plucked layer over the pad, dropping out for a beat before the payoff. | medium | low | **built**, owner OK Dec 11 (96 BPM pluck on the pad's chords, -27 dB, drops one beat before booms and the closing question; `music: pad` switches it off) |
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

## Samples to compare
`render/editing-v2` (test builds: no masters, no previews, nothing on main): **0053 Lepakshi** (with a callout on
the gap under the pillar) and **0047 Stonehenge** (automatic focus only, no hand-placed marks). Old versions
of both are on the `previews` branch. Videos land on the owner's Mac as `~/Desktop/reelmaker/0053-lepakshi-editv2.mp4`
and `0047-stonehenge-editv2.mp4`, and as the run's artifact.

## Merging (owner OK Dec 11)
`edit: v2` becomes the default for every new build once merged; `edit: v1` in an episode keeps the old look.
Masters already made are not re-rendered (their fingerprint is the episode's video fields), so ready reels post
as they are.
