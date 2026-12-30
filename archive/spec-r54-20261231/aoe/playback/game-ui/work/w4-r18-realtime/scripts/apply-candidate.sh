#!/usr/bin/env bash
# W4-R18 candidate apply (NOT auto-run by the probe work; lead decides when to apply).
# Usage: scripts/apply-candidate.sh            (apply candidate.patch to repo root, with backup + hash verification)
# Rolls production playback/game-ui/{server.mjs, public/app.js, public/index.html} forward to the candidate and adds
# playback/game-ui/public/realtime-audio.js. Does NOT restart the viewer service (lead owns :54420).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$WORK/../../../.." && pwd)"
cd "$ROOT"
PATCH="$WORK/candidate.patch"
sha() { shasum -a 256 "$1" | awk '{print $1}'; }
expect() { [ "$(sha "$1")" = "$2" ] || { echo "HASH MISMATCH $1: got $(sha "$1") expected $2" >&2; exit 1; }; }

# 1. baseline must be the exact current production (c6b32502 app.js)
expect playback/game-ui/public/app.js c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b
expect playback/game-ui/public/index.html a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd
expect playback/game-ui/server.mjs 8f03040b2b5fdde6fab3fc526b6232a06b1b4ba9aaa4659382e5a10e7d307c49
[ -e playback/game-ui/public/realtime-audio.js ] && { echo "refuse: playback/game-ui/public/realtime-audio.js already exists" >&2; exit 1; }

# 2. data prerequisites (already in workspace, untouched by the patch)
[ -f playback/game-ui/work/w4-r18-realtime/audio-data/audio-plan.json ] || { echo "missing audio-plan.json" >&2; exit 1; }
n=$(ls playback/game-ui/public/audio/sfx/*.wav 2>/dev/null | wc -l | tr -d ' '); [ "$n" = "324" ] || { echo "expected 324 sfx wavs, found $n" >&2; exit 1; }

# 3. dry-run then backup
patch -p1 --dry-run --forward --batch < "$PATCH" >/dev/null
BK="$WORK/backups/apply-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$BK/public"
cp -p playback/game-ui/server.mjs "$BK/server.mjs"
cp -p playback/game-ui/public/app.js "$BK/app.js"
cp -p playback/game-ui/public/index.html "$BK/index.html"
echo "backup: $BK"

restore() {
  cp -p "$BK/server.mjs" playback/game-ui/server.mjs
  cp -p "$BK/app.js" playback/game-ui/public/app.js
  cp -p "$BK/index.html" playback/game-ui/public/index.html
  rm -f playback/game-ui/public/realtime-audio.js
  echo "restored baseline from $BK" >&2
}

# 4. apply + verify candidate hashes (rollback on any mismatch)
if patch -p1 --forward --batch < "$PATCH"; then
  ok=1
  for pair in "playback/game-ui/server.mjs:4d2df7f06418047fe6b6d68486d6dff9017ea2e3ff3f5a740cabadb6fd5d1430" \
              "playback/game-ui/public/app.js:bc93566718010b229968aa3419e8c351248b1166b762499608353364a9001339" \
              "playback/game-ui/public/index.html:56eefa14ee25a5b6b3f8116c36dec3a1227563d1f3d26f7fdbf5761fe6b93b17" \
              "playback/game-ui/public/realtime-audio.js:3f72d5cdae71c6fed7a10c95362910eda82023f31706bfc5be123addc5335745"; do
    f="${pair%%:*}"; h="${pair##*:}"; [ "$(sha "$f")" = "$h" ] || { echo "candidate hash mismatch $f" >&2; ok=0; }
  done
  if [ "$ok" = 1 ]; then
    echo "APPLIED OK. candidate on disk. Next (lead): restart the :54420 viewer service, then verify GET /realtime-audio.js 200, GET /realtime/audio-plan.json 200, GET /audio/sfx/0x32d03351.wav 200."
    echo "Rollback: scripts/rollback-candidate.sh $BK"
    exit 0
  fi
  restore
else
  restore
fi
echo "APPLY FAILED (rolled back)" >&2; exit 1
