#!/bin/bash
# Gate 3 baseline: fresh isolated c6b32502 server (port 0) + SAME live_capture on the 18 reference cameras.
set -u
for v in HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NO_PROXY no_proxy NODE_USE_ENV_PROXY; do unset $v; done
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_USE_ENV_PROXY=0
W=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w5-r16-ooggate
ISO=$W/isolated-base/playback/game-ui
LOG=$W/logs/capture-base-server.log
rm -f "$LOG" "$W/results/isolated-server-capture-base.port"
node "$ISO/server.mjs" --port 0 >"$LOG" 2>&1 &
SPID=$!
trap 'kill $SPID 2>/dev/null || true; wait $SPID 2>/dev/null || true' EXIT
PORT=""
for i in $(seq 1 100); do PORT=$(grep -oE 'http://127\.0\.0\.1:[0-9]+/' "$LOG" | head -1 | grep -oE '[0-9]+/$' | tr -d '/'); [ -n "$PORT" ] && break; sleep 0.2; done
[ -z "$PORT" ] && { echo 'server did not start'; cat "$LOG"; exit 1; }
echo "$PORT" > "$W/results/isolated-server-capture-base.port"
echo "isolated baseline server pid=$SPID port=$PORT"
echo "served app.js sha: $(curl -s http://127.0.0.1:$PORT/app.js | shasum -a 256 | cut -d' ' -f1)"
SMOKE_CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" node "$W/scripts/live_capture.mjs" base "$W/scripts/specs18.json" "http://127.0.0.1:$PORT" "$W/shots/live18-base"
RC=$?
echo "capture rc=$RC"; tail -4 "$W/scripts/capture-base.log"
exit $RC
