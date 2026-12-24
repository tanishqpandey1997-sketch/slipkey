#!/bin/bash
# waits for the 3D frames, then makes the full film: 4K master and the 1080p web copy
cd "$(dirname "$0")"; V=../render/v
for i in $(seq 1 1080); do [ -f $V/f.done ] && ffprobe -v error $V/partB.mp4 2>/dev/null && break; sleep 5; done
[ -f $V/f.done ] || { echo "3D frames never finished"; exit 1; }
node render.mjs video film.html $V/partA1.mp4 --fps 24 --scale 2 --from 0 --to 198 --root .. & node render.mjs video film.html $V/partA2.mp4 --fps 24 --scale 2 --from 198 --to 396 --root .. & wait
printf "file 'partA1.mp4'\nfile 'partA2.mp4'\nfile 'partB.mp4'\n" > $V/list.txt
ffmpeg -y -v error -f concat -safe 0 -i $V/list.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "Slipkey launch film - 4K.mp4"
ffmpeg -y -v error -i "Slipkey launch film - 4K.mp4" -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../img/launch.mp4
ffmpeg -y -v error -ss 13.6 -i ../img/launch.mp4 -frames:v 1 -q:v 3 ../img/launch.jpg
ffprobe -v error -show_entries stream=codec_type,width,height,nb_frames,duration -of csv=p=0 "Slipkey launch film - 4K.mp4"; ls -lh *.mp4 ../img/launch.*
