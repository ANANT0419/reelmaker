# LENSGRAPHER Shorts: edit study (Dec 11)

Owner's ask: study the *editing* of @LENSGRAPHER Shorts. YouTube blocks downloads from cloud sessions,
so the owner put 4 recent Shorts (720p, 30 fps) in Drive ("reels to watch"). They were studied in scratch
and are not committed. Frames every 0.5 s (full sheets), 0.1 s strips around every transition, cut and
motion measures (`analyse.py`, `events.py`), loudness and a spectrogram.

| Short | Length | Hard cuts | Cuts / 10 s | Longest shot | Loudness |
|---|---|---|---|---|---|
| Why Uzbekistan is the most unlucky country | 72.4 s | 3 | 0.4 | 31.8 s | n/m |
| The snowiest country isn't where you think | 64.6 s | 6 | 0.9 | 22.3 s | -14.4 LUFS |
| The country smaller than Central Park (Monaco) | 72.0 s | 4 | 0.6 | 22.1 s | n/m |
| Why Chile is so long and narrow | 73.0 s | 4 | 0.5 | 40.5 s | -13.9 LUFS |

**The surprise: they barely cut.** 0.4-0.9 hard cuts per 10 s against our 1.9-2.4. By raw frame change
our reels are *busier* (8-11 visual events per 10 s vs their 3-5), because our captions pop on every
word and our photos zoom and jiggle all the time. Their reels feel more dynamic for a different reason:
**every sentence gets its own visual idea, and the visual changes *because of what is said*.**

## 1. The grammar (all four use the same kit)

### Base layers (3, one per kind of claim)
| Layer | Used for | How it moves |
|---|---|---|
| **Satellite relief map** (dark sea, lit relief) | where, how big, what's next to what | continuous camera: pan + zoom that *flies* between places (Canada → Greenland → Europe → Asia → Japan in ~1.5 s, snowiest 12.6-14.4 s) |
| **Blueprint-blue card** (fine grid, vignette) | numbers and comparisons | static camera; elements pop in |
| **Vintage parchment map** (ships, compass rose) | history ("1818 · INDEPENDENCE", "1861 · NEAR BANKRUPTCY") | slow drift, warm grade shift (chile 27 s) |

