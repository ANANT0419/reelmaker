# Why Is This Ship Falling Over?

Head-on waves roll a container ship nearly 40 degrees. Script 2 in https://claude.ai/artifact/SR1TiNYcwTzKUKgVWgNPVr; Mishu said to build it on Dec 25, 2026. Not approved for upload. One line changed while recording: "And here's the cruel part" came out unclear, so it is now "But here's the trap". The time of "It's 1998" in `timeline.json` was corrected by hand (heard at 7.2 s).

- `hull.js`: the ship's shape and its physics, with no drawing in it. The waterline shape, the wobbly/steady colour, the ship's heave and pitch, and the growing roll in the film are all calculated here.
- `models.js`: ship, sea, cut-open tank, floats, swing. `ship.js`: the shots. `sound.py`: the mix. `script.json`: the narration.
- `assets/`: Poly Haven files, all CC0 (polyhaven.com/license): mud_road_puresky, kloofendal_48d_partly_cloudy_puresky, studio_small_09.

"Study" below is France, Levadou, Treakle, Paulling, Michel and Moore, SNAME 2001: https://www.steamshipmutual.com/sites/default/files/ParametricRoll.pdf

| Line | Label | Source |
|---|---|---|
| October 1998, a storm; the captain slows down and steers into the seas | fact | study, pp. 1 and 4 |
| Nearly forty degrees, each way | fact, reported by the crew: "35 deg to 40 deg" | study, p. 1 |
| Hundreds of containers; "1 in 3 lost" | fact: one third of almost 1,300 on deck | study, p. 1 |
| Front and back wide on top, skinny underneath | fact, simplified: flared bow, wide flat stern | study, hull form section |
| Crest under the middle = less stable; middle in the trough = more stable | fact | study, "Righting arm curves..." |
| Two waves for every roll | fact | study: wave encounter period about half the 25.7 s roll |
| A tiny nudge to thirty degrees in five rolls | fact: "from a few degrees to over 30 degrees in only five roll cycles"; we show 3 degrees | study, model tests |
| At full speed the waves come too quickly | our sum: a wave every 8 to 12 s at 20 to 25 knots, against the 12.8 s beat | `research/scripts-mix/sums.py` |
| Slowing down set the rhythm | fact: the match happened at 5 to 10 knots | study |
| Change speed, or turn | advice | https://jtsb.mlit.go.jp/eng-mar_report/2024/2022tk0001e.pdf, pp. 28 to 30 |

## How the model compares with the study
The hull is ours, drawn to the real length, beam, depth and draught (262 x 40 x 24.45 m, 12.34 m) with 2 m of stability in calm water and a 25.7 s roll. On a 300 m wave 14 m high its stability swings between 1.3 m (crest under the middle) and 3.6 m (trough under the middle).
Two waves per roll take it from 3 to 30 degrees in about five rolls, where it stays near 30 to 35. At 2.54 waves per roll (22 knots) the same start dies out. The bow is down at the end of every swing and up when the ship is upright, as the study saw in the tank. The damping (2.5 per cent) was chosen to give the study's five rolls.

Simplified or illustrative: the ship and its cargo are generic, not the real vessel; time is sped up about eight times in the storm; the waves are one clean train, while the real sea was confused and came from dead ahead to 45 degrees off the bow; the real roll happened at night; the storm rolls are the model's, scaled up to 38 degrees; the last shots draw the roll dying by hand; the two floats and the child are only comparisons.
