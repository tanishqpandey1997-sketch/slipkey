#!/bin/bash
# try.sh "<shot> <first> <last> <step>" ... : quick test frames into render/v/t
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p ../render/v/t
for s in "$@"; do set -- $s; rm -f ../render/v/t/$1-*.png; $B -b -P launch.py -- $1 ${W:-800} ${HH:-450} ${SP:-16} ../render/v/t $2 $3 $4 > ../render/v/$1.log 2>&1 & done; wait
grep -hE "Error|line " ../render/v/*.log | tail
