# How Much Of A Plane Can You Lose?

Three real flights, each missing something. Every time: what is lost, and what takes over? Script 1 in https://claude.ai/artifact/SR1TiNYcwTzKUKgVWgNPVr; Mishu asked for it to be built on Dec 25, 2026. Not approved for upload yet.

- `models.js`: the A330, A300 and F-15D (built from cross-sections, in metres, to published sizes), the air streams and the sky, sea and ground. No downloaded files. The paint is made up; no airline marks.
- `plane.js`: the shots and the card at the top. `sound.py`: the mix. `script.json`: the narration (Orpheus, "dan", seed 1, speed 1.12).
- `digits.py`: run after `lib/words.py`; shows spoken numbers as digits. In this take the start of "Okay" and "Then" was set by hand from the sound, because the word finder put them in the pause before. A 0.65 s pause was added after "Lose a wing" so the blast doesn't cover the words.

## Claims
| Line | Kind | Source |
| --- | --- | --- |
| 2001, 306 people, out of fuel over the Atlantic, everyone lived | fact | [SKYbrary](https://skybrary.aero/accidents-and-incidents/a332-en-route-north-atlantic-ocean-2001); [Wikipedia](https://en.wikipedia.org/wiki/Air_Transat_Flight_236) (18 people were hurt, 2 seriously) |
| About 12 km forward for each km down | estimate | our sum: about 120 km from roughly 33,000 ft; the pilot also circled to lose height |
| 2003, a missile, a cargo jet, all three hydraulic systems lost, ten minutes to learn, landed, 3 crew unhurt | fact | [FlightGlobal](https://www.flightglobal.com/great-escape/58243.article); [Wikipedia](https://en.wikipedia.org/wiki/2003_Baghdad_DHL_attempted_shootdown_incident) |
| Engines below the middle of the plane: more power tips the nose up, less drops it; the long swoops | fact | [NASA tests of flying with engines alone](https://ntrs.nasa.gov/api/citations/19980210483/downloads/19980210483.pdf) |
| "It answers late" | our wording | the nose reacts quickly; the climb and speed take much longer to settle, so the screen says the climb is late |
| 1983, an F-15 lost its right wing in a training collision; it began to roll again when slowed; landed at about 260 knots against a normal 130 | fact, from the pilot's account | [Task & Purpose](https://taskandpurpose.com/history/1983-negev-mid-air-collision); [Wikipedia](https://en.wikipedia.org/wiki/1983_Negev_mid-air_collision) |
| The body works like a wing | fact, simplified | the same two; the tail and the remaining wing helped too |
| Twice the speed is about four times the lift | estimate | lift grows with the square of speed, for the same shape and angle |

The approved script said "it spun" when the pilot slowed. The sources say it began to roll again, so the line is now "it started to roll over".

Simplified on screen: the pitch and swoops are drawn bigger than real, planes are not to scale with height or distance, the hydraulic lines' route, the missile's path. The 1 to 12 slope is drawn to scale.
