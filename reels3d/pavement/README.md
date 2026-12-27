# A pavement at 60 km/h

Twelve moving belts side by side, each 5 km/h faster than the last, so you can walk to 60 km/h in twelve small steps. Then your
son falls on belt seven. Stop only his belt and the next one is still doing 40, with you on the wrong side of it. So no belt may
ever stop alone. Round 7, idea 3 (https://claude.ai/artifact/Y4SLPiLMN3aDhJaPdf7DRV). Built Dec 27, 2026. Approved for upload Dec 27 (episode 0103).

- `models.js`: the street, belts, baked crowd, scarf, glass, Paris 1900, the 2002 corridor. `pavement.js`: the 31 shots.
  `sound.py`: the mix (`master: natural`). `script.json`: narration (Orpheus "dan"), with the pause after each sentence for `lib/pace.py`.
- The belts' numbers, people and motor note all follow the same real speeds. The stop runs in real time: 1 m/s2 on belt twelve, 16.7 s.
- Simplified: the "5, 4, 3" labels follow the spoken countdown, quicker than the real brake (the km/h and seconds counters are true to it).
- `assets/`: Poly Haven, CC0: qwantani_afternoon_puresky, granite_tile, concrete_pavers.

| Line | Label | Source |
|---|---|---|
| Nobody has built this street. It's a what-if | said on screen and in the voice | |
| Each step feels the same; you only feel the difference | physics: only the change of speed is felt, 5 km/h each time | our sum |
| One foot on each belt: over a metre apart in one second | our sum: 5 km/h is 1.39 m/s | |
| The wind at 60 km/h | our sum: about 110 N on a standing adult, hence the glass | |
| Paris 1900, two moving belts, 4 and 8 km/h | fact: 4.2 and 8.5 km/h | https://en.wikipedia.org/wiki/Rue_de_l%27Avenir |
| Seventy thousand people in one afternoon | fact, "up to 70,000", Easter Sunday 1900 | https://unframed.lacma.org/node/3266 and the page above |
| Paris 2002, a faster one, and people fell | fact: Montparnasse, up to 11 or 12 km/h, slowed to 9, given up in 2010-11 | https://www.pariszigzag.fr/insolite/secrets-metro/trottoir-roulant-montparnasse/ and https://en.wikipedia.org/wiki/Moving_walkway |
| Stop belt seven and belt eight still does 40 | our sum | |
| Brake much harder and everyone goes down; seventeen seconds | estimate: standing people cope with braking up to about 1 m/s2; at 2.5 every volunteer had to step. 60 km/h at 1 m/s2 is 16.7 s and 139 m | https://pmc.ncbi.nlm.nih.gov/articles/PMC8343014 |

The idea of side-by-side strips is old: H. G. Wells (1890s) and Robert Heinlein's "The Roads Must Roll" (1940), where 5 mph steps lead to
100 mph and one strip stops. The rule "all twelve slow in proportion" is our own reasoning. Credit both in the description.

Illustrative or left out: the street, the people, the look of both Paris scenes. The camera shows the row of twelve setting off in slow
motion. What happens at the ends of the belts, the seams, the power and how the glass is passed are not solved here. "Everyone goes down"
is a strong way to say it: in the study people had to step or were caught by the harness.
