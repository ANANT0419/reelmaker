#!/bin/bash
# usage: map-stills.sh 0087   (map reels only) one still near the end of each shot -> out/stills-0087.jpg
# First run: python -m reelmaker.narrate episodes/0087-*.yaml   (needs scripts/get-models.sh once)
cd "$(git rev-parse --show-toplevel)" || exit 1
e=$1; f=$(ls episodes/$e-*.yaml)
ts=$(python3 -c "import json;t=json.load(open('work/$e/timeline.json'));print(' '.join(str(round(s['words'][-1]['e']-0.15,2)) for s in t['shots']))")
timeout 1500 python -m reelmaker.drain "$f" --still $ts || exit 1
python3 - "$e" <<'PY'
import glob, sys
from PIL import Image
e = sys.argv[1]
ims = [Image.open(f).convert("RGB").resize((270, 480)) for f in sorted(glob.glob(f"out/{e}-*/still-*.png"))]
c = Image.new("RGB", (270 * len(ims), 480))
for k, i in enumerate(ims): c.paste(i, (k * 270, 0))
c.save(f"out/stills-{e}.jpg"); print(len(ims), "stills")
PY
