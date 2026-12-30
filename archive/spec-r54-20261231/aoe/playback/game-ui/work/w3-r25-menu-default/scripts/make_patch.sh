#!/bin/sh
# W3-R25: build the R24 -> R25 candidate patch (text files only; the 9 original UI textures are added as new files in public/mainmenu/).
set -e
W="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$W/w3-r25-menu-default-r24.patch"
: > "$OUT"
for pair in "public/app.js:app.js" "public/app.css:app.css" "public/index.html:index.html" "server.mjs:server.mjs"; do
  dst="${pair%%:*}"; src="${pair##*:}"
  diff -u --label "a/playback/game-ui/$dst" --label "b/playback/game-ui/$dst" "$W/base/$src" "$W/candidate/$dst" >> "$OUT" || true
done
wc -l "$OUT"
