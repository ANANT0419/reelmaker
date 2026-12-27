# "Two cups and a string"

Everyone has made a string phone. Why can't it reach another city? You (Delhi) say "Hello?" to your friend (Mumbai). It dies on the wire.
Then engineers let the voice fade, catch it just before it is gone, and send it on as light in glass. That string phone is real, and the viewer is on the end of one.

## Claims
| Line | Kind | Source or sum |
|---|---|---|
| A straight string goes 26 km deep | our sum | Delhi to Mumbai is 1,148 km along the ground (28.61N 77.21E to 19.08N 72.88E). R(1 - cos(a/2)) = 25.8 km |
| About twenty thousand poles | our sum | 1,148 km at 50 to 60 m a pole is 19,000 to 23,000 |
| Steel almost fifteen times faster than air, 5 km a second | fact and sum | thin steel wire: sqrt(200 GPa / 7,850 kg/m3) = 5,050 m/s; air 343 m/s |
| Almost four minutes ("by our sums") | our sum | 1,148 km / 5.05 km/s = 227 s = 3:47 |
| Every pole took a little, the steel took the rest | our reasoning | A loss of 0.1% at each of 11,500 supports is already 50 dB. Even a very quiet steel (Q = 10,000) loses about 310 dB at 500 Hz over this distance |
| 1880s companies sold phones that ran on a tight wire, no electricity | fact | [Telephone museum](http://strowger-net.telefoonmuseum.com/tel_tech_mechanical.html), [Wikipedia](https://en.wikipedia.org/wiki/Tin-can_telephone) |
| More than three miles beside a London railway | reported at the time | English Mechanic, 17 January 1890, on the Pulsion Telephone, Finchley Road to Hendon on posts of the Midland Railway ([copy](https://garden.org/thread/view/117200/pulsion-telephone/)). "The farthest we could find" is exactly that |
| The page on the desk | real | US patent 238,740, H. Willard, "Acoustic Telephone", March 8, 1881. Fig. 2 is his way to hang the wire from a pole |
| Glass as thin as a hair | fact | standard fibre is 0.125 mm |
| A hut about every 80 km that boosts the light | fact | [DCD on in-line amplifiers](https://www.datacenterdynamics.com/en/analysis/everything-you-need-to-know-about-in-line-amplifiers/): every 80 to 100 km |
| Less than a hundredth of a second | our sum | 1,148 km at 204,000 km/s = 5.6 ms (a longer real route of 1,500 km is 7.4 ms) |
| Runs between almost every big city; this video came down one most of the way | general | long-distance internet traffic goes by fibre; the last stretch is often radio |

## What must not be claimed
- That the 1890 phone was the longest ever, or that the three miles were measured independently.
- That engineers went straight from string phones to glass. Electric phones and repeaters came between; the reel only says what was swapped.
- That the exact Delhi to Mumbai cable is shown. The straight line is ours.

## Illustrative
The children, their rooftops, the stone arch, the curve of the Earth in the cut (about five times too strong, and labelled), the balls inside the steel, the box phone, the train, the hut, the glow for the voice,
the size of every string and wire, the arcs on the globe, and light standing in a cup.

Pictures from space: NASA Blue Marble and Black Marble (GIBS), public domain. Skies: Poly Haven (CC0): kloofendal_48d_partly_cloudy, industrial_sunset, qwantani_dusk_2.

## Build
Voice: `lib/voice_orpheus.py`, "dan" for the narrator, "zoe" (boy) and "mia" (girl) pitched up for the two children; then `lib/join.py`, `lib/words.py`, `lib/pace.py` (pauses in `script.json`) and `lib/words.py` again.
Pictures: `REEL=reels3d/string node reels3d/lib/render.cjs`. Sound: `string/sound.py`, then the `natural` master in `reelmaker/render3d.py`.

Reusable: `world.js` (rooftop cities for day, dusk and night, a sea front, country with telegraph posts, `Line`: a string that never flickers and can carry a glow), `models.js` (children, globe by day and night,
cut through the Earth, atoms in steel, glass fibre, 1880s parlour, steam train, amplifier hut, a phone in the dark). `lib/body.js` has a `kid` option.
