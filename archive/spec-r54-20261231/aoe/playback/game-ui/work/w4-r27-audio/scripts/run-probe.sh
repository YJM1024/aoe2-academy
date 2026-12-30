#!/usr/bin/env bash
# W4-R27 probe runner: headless Chrome (private profile, null sink) + the 3 isolated servers.
# Prereq: the three servers already listening (54501 control, 54502 candidate/legacy, 54503 candidate/promote).
# This script ONLY starts/stops its own headless Chrome on W4_CDP_PORT (default 9351) with a private profile.
set -u
W="$(cd "$(dirname "$0")/.." && pwd)"
NODE="${NODE:-/Users/yangjunmin/.local/bin/node}"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CDP_PORT="${W4_CDP_PORT:-9351}"
PROFILE="$W/chrome-profile"
LOG="$W/logs/probe-r27-chrome.log"
export W4_CDP_PORT="$CDP_PORT"
for p in 54501 54502 54503; do
  if ! lsof -nP -iTCP:"$p" -sTCP:LISTEN >/dev/null 2>&1; then echo "server on $p is not listening"; exit 2; fi
done
if lsof -nP -iTCP:"$CDP_PORT" -sTCP:LISTEN >/dev/null 2>&1; then echo "CDP port $CDP_PORT already in use"; exit 2; fi
mkdir -p "$PROFILE"
"$CHROME" --headless=new --remote-debugging-port="$CDP_PORT" --user-data-dir="$PROFILE" \
  --disable-audio-output --no-first-run --disable-background-timer-throttling \
  --disable-backgrounding-occluded-windows --disable-renderer-backgrounding \
  --window-size=1440,900 about:blank > "$LOG" 2>&1 &
CHROME_PID=$!
cleanup() { kill "$CHROME_PID" 2>/dev/null; pkill -f "user-data-dir=$PROFILE" 2>/dev/null; }
trap cleanup EXIT
for i in $(seq 1 60); do
  if curl -s "http://127.0.0.1:$CDP_PORT/json/version" >/dev/null 2>&1; then break; fi
  sleep 0.5
done
curl -s "http://127.0.0.1:$CDP_PORT/json/version" | head -c 200; echo
"$NODE" "$W/scripts/probe-r27.mjs" 2>&1 | tee "$W/logs/probe-r27.log"
rc=${PIPESTATUS[0]}
cleanup
trap - EXIT
if [ "$rc" -eq 0 ]; then "$NODE" "$W/scripts/analyze-r27.mjs" 2>&1 | tee "$W/logs/analyze-r27.log"; "$NODE" "$W/scripts/tables-r27.mjs"; fi
exit "$rc"
