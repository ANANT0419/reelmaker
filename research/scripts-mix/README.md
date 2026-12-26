# Mix-and-match script finder (Dec 25 2026)
Owner's idea: split a script into its necessary parts, list options for each, try every combination, then choose with the owner.
- `mix.py [N]`: scores all 60,480 mixes and prints the top N different ones. Scores are judgement, not a view forecast; edit SPARK, CLASH, FRESH and PULL as reels report back.
- `search_shorts.py "query" ...`: top YouTube results with views, to see whether an idea (and its telling) is already done.
- `shorts-views-2026-12-25.csv`: public view counts for the channels studied.
- Finding: all 19 rare true stories searched already had Shorts, mostly under 3K views. The telling must be new, not only the topic.
- `drafts/`: narration of the three ideas the owner picked (sea, bolt, plane). Shots and sources: https://claude.ai/artifact/XKGSBH2eAxAaQtVEjNC3C2 (doc "Engineering reels: first three scripts"). Not approved yet, not episodes. Kokoro am_michael at 1.16: 43, 55, 65 s. Bolt rewritten Dec 25 to the depth standard: 750,000 lb preload per stud (NASA TP-1950 p.11), ~10 in drop (scaled from drawings), no hang-ups reported on STS-126 to 135.
- Round 2 (Dec 25): `drafts/plane.txt` (rewritten), `ship.txt` (parametric rolling, 1998), `bubble.txt` (Turbinia, cavitation). Shots, sources, doubts: https://claude.ai/artifact/SR1TiNYcwTzKUKgVWgNPVr. Kokoro 66, 69, 63 s; Dan runs about 10% longer. `sums.py` holds the sums. Not approved yet.

## Round 3 (Dec 26 2026)

Drafts `park`, `window`, `miners`, `diver`: one idea, one person, one chain of events (174 to 204 words, 51 to 58 s in Kokoro).
Key sources: AFCESA ETL 06-7 (DTIC ADA453025) for parking on sea ice, AAIB 1/92 for the window, Center Rock's job story for the
cuttings falling to the miners. Our sums: ice deflection w = P / (8 sqrt(kD)) gives 3 to 8 cm for 201 t on 1.83 to 2.24 m;
rock from reaming 5.5 in to 28 in over 622 m is about 640 t.
Dropped: ice-road trucks (3.2M and 2.5M Shorts in the last month), Betty Lou Oliver (5.3M Short, cause disputed).

## Round 4 (Dec 26 2026): routes, not stories

`mix.py` combined storytelling styles, so topics still came from famous events (round 3 did not use the mixer at all).
`routes.py` combines physical parts: thing x job x place x borrowed trick, with a physics gate. 22,680 mixes, 82 pass.
Finalists after 36 YouTube searches: dead jet towed home, bullet train over a fault line, lowered from a circling jet,
cruise ship that half sinks. `rope.py V r L m` models the circling rope (m/s, m, m, kg). Ideas only; no scripts until Mishu picks.

Mishu picked routes 1 and 2. Drafts: `tow`, `fault`; sums in `sums2.py`. Correction: a same-size jet can only hold a dead one
level near 10,000 ft (from A320 climb rates), not 25,000 ft as first estimated. Sources: NASA FS-049 (Eclipse tow), patent
US2734697 (1956 airplane rescue tow), Air Transat 236 (19 min glide), California HSR TM 2.10.6 (fault crossings: loose stone track,
wide flat land, room to stop upright), USGS FS 014-03 (Denali, 14 ft), JSCE Kocaeli report (rails deformed at Tepetarla, 1999).
