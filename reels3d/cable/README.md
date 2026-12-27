# The Button (helicopter rescue cable), 91 s

You run the winch on a rescue helicopter. Under your hand is a button that cuts the cable, even with a man on it.
Built Dec 27 2026. The owner watched it and approved this upload the same day (episode 0100).

## Build
Voice: `lib/voice_orpheus.py` (voice "dan"; takes a–i, k, o, p seed 1, j seed 3, l m q r seed 2, n seed 6 pitched down 10%),
then `lib/join.py` at 1.12x and `lib/words.py`, which writes `timeline.json`. Cuts and captions follow that file.
"bow" was read from a take spelled "bough", so it is said right.

    REEL=reels3d/cable node reels3d/lib/render.cjs <three dir> <frames> 1 60 <0-3> 5468 4     # four workers
    python reels3d/cable/sound.py mix.wav reels3d/cable/voice.flac reels3d/cable/timeline.json <frames>/cuts.json
    ffmpeg -i mix.wav -af "acompressor=threshold=-14dB:ratio=2:attack=10:release=180:makeup=1,volume=8.5dB,alimiter=limit=0.8:level=false" master.wav

## Claims
| Line | Kind | Source |
|---|---|---|
| Steel cable, thinner than a pencil | fact (3/16 in, 4.8 mm) | [AirMed&Rescue, Breeze-Eastern](https://www.airmedandrescue.com/latest/long-read/industry-voice-breeze-eastern-four-strand-cable) |
| Holds more than a ton | estimate: 600 lb rating x 3.5 x 1.5 = 3,150 lb | [14 CFR 29.865](https://www.law.cornell.edu/cfr/text/14/29.865) |
| Hawaii 2008: loop snagged on a rescue boat, boat fell into a trough, helicopter pulled over, cable snapped, four died | fact | [Star-Bulletin](https://archives.starbulletin.com/content/20091212_coast_guard_crash_was_preventable.html), [Advertiser](https://honoluluadvertiser.com/article/2009/Dec/11/br/hawaii91211023.html) |
| A small explosive drives a blade through the cable; crews agree on it with the person on the hook | fact | [AirMed&Rescue](https://www.airmedandrescue.com/latest/long-read/cut-cord-hoisting-cable-cutting-during-helicopter-rescues) |
| Oregon 2014: everything from "Night. Rain." to "gave the credit" | fact | [NTSB WPR14LA160](https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/89025/pdf) |

The Hawaii helicopter flew on for about three minutes, damaged, before it crashed; the reel says only that the crew died.

## Illustrative
Cable, pipe and hook are drawn larger than real. The panel, the cutter cutaway, the paint, the ship and the size of the bow's drop are ours.
"Hold on / let go" is our wording of the choice, not a quote. The page is our layout; the highlighted words are from the NTSB report.
In the real case the ship pilot was taken to hospital after bringing the ship in.

## Editing notes
Weight comes from contrast, not from more effects: sound and movement drain away before the press (hand still for over a second),
then the blade, 0.6 s, the falling cable, near silence, and the body on the deck. No music hit, no on-screen labels at the climax.
