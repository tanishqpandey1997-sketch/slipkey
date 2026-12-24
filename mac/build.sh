#!/bin/bash
# build.sh [test]: makes mac/out/Slipkey.app for Apple and Intel Macs, and Slipkey.dmg. "test" makes a self-checking copy instead.
set -e; cd "$(dirname "$0")"; N=${1:-out}; A=$N/Slipkey.app/Contents; mkdir -p $A/MacOS $A/Resources/web $N/icon.iconset
[ -f icon.png ] || node icon.mjs "$PWD"
for s in 16 32 128 256 512; do sips -z $s $s icon.png --out $N/icon.iconset/icon_${s}x$s.png >/dev/null; sips -z $((s*2)) $((s*2)) icon.png --out $N/icon.iconset/icon_${s}x$s@2x.png >/dev/null; done; iconutil -c icns $N/icon.iconset -o $A/Resources/AppIcon.icns
cp ../app/{index.html,app.css,app.js,checks.js,words.js,slip-pad.js,icon.svg,icon-180.png,tick.svg,icon-192.png,icon-512.png,app.webmanifest} $A/Resources/web/; cp ../brand/mark.svg $A/Resources/menu.svg; cp Info.plist $A/
D=; [ "$N" = test ] && D="-D TEST" && plutil -replace CFBundleIdentifier -string app.vercel.slipkey.test $A/Info.plist
for a in arm64 x86_64; do swiftc -O -swift-version 5 $D -target $a-apple-macos13.0 main.swift -o $N/$a & done; wait
lipo -create $N/arm64 $N/x86_64 -output $A/MacOS/Slipkey; codesign --force --sign - --entitlements Slipkey.entitlements --options runtime $N/Slipkey.app; codesign --verify --strict $N/Slipkey.app
[ "$N" = test ] || { mkdir -p $N/dmg; ditto $N/Slipkey.app $N/dmg/Slipkey.app; ln -sfn /Applications $N/dmg/Applications; hdiutil create -quiet -ov -volname Slipkey -srcfolder $N/dmg -format UDZO $N/Slipkey.dmg; }
echo built $N
