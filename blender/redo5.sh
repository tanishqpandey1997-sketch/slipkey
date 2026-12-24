#!/bin/bash
# shot 5 again with the phone screen lifted clear of the glass, then the full film
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; V=../render/v; O=$V/r5; mkdir -p $O
for k in 0 1 2; do $B -b -P launch.py -- s5 2560 1440 32 $O $((272+k)) 396 3 > $V/r5$k.log 2>&1 & done; wait
[ $(ls $O/s5-*.png | wc -l) -eq 124 ] || { echo "frames missing"; exit 1; }
cp $O/s5-*.png $V/f/; cd ../video
node render.mjs video film.html $V/partA1.mp4 --fps 24 --scale 2 --from 0 --to 198 --root .. | grep -a MISSING &
node render.mjs video film.html $V/partA2.mp4 --fps 24 --scale 2 --from 198 --to 396 --root .. | grep -a MISSING & wait
node render.mjs video film.html $V/partB.mp4 --fps 24 --scale 2 --from 396 --root .. | grep -a MISSING
bash join.sh
