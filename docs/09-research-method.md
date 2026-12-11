# Research method: finding dots worth connecting

Written Dec 2026 after studying how fact-led creators work. The reels are worldwide, not only Indian.

## What the best do (studied, not assumed)
| Who | How they find and check facts | What we take |
|---|---|---|
| **QI Elves** (QI, *No Such Thing As A Fish*) | Read widely and mine footnotes and lectures. Follow distractions on purpose ("if it distracted you, it's quite interesting"). Write each find up as a short paragraph of raw data, then sort the wheat from the chaff; scriptwriters pick what fits the format. Facts have a "half-life", and they publish corrections. | A **fact bank** of short write-ups, gathered loosely and sorted strictly. Footnotes and primary papers over listicles. A corrections log. |
| **Kurzgesagt** | Every script starts with a deep dive into books and papers. Outside experts review it; scripts are often rewritten or scrapped. Two full-time fact-checkers. A public source sheet for every video. Old videos were deleted when they stopped standing behind them. | Every line maps to a claim and a source (we already do this). The source list goes in the description. Kill a script that doesn't survive checking. |
| **Tom Scott** | Heavy scripting in his own voice. Lots of research condensed into one narrative. Publicly listed his past mistakes, often from trusting a single interview. | One story per reel, told plainly. Never rest a key fact on one source. |
| **Wait But Why**, "Horizontal History" (the root of the "Cleopatra / Moon landing" genre) | Line up lifespans and dates side by side and look for overlaps your mental timeline gets wrong. | The **dot finder** (`reelmaker/dots.py`) does this mechanically over a dated bank. |

Sources: [QI elf interviews (Bustle)](https://www.bustle.com/p/qi-elf-anna-ptaszynski-reveals-her-favourite-ever-fact-what-its-like-working-with-stephen-sandi-19284679), [Kurzgesagt video process](https://kurzgesagt.org/youtube/), [Tom Scott: How he makes videos](https://rosetta.to/u/waveform/how-tom-scott-makes-videos), [Map of contemporaries](https://rotios.github.io/contemporaries).

## Why a "dot" lands
A dot is two things the viewer holds in separate mental boxes, shown to touch. It works when:
1. **Both ends are famous.** The viewer already has a picture of each (pyramids, mammoths, the fax, the Civil War).
2. **The gap fights intuition.** Mammoths feel "Ice Age", pyramids feel "civilisation", yet they overlap.
3. **The numbers survive a pedant.** Use the anchor that makes the claim *least* surprising and it is still true. State the anchor on screen ("finished c. 2560 BCE", "last mammoths c. 2000 BCE").
4. **It can be drawn.** Timelines, overlaps and size comparisons are our set-pieces.

## Kinds of dots
| Kind | Template sentence | Example | Set-piece |
|---|---|---|---|
| **Overlap** | "When A happened, B was still around." | Woolly mammoths were alive when the Great Pyramid was built. | `timeline` (two bars overlapping) |
| **Inversion** | "B is closer in time to us than to A." | Cleopatra is closer to the Moon landing than to the pyramid. | `timeline` (two spans compared) |
| **Older than** | "A is older than B." | The fax (1843) is older than the telephone (1876). | `timeline`, `bars` |
| **Living link** | "Someone alive in our lifetime was tied to A." | The US paid a Civil War pension until 2020. | `timeline` plus a photo |
| **Still running** | "A has not stopped since year X." | A hotel open since 705, 52 generations of one family. | `timeline` plus a `counter` |
| **Ahead of its time** | "They did X centuries before we 'invented' it." | The Iron Pillar's phosphorus film. | `bars`, `rustfilm`, `iso_carve` |
| **Scale** | "X is as big/long/heavy as N of Y." | 7.21 m = 4 people stacked. | `height`, `bars` |
| **Myth-flip** | "Everyone says A; the evidence says B." | (Use sparingly: needs strong sources.) | `evidence` |

Overused dots (Cleopatra/Moon, Oxford/Aztecs, Nintendo/Jack the Ripper, sharks/trees) are **benchmarks, not topics**. Use one only with a fresh angle.

## Sourcing rules
- **Two independent reliable sources** for every number that carries the hook: an encyclopedia (Britannica, Wikipedia *with its citation checked*) plus a primary or institutional source (a museum, university press release, paper, government record).
- **Fuzzy dates:** pick the conservative anchor and say "about" or "c.". Ranges go in the claim text.
- **Contested?** Label it `contested` or `estimate` in the claims, and say so in the voice ("most historians think…").
- **Definitions matter.** "Sharks are older than trees" is true for the shark *lineage*, not modern sharks; say which.
- **Don't trust listicles.** Treat them as leads only.
- **Corrections:** if a viewer proves us wrong, pin a correction comment and log it in `research/corrections.md`.

## Scoring a candidate (0–3 each; script it at 12 or more)
- **Fame:** how well known both ends are.
- **Gap:** how hard it fights intuition.
- **Proof:** sources agree and are primary.
- **Visual:** can be drawn or photographed, *sentence by sentence*: if a line has no real photo, is there a tagged stand-in or a scene? (docs/19 rule)
- **Freshness:** not already everywhere.
- **Second beat:** is there a surprise after the first?

## Workflow
1. **Gather:** add dated anchors to `research/anchors.yaml`, with a source for each. Mix regions and fields: science, tech, empires, people, animals, buildings.
2. **Generate:** `python -m reelmaker.dots` lists candidate dots by kind, scored.
3. **Verify:** read the sources (not snippets), fill in the claims, and kill anything that wobbles.
4. **Script:** the hook states the dot in under 2 seconds, then where, then the twist, then a second beat, then a question.
