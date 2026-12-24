#!/bin/bash
# deploy.sh <site host>: copies only what the site needs into slipkey/, then puts it live on Vercel
set -e; cd "$(dirname "$0")"; mkdir -p slipkey/img
rsync -a app slipkey/; cp site.css site.js tokens.css slipkey/; sed "s#https://SITE#https://$1#" index.html > slipkey/index.html
for f in close.webp trio.webp hero.jpg hero.mp4 hero-tall.jpg hero-tall.mp4 set.jpg set.mp4 set-tall.jpg set-tall.mp4 launch.jpg launch.mp4 launch.vtt p-camera.webp p-lock.webp p-handset.webp p-shell.webp get-mac.webp get-phone.webp keys-software.webp keys-people.webp; do cp img/$f slipkey/img/; done
mkdir -p slipkey/download; if [ -f mac/out/Slipkey.dmg ]; then cp mac/out/Slipkey.dmg slipkey/download/; fi
cat > slipkey/vercel.json <<'J'
{"trailingSlash":true,"headers":[{"source":"/(.*)","headers":[{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"},{"key":"Permissions-Policy","value":"camera=(), microphone=(), geolocation=()"}]},{"source":"/app/sw.js","headers":[{"key":"Cache-Control","value":"no-cache"}]}]}
J
cd slipkey; [ -n "$2" ] || vercel deploy --prod --yes
