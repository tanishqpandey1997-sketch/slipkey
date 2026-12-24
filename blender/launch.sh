#!/bin/bash
cd "$(dirname "$0")"; B=/Applications/Blender.app/Contents/MacOS/Blender; O=../render/v/f; R="2560 1440 32"
$B -b -P launch.py -- s23 $R $O 60 220 >../render/v/f23.log 2>&1; $B -b -P launch.py -- s1 $R $O 0 73 >../render/v/f1.log 2>&1
$B -b -P launch.py -- s4 $R $O 212 290 >../render/v/f4.log 2>&1; $B -b -P launch.py -- s5 $R $O 272 396 >../render/v/f5.log 2>&1; touch ../render/v/f.done
