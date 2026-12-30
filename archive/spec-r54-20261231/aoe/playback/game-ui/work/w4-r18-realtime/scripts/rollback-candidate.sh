#!/usr/bin/env bash
# W4-R18 candidate rollback. Usage: scripts/rollback-candidate.sh [backup-dir-from-apply]
# Without an argument uses the newest backups/apply-* directory.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$WORK/../../../.." && pwd)"
cd "$ROOT"
BK="${1:-}"
if [ -z "$BK" ]; then BK="$(ls -dt "$WORK"/backups/apply-* 2>/dev/null | head -1)"; fi
[ -n "$BK" ] && [ -f "$BK/server.mjs" ] && [ -f "$BK/app.js" ] && [ -f "$BK/index.html" ] || { echo "no usable backup dir (got '$BK')" >&2; exit 1; }
cp -p "$BK/server.mjs" playback/game-ui/server.mjs
cp -p "$BK/app.js" playback/game-ui/public/app.js
cp -p "$BK/index.html" playback/game-ui/public/index.html
rm -f playback/game-ui/public/realtime-audio.js
sha() { shasum -a 256 "$1" | awk '{print $1}'; }
[ "$(sha playback/game-ui/server.mjs)" = 8f03040b2b5fdde6fab3fc526b6232a06b1b4ba9aaa4659382e5a10e7d307c49 ]
[ "$(sha playback/game-ui/public/app.js)" = c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b ]
[ "$(sha playback/game-ui/public/index.html)" = a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd ]
echo "ROLLED BACK to baseline c6b32502 from $BK. Restart the :54420 viewer service (lead) to load the restored files."
