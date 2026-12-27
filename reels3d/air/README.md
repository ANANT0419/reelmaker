# "Let the air out"

A cargo jet is on fire two hours from land. Thin air holds the fire down, but the runway is where the air is. The heavy part is the answer engineers settled on: stop trying to kill the fire, and shut it in a box that holds while the crew gets down.

## What is claimed, and where it comes from

| Line | Kind | Source |
|---|---|---|
| Many cargo jets have nothing in the main hold to put a fire out | fact | Class E holds need no fire-killing system: GCAA report on UPS Flight 6, NTSB letter A-12-68 to -70 |
| Mask on, let the air out | fact | 747F "Fire Main Deck" steps, same report: masks, then depressurise to a 25,000 ft cabin |
| Half the air is gone | our sum | 25,000 ft is about 37% of sea-level pressure; a normal cabin is about 74% |
| Flames go down, fire is not dead, and it comes back stronger on the way down | fact | FAA tests quoted by the NTSB: "upon the reintroduction of oxygen (for example, as the aircraft descends for landing), the fire resumes at an even greater intensity" |
| 2010, near Dubai, both pilots died, batteries on board | fact | UPS Flight 6, 3 September 2010, GCAA final report |
| Thin air can't stop batteries | fact | GCAA findings: runaway in lithium cells does not depend on oxygen |
| 650 degrees, four hours, the box stayed shut | fact | UPS and FAA container tests seen by the NTSB: a 1,200 F (650 C) peak fire held for more than four hours (AIN, July 2013; UPS presentation to ICAO) |

Links: [NTSB letter](https://www.ntsb.gov/safety/safety-recs/recletters/A-12-068-070.pdf), [GCAA report](https://www.faa.gov/sites/faa.gov/files/2022-11/UPS6_Accident_Report.pdf), [findings](https://www.faa.gov/sites/faa.gov/files/2022-11/UPS6_Findings.pdf), [container tests](https://www.aviationpros.com/gse/baggage-cargo/cargo-handling-equipment-accessories/uld-containers/article/11127544/ups-begins-using-fire-resistant-cargo-containers), [UPS presentation](https://www2023.icao.int/safety/DangerousGoods/DGP%2024%20Working%20Papers/UPSPresentation.pdf).

## What must not be claimed
- That letting the air out would have saved the 2010 crew. The reel says the opposite: batteries don't need the air.
- That the box beats every battery fire, or that every cargo jet carries one. UPS bought them; the tests were of a 650 C cargo fire.

## Illustrative
The two-hours-out flight and its safe landing (a what-if), the walkway in the hold, the switch label "LET AIR OUT", the dots that stand for air, the open box in a test hall, the clock, and all sped-up times. "They stopped trying to kill the fire" is our wording for the choice to contain it.

## Build
Voice "dan": `lib/voice_orpheus.py`, `lib/join.py`, `lib/words.py`. Pictures: `REEL=air node lib/render.cjs`. Sound: `air/sound.py`, then the `natural` master in `reelmaker/render3d.py`.
Reusable: `fx.js` (flames, smoke, sparks, glowing embers), `sets.js` (cargo hold, fire box, test hall), the masks in `cockpit.js`.
