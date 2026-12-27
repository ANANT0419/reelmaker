# How a Ship Loses 400 Containers Doing Everything Right

Version 2 of "Why Is This Ship Falling Over?". Version 1 "reached the point" but lagged and felt too AI (Mishu, Dec 25, 2026), so it was rebuilt from a study of our reels against the reference channels. What changed: one person and one chain of events ("you" on the bridge, and your coffee) instead of steps and diagrams; almost no text on screen; people, hands and inside views, with big jumps in scale; a mix with real silence in it (`master: natural` in the episode file); a slower voice with its pauses left in.

- `hull.js`: the ship's shape and its physics, with no drawing in it. The waterline shape, the wobbly/steady colour, the ship's heave and pitch, and the growing roll in the film are all calculated here.
- `models.js`: ship, sea, cut-open tank. `bridge.js`: the wheelhouse and its captain. `ship.js`: the shots. `sound.py`: the mix. `script.json`: the narration.
- `assets/`: Poly Haven files, all CC0 (polyhaven.com/license): mud_road_puresky, kloofendal_48d_partly_cloudy_puresky, studio_small_09.

"Study" below is France, Levadou, Treakle, Paulling, Michel and Moore, SNAME 2001: https://www.steamshipmutual.com/sites/default/files/ParametricRoll.pdf

| Line | Label | Source |
|---|---|---|
| You're about to lose four hundred containers; one in three on deck was gone by morning | fact: one third of almost 1,300 on deck, about 430; seen "the following morning" | study, p. 1 |
| Night, slow down, point into the waves | fact: the storm was mostly at night, the master reduced speed and steered into the seas | study, pp. 1 and 4 |
| Waves as tall as a four-storey building | fact: significant height about 11 to 15 m; the building in the shot is 14 m | study, hindcast |
| A wave from the front can't tip you sideways | the common belief the reel then breaks | |
| The coffee, the captain, his bridge | illustration, never presented as the real crew | |
| The front is wide on top and thin below | fact: flared bow. The green and orange bars are the hull's real widths at one slice, 112 m ahead of midships | study, hull form section |
| Crest under the middle = balancing on the thin part; the wave moves on = shoved upright | fact, simplified (the wide flat stern does the same as the bow) | study, "Righting arm curves..." |
| Tip, shove, further every time | fact: two waves per roll; a tank model went from a few degrees to over 30 in five rolls | study, model tests |
| At full speed the waves come too fast | our sum: a wave every 8 to 12 s at 20 to 25 knots, against the 12.8 s beat | `scripts/scripts-mix/sums.py` in the private repo |
| You slowed down, the perfect rhythm | fact: the match happened at 5 to 10 knots | study |
| Nearly forty degrees | fact, reported by the crew: "35 deg to 40 deg" | study, p. 1 |
| Change your speed, or turn a little | advice | https://jtsb.mlit.go.jp/eng-mar_report/2024/2022tk0001e.pdf, pp. 28 to 30 |

## How the model compares with the study
The hull is ours, drawn to the real length, beam, depth and draught (262 x 40 x 24.45 m, 12.34 m) with 2 m of stability in calm water and a 25.7 s roll. On a 300 m wave 14 m high its stability swings between 1.3 m (crest under the middle) and 3.6 m (trough under the middle).
Two waves per roll take it from 3 to 30 degrees in about five rolls, where it stays near 30 to 35. At 2.54 waves per roll (22 knots) the same start dies out. The bow is down at the end of every swing and up when the ship is upright, as the study saw in the tank. The damping (2.5 per cent) was chosen to give the study's five rolls.

Simplified or illustrative: the ship and its cargo are generic, not the real vessel; time is sped up about eight times in the storm; the waves are one clean train, while the real sea was confused and came from dead ahead to 45 degrees off the bow; the storm rolls are the model's, scaled up to 38 degrees; the last shots draw the roll dying by hand; the containers fall in one or two rolls, not over a whole night.
