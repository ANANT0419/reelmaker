# YouTube channel banner options: "Anant Garg" (Dec 11)

Original art made from code (`make.py`, numpy + Pillow). No photos or third-party images. Each banner is 2560x1440 PNG,
and the name sits inside YouTube's 1546x423 centre safe area (the script asserts it).

| Option | Look | Name font |
|---|---|---|
| 1 Flow | dusk gradient (indigo → teal → peach) with thousands of fine flow lines | Inter ExtraLight, spaced caps |
| 2 Aurora | minimal night sky, soft aurora curtains, quiet horizon (also a no-text version) | Cormorant Garamond |
| 3 Ink | ink-wash mountain ridges in mist on warm paper, a small vermilion sun | Cormorant Garamond |
| 4 Geometric | soft translucent shapes in low light | Inter Light, spaced caps |
| **Round 2** (owner, Dec 12: spiritual, in the feeling of Isha; "the monk who mastered the Ferrari": stillness + drive) | | |
| 5 Stillness | light trails of speed (crimson to amber) streaming around a calm golden centre where the name sits | Inter ExtraLight, spaced caps |
| 6 Dawn | a meditator in silhouette on a hilltop, the rising sun behind his head, layered hills | Cormorant Garamond |
| 7 Flame | a single oil lamp between ANANT and GARG, warm glow on dark maroon | Cormorant Garamond caps |

Round 2 is inspired by the feeling only: no Isha logo, no likeness of Sadhguru or anyone, no copy of the Dhyanalinga
(their trademarks and a real person's likeness). The meditator is a generic figure drawn from simple shapes (`make2.py`).

`preview-*.jpg` shows each one as TV (whole image), desktop band, tablet, mobile, and a mock channel page with a
round profile photo. To upload: YouTube Studio → Customisation → Branding → Banner image → Upload; check the crops there.

Fonts: Inter and Cormorant Garamond (both SIL Open Font Licence, Google Fonts). Rebuild:
`python make.py out FONTDIR` with CormorantGaramond[wght].ttf in FONTDIR (github.com/google/fonts, ofl/cormorantgaramond).

## Round 3 (owner, Dec 12: "very creative", Harari-trilogy-cover spirit, past / present / future + yoga and meditation)
**8 The fingerprint of time** (`make3.py`): a seated meditator at the centre; the ridges of a vast fingerprint ripple
out from him across the banner, ochre and pigment-dotted on the left (the past), calm luminous gold around him (the
present), cyan dashes and glowing data nodes on the right (the future). ANANT sits on the past side, GARG on the future.
Two palettes: `dawn` (dark, glowing) and `ink` (light paper, book-cover feel); each also without text.
The ridges are anti-aliased level lines of a smoothed distance field around the figure, so they stay buttery at full size.

## Round 4 (owner, Dec 12: "take inspiration from this", a split painted figure in saffron and deep blue)
**9 Two halves** (`make4.py`): the idea of the reference (one being split down the middle, swapped complementary
colours, raw painterly texture), redrawn as original art: a meditating ascetic, bust, the monk on the left (saffron,
eye closed, rudraksha mala) and the master on the right (deep blue, eye open, crescent in the hair, white beads),
on a brushed navy | vermilion ground with a glowing seam. ANANT in saffron on the blue side, GARG in blue on the red.
Not a copy of the reference painting and not a depiction of a specific deity's likeness. Also without text.
