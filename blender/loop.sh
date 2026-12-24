#!/bin/bash
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b -P phone.py -- anim 1600 900 24 ../render/w 1 >../render/log-w.txt 2>&1; $B -b -P phone.py -- anim 720 1480 24 ../render/m 1 >../render/log-m.txt 2>&1; touch ../render/anim.done
