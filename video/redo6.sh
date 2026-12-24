#!/bin/bash
# shot 6 (the four wins) at full quality, then the last part of the film, then join
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; V=../render/v; rm -f $V/f/s6-*.png
$B -b -P ../blender/launch.py -- s6 2560 1440 32 $V/f 428 566 > $V/f6.log 2>&1
[ $(ls $V/f/s6-*.png | wc -l) -eq 138 ] || { echo "frames missing"; tail -5 $V/f6.log; exit 1; }
node render.mjs video film.html $V/partB.mp4 --fps 24 --scale 2 --from 396 --root .. | tail -2
bash join.sh; echo REDO6 DONE
