#!/bin/bash
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender
for n in camera lock handset shell; do $B -b -P props.py -- $n 1100 1100 64 ../render/p/$n.png; ffmpeg -y -v error -i ../render/p/$n.png -q:v 3 ../img/p-$n.jpg; done
touch ../render/props.done
$B -b -P props.py -- film 1600 900 24 ../render/fw 1 0 144; $B -b -P props.py -- film 720 1480 24 ../render/fm 1 0 144
E="-c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -movflags +faststart -an"
ffmpeg -y -v error -framerate 24 -i ../render/fw/%04d.png $E ../img/set.mp4; ffmpeg -y -v error -framerate 24 -i ../render/fm/%04d.png $E ../img/set-tall.mp4
ffmpeg -y -v error -i ../render/fw/0000.png -q:v 3 ../img/set.jpg; ffmpeg -y -v error -i ../render/fm/0000.png -q:v 3 ../img/set-tall.jpg; touch ../render/set.done
