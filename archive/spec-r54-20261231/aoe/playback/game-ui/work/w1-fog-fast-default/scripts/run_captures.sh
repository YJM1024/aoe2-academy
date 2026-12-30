#!/bin/bash
# W1-FOG-FAST-DEFAULT 18-ref visual captures via isolated preview server http://127.0.0.1:54432 (variant app.js).
# defaultlive=no query, defaultexplicit=?fog=live, defaultoff=?fog=off, defaultlegacy=?fog=legacy,
# defaultfit=?fog=fit, defaultp1=?fogp=p1.
set -u
cd "$(dirname "$0")/.."
W=$(pwd)
ENVV="env -u NODE_USE_ENV_PROXY -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy -u NPM_CONFIG_PROXY -u npm_config_proxy NO_PROXY=127.0.0.1,localhost"
ORIGIN=http://127.0.0.1:54432
run() {
  name=$1; query=$2
  echo "[$(date +%H:%M:%S)] CAPTURE $name query='$query'"
  $ENVV node scripts/live_capture.mjs "$name" scripts/specs18.json "$ORIGIN" "$W/shots" "" "$query" > "logs/cap-$name.out" 2>&1
  echo "[$(date +%H:%M:%S)] END $name exit=$?"
}
run defaultlive ''
run defaultexplicit 'fog=live'
run defaultoff 'fog=off'
run defaultlegacy 'fog=legacy'
run defaultfit 'fog=fit'
run defaultp1 'fogp=p1'
echo CAPTURES_DONE
