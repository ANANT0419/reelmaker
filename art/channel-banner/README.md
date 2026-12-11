# YouTube channel banner options: "Anant Garg" (Dec 11)

Original art made from code (`make.py`, numpy + Pillow). No photos or third-party images. Each banner is 2560x1440 PNG,
and the name sits inside YouTube's 1546x423 centre safe area (the script asserts it).

| Option | Look | Name font |
|---|---|---|
| 1 Flow | dusk gradient (indigo → teal → peach) with thousands of fine flow lines | Inter ExtraLight, spaced caps |
| 2 Aurora | minimal night sky, soft aurora curtains, quiet horizon (also a no-text version) | Cormorant Garamond |
| 3 Ink | ink-wash mountain ridges in mist on warm paper, a small vermilion sun | Cormorant Garamond |
| 4 Geometric | soft translucent shapes in low light | Inter Light, spaced caps |

`preview-*.jpg` shows each one as TV (whole image), desktop band, tablet, mobile, and a mock channel page with a
round profile photo. To upload: YouTube Studio → Customisation → Branding → Banner image → Upload; check the crops there.

Fonts: Inter and Cormorant Garamond (both SIL Open Font Licence, Google Fonts). Rebuild:
`python make.py out FONTDIR` with CormorantGaramond[wght].ttf in FONTDIR (github.com/google/fonts, ofl/cormorantgaramond).
