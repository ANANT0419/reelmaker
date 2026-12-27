# The umbrella that needs a hole

You jump off a roof with a seven-metre umbrella. Every fix brings the next danger, and the last fix is cutting a hole in the
only thing holding you up. A what-if from our own sums, then the real jump of 1797.
Asked for by the owner on Dec 27, 2026; watched and approved for upload the same evening.

- `models.js`: umbrella (opens, flips, tears), towers, Paris, paper. `umbrella.js`: the shots. `sound.py`: the mix (`master: natural`). `script.json`: the narration (Orpheus, "dan", `lib/pace.py`). `sums.py`: every number.
- `assets/`: Poly Haven, CC0: kloofendal_48d_partly_cloudy_puresky. Needs three.js and `reels3d/lib` only.

| Line | Label | Source |
|---|---|---|
| A real umbrella flips; over 100 km/h at the street | estimate: 102 to 134 km/h even if it stayed whole, 150 or more once it flips | `sums.py` |
| Seven metres wide: about 20 km/h, almost a minute from 300 m | estimate: 19 to 23 km/h, 48 to 57 s | `sums.py` |
| Most people hang by their hands for 30 to 60 s | commonly quoted range for healthy adults, no study behind it that we found | [Marathon Handbook](https://marathonhandbook.com/good-hang-time/) |
| It starts to swing, air spilling over one edge then the other | fact, simplified: a round canopy with no openings swings about 30 to 35 degrees at personnel size, because the flow breaks away from alternate sides | [Parachute Performance, aerodecelerator wiki](https://mediawiki.aerodecelerator.org/index.php/Parachute_Performance) |
| Touch the tower and the umbrella folds | our reasoning: a canopy that hits something loses its air | |
| The hole calms the swinging | fact for parachutes: an opening near the top "dramatically" reduces it. Engineers also use cloth that leaks air; the hole is one of the ways | [ParachuteHistory](https://www.parachutehistory.com/eng/drs.html), [Wikipedia: Parachute](https://en.wikipedia.org/wiki/Parachute) |
| You land like jumping off a wall your own height | estimate: 1.4 to 2.0 m | `sums.py` |
| Garnerin, 1797, about 1,000 m, 7 m wide, swung violently | fact | [Wikipedia: Garnerin](https://en.wikipedia.org/wiki/Andr%C3%A9-Jacques_Garnerin), [History.com](https://www.history.com/this-day-in-history/october-22/the-first-parachutist). Other sources give other heights |
| An astronomer gave the answer | fact: Lalande, credited with the vent in 1804 | same as the hole |

Illustrative: the 0.9 m hole (1.7% of the cloth), climbing the pole and cutting in mid-air, the glass tower's distance, the city,
Paris, the drawing. The height counter falls all the way but film time is longer than the real fall (about 53 s). Not tested on anyone.

Not a repeat (watched Dec 27): Zack D. Films' "Jumping Off A Skyscraper With An Umbrella" (27 s) has the small umbrella flipping,
a 25 ft one, then the wind pulling it from your hands, and ends there. Two smaller Shorts stop at the size and the harness.
None has the swinging, the hole or 1797. Our size part is kept under ten seconds for that reason.

`window.LOGDEPTH=true` in `index.html` turns on a logarithmic depth buffer (`lib/stage.js`). Without it the park and the roads flicker through each other from 300 m up.
