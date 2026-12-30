#!/bin/bash
# usage: run_one.sh <label> <app-relative-to-workdir> [query] [ids]
set -e
W=/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w1-fog-fidelity
LABEL="$1"; APP="$2"; Q="$3"; IDS="$4"
[ "$Q" = "-" ] && Q=""
[ "$IDS" = "-" ] && IDS=""
PORT=${5:-54447}
cd "$W"
node scripts/serve-candidate.mjs $PORT http://127.0.0.1:54420 "$APP" > "shots/server-$LABEL.log" 2>&1 &
SP=$!
trap 'kill $SP 2>/dev/null || true' EXIT
for i in $(seq 1 50); do curl -s -o /dev/null "http://127.0.0.1:$PORT/" && break; sleep 0.2; done
mkdir -p "shots/$LABEL"
env -u NODE_USE_ENV_PROXY -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy -u NPM_CONFIG_PROXY -u npm_config_proxy -u NPM_CONFIG_HTTPS_PROXY -u npm_config_https_proxy NO_PROXY=127.0.0.1,localhost \
  node scripts/live_capture.mjs "$LABEL" scripts/specs18.json "http://127.0.0.1:$PORT" "$W/shots/$LABEL" "$IDS" "$Q" > "shots/capture-$LABEL.stdout" 2>&1
echo "capture $LABEL exit=$?"; tail -2 "shots/capture-$LABEL.stdout" || true
