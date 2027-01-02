#!/bin/bash
# The Mac's part of mac3d.yml. Prints times only: this repo's logs are public. Run from the public repo, with the private one in ./private.
set -eo pipefail
R=$1;P=$PWD/private;L=$REEL_WORK/$R/log.txt;mkdir -p "$REEL_WORK/$R" "$REEL_TOOLS"
pip install -q --disable-pip-version-check numpy scipy soundfile pyyaml
V="three@0.188.0 playwright@1.63.0";[ "$(cat "$REEL_TOOLS/have" 2>/dev/null)" = "$V" ]||{ npm i --silent --prefix "$REEL_TOOLS" $V;"$REEL_TOOLS/node_modules/.bin/playwright" install chromium >/dev/null;echo "$V">"$REEL_TOOLS/have";}
# frames of the same version are kept, so a render that was cut off carries on; anything new in the reel starts afresh
K=$(git -C "$P" rev-parse HEAD)-$(git rev-parse HEAD);[ "$(cat "$REEL_WORK/$R/key" 2>/dev/null)" = "$K" ]||rm -rf "$REEL_WORK/$R/frames";echo "$K">"$REEL_WORK/$R/key"
t=$(date +%s);if ! nice -n 10 python "$P/reels3d/kit/make.py" full "$R" >"$L" 2>&1;then echo "failed; the log is in the private repo";bad=1;fi
echo "took $(( ($(date +%s)-t)/60 )) min"|tee -a "$L";grep -h "drawn by" "$REEL_WORK/$R"/frames/log* 2>/dev/null|sort -u|tee -a "$L"||true;grep -hE "^[0-9]+ frames" "$REEL_WORK/$R"/frames/log0|tee -a "$L"||true
if [ -z "$bad" ];then mkdir -p ~/Movies/Reels;cp "$REEL_WORK/$R/full.mp4" ~/Movies/Reels/"$R.mp4";fi
# hand it over: one commit on its own branch of the private repo, film in parts under GitHub's size limit
cd "$P";git checkout -q --orphan "night-$R";git rm -rfq --cached .;rm -rf handover;mkdir handover;cp "$L" handover/log.txt
if [ -z "$bad" ];then split -b 45000000 "$REEL_WORK/$R/full.mp4" handover/full.;split -b 45000000 "$REEL_WORK/$R/watch.mp4" handover/watch.;(cd "$REEL_WORK/$R"&&shasum -a 256 full.mp4 watch.mp4)>handover/sums;cp "$REEL_WORK/$R/frames/cuts.json" handover/;fi
git add -f handover;git -c user.name=night -c user.email=night@localhost commit -qm "night render $R (temporary)";git push -qf origin "HEAD:refs/heads/night/$R"
[ -z "$bad" ]&&rm -rf "$REEL_WORK/$R/frames";echo "handed over";[ -z "$bad" ]