### Elements on top (the actual "editing")
- **Country highlight**: the territory fills red with a soft edge (orange/blue for neighbours); it *grows* to show history (Chile expanding south 44-50 s, taking Bolivia's coast 51-57 s).
- **Pill label** top centre: small rounded tag, colour-coded (red = the subject, blue = context, yellow = money, green = good news), e.g. "REPUBLIC OF CHILE", "STEP 2 · WARM SEA OF JAPAN MOISTURE". Changes every beat. It replaces a kicker.
- **Big yellow number** under the pill, **counting up or down** fast (2,059 → 4,270 KM over ~1.5 s, ease-out; 50% → 0% income tax; 2,812 → 5,000 sailors).
- **Comparison graphics**: USA outline with Chile laid across it ("CHILE LAID SIDEWAYS"); Central Park card with "ALL OF MONACO" dropping in; a road 90 km wide with a car driving across; a snow gauge filling to 11.82 m "as tall as a 4-storey building"; 1-in-3 millionaire pawns.
- **Sticker props**: photo cut-outs with a white outline and drop shadow (chili, nesting doll, poker chip, yacht, F1 car, warship). They **slide, pop and bob**, never sit still.
- **A peg-doll character** with speech bubbles ("Beach day! Kazakhstan!", "Dude, where is my ocean?!", "BONK!") acts out the history. That's comedy, not information.
- **Marks**: red X stamps on blocked routes, "WRONG." stamp, focus ring pulses on a place (a white circle expands and fades), hand-drawn arrow with an italic label ("Chili ↘").
- **Lines that draw on**: winds from Siberia, a latitude line sweeping across three continents while the camera pans.

### Text
- Captions: **one full sentence**, sentence case, small white with a dark shadow, at ~73% height. No word-by-word pop.
- Headline: the pill plus the yellow number/word. Changes with the beat, not with words.

## 2. Timing table: Chile (0-40 s, from the 0.5 s sheet)

| t (s) | Visual state | How it arrives | Narration |
|---|---|---|---|
| 0.0 | chili pepper sticker lying on Chile's coast, italic "Chili" + arrow | (first frame) | Let's talk about Chile. |
| 2.5 | chili slides off left with blur, focus ring pulses, Chile fills red, pill "REPUBLIC OF CHILE" | prop exit + ring + fill, ~0.6 s | No, not this chili… THIS Chile. |
| 4.5 | slow push down the country | continuous | Why on Earth is it built like a noodle? |
| 7.0 | blueprint card, US outline, counter 730 → 4,270 KM | 0.2 s dissolve, counter runs ~1.5 s | From top to bottom… |
| 8.5 | red bar "CHILE LAID SIDEWAYS" grows across the US | wipe left→right | …2,650 miles long. NYC to San Francisco. |
| 12.5 | road diagram, counter 31 → 90 KM | pop | at its skinniest spot… |
| 17.0 | car drives across the road, green pill "~56 MIN DRIVE" | move + pop | You can drive across it before your playlist ends. |
| 20.5 | vintage map, tiny red strip, "1818 · INDEPENDENCE" | 0.2 s dissolve | How did geography mess up? |
| 22.5 | peg doll appears on the strip | pop with overshoot | After breaking from Spain… |
| 27.0 | warm grade pulse, strip widens | colour + scale | Then it woke up & chose violence. |
| 30.0 | blue card, pawn and Andes sticker, bubble "Let's march EAST!" | dissolve | Alright boys, time to expand! |
| 33.5 | pawn bumps into mountains, "BONK!" | move + hit | Uh… |
| 35.0 | yellow arrow south, "Never mind. SOUTH!" | arrow draws on | Never mind. Let's go south. |
| 37.5 | satellite map, white line traces the Andes, "4,300 MI WALL" | dissolve + line draw | To the east stood the Andes… |

**A new visual idea every 2-3 s, and one micro-move (counter, ring, prop, line) every ~1 s.** Every
change is motivated by a word in the narration.

## 3. Transitions (0.1 s strips)
- **0.15-0.25 s cross-dissolve** between base layers (map → card → parchment). No whip pans, no glitch, no light leaks.
- **Map flight**: one continuous eased pan-zoom across the globe *is* the transition between places (snowiest 12.6-14.4 s).
- **Prop exit** reveals the real subject (chili slides away → country fills; doll opens → smaller doll → country).
- **Loop**: every short ends on its opening frame (chili 72.5 s, poker chip 69.5 s, Europe map 64 s), so a replay looks seamless.

## 4. Hook (first 1.5 s)
A **visual pun** that is wrong on purpose: a chili on Chile, a nesting doll on Uzbekistan, a poker chip on
Monaco. The narrator corrects it ("No, not this chili…") at ~2.5 s. Snowiest opens on a big question over
the map. Something moves before 1 s in all four.

## 5. Sound
- **Music**: steady, upbeat plucked or marimba-like bed with a clear pulse (spectrogram: regular
  1.1-1.3 kHz notes all the way through), mixed fairly hot; drops out for a beat before a punchline (Chile 30 s, 34 s).
- **SFX**: short pops and whooshes on element entries (broadband transients in the spectrogram at prop and card entries); "BONK" hit.
- **Master**: -14 LUFS, same as ours.
- Voice: fast, playful, ~3 words/s, jokey asides ("before your coffee cools", "chose violence").

## 6. Colour
Saturated, bright satellite imagery with deep teal seas; a strong saturated blueprint blue for cards;
warm sepia for history. No grain, no heavy vignette. Red is the one accent for "the subject".

## 7. What doesn't transfer to us
- Their niche is geography, so a map *is* the subject. Ours is temples and objects; our base layer has to be the **photo**, with maps for "where" beats only.
- The peg-doll comedy and "chose violence" voice are their brand. Our narrator is relaxed and amused, so we take the *idea* (act the story out with simple props) and keep the tone dry.
- They draw everything as graphics. We have real photos, which is our advantage (evidence), so the edit should **direct the eye inside the photo** the way they direct it around the map.
