# The box that moves itself, 100 s

A child sits in a cardboard box, throws their weight around, and the box scoots. The same trick saved a real robot on an asteroid in 2018,
and is now being tested in a capsule small enough to swallow. Whatever is thrown around inside the box is yellow: the shirt, the arm, the magnet.
Built Dec 27 2026. The owner watched it and approved this upload the same day (episode 0104).

## Build
Voice: `lib/voice_orpheus.py` (voice "dan", all takes seed 1 except take o, seed 4), then `lib/join.py` at 1.17x, `lib/words.py`, `lib/pace.py`,
`lib/words.py` again. Some sentence starts in `timeline.json` were then corrected by hand. Cuts and captions follow that file.

    REEL=reels3d/box node reels3d/lib/render.cjs <three dir> <frames> 1 60 <0-3> 6022 4     # four workers
    python reels3d/box/sound.py mix.wav reels3d/box/voice.flac reels3d/box/timeline.json <frames>/cuts.json
    ffmpeg -i mix.wav -af "acompressor=threshold=-14dB:ratio=2:attack=10:release=180:makeup=1,volume=8.5dB,alimiter=limit=0.8:level=false" master.wav

## Claims
| Line | Kind | Source |
|---|---|---|
| Slow move: the floor's grip holds the box. Hard stop: the box slides | fact (static friction); our sum: 25 kg child, 1 kg box, grip 0.35, 1.2 m/s gives a 0.19 m slide | basic mechanics |
| Pushing the dashboard gets the car nowhere | fact for a steady push; a violent throw could rock a car a little | basic mechanics |
| No wheels, no legs, a heavy arm inside, sped up and stopped | fact (30 x 30 x 20 cm, about 10 kg, tungsten arm) | [DLR lander page](https://www.dlr.de/en/research-and-transfer/projects-and-missions/hayabusa2/the-mascot-lander), [DLR blog](https://www.dlr.de/en/blog/archive/2018/moving-around-on-an-unfamiliar-celestial-body), [concept paper](https://core.ac.uk/download/11143833.pdf) |
| 300 million km, 18 minutes for the order, one battery, 16 hours planned, 17 worked | fact (17 h 7 min) | [DLR, 5 Oct 2018](https://www.dlr.de/en/latest/news/2018/4/20181005_mascot-completes-exploration-ruygu), [DLR, 12 Oct 2018](https://www.dlr.de/en/latest/news/2018/4/20181012_mascot-zigzag-course-asteroid-ruygu) |
| It swung its arm to get up and ended upside down, seeing mostly sky; a second swing turned it over | fact | [Scholten et al., A&A 2019](https://www.aanda.org/10.1051/0004-6361/201936760/pdf), [Planetary Society](https://www.planetary.org/articles/hayabusa2-lander-mania) |
| Six hours of battery already gone | estimate: released 01:57 UTC, right way up by 08:27 UTC | Scholten et al. |
| Researchers are testing the trick in a capsule with a magnet inside | fact, as research: University of Exeter, 26 x 11 mm design, bench and pig-gut tests, not in people | [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12945900/), [thesis](https://ore.exeter.ac.uk/repository/handle/10871/40673) |

Dropped: the claim that camera lenses use this motor. No model was verified.

## Illustrative
The lander's look and the name on its side; the turn over is sped up (a real hop in that tiny gravity is much slower) and the number of arm turns is ours;
the control room, the SEND key and the words "swing the arm"; the battery bars; the capsule shown far larger than real inside the body.

## Assets
`studio_small_09` and `kloofendal_48d_partly_cloudy_puresky`, Poly Haven, CC0.
