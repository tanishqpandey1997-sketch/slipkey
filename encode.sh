#!/bin/bash
# turns the rendered frames into the two hero films and their first-frame pictures
cd "$(dirname "$0")"
for p in "w hero" "m hero-tall"; do set -- $p; ffmpeg -v error -y -framerate 24 -i render/$1/%04d.png -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -movflags +faststart img/$2.mp4; ffmpeg -v error -y -i render/$1/0000.png -q:v 2 img/$2.jpg; done; ls -la img
