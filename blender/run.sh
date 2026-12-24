#!/bin/bash
# finals, then the two hero loops
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; r(){ $B -b -P phone.py -- "$@" >>../render/log.txt 2>&1; }
r hero 1280 720 32 ../render/t-hero.png; r hero 540 1110 32 ../render/t-tall.png; r close 1280 720 32 ../render/t-close.png; touch ../render/drafts.done
r trio 2400 1350 128 ../render/trio.png; r close 2000 1250 128 ../render/close.png; touch ../render/stills.done
[ -f ../render/hold ] && exit
r anim 1920 1080 40 ../render/w 1; r anim 780 1604 40 ../render/m 1; touch ../render/anim.done
