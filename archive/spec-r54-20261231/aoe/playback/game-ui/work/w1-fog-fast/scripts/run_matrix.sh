#!/bin/bash
# W1-FOG-FAST N=5 interleaved matrix: off (production) / fastlive (candidate) / oldlive (production opt-in) per round.
set -u
cd "$(dirname "$0")/.."
W=$(pwd)
ENVV="env -u NODE_USE_ENV_PROXY -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy -u NPM_CONFIG_PROXY -u npm_config_proxy NO_PROXY=127.0.0.1,localhost"
N=${N:-5}
for i in $(seq 1 "$N"); do
  for arm in off fastlive oldlive; do
    case "$arm" in
      off) app=app.production-8907.js; q='' ;;
      fastlive) app=variants/fog-fast.js; q='?fog=live' ;;
      oldlive) app=app.production-8907.js; q='?fog=live' ;;
    esac
    extra=""
    if [ "$i" = "1" ] && [ "$arm" != "oldlive" ]; then extra="--shot $W/shots/bench-$arm.png"; fi
    echo "[$(date +%H:%M:%S)] START $arm-$i load=$(sysctl -n vm.loadavg | tr -d '{}')"
    # shellcheck disable=SC2086
    $ENVV node scripts/bench-fog-fast.mjs --label "$arm-$i" --app "$app" --query "$q" $extra > "logs/bench-$arm-$i.txt" 2>&1
    echo "[$(date +%H:%M:%S)] END $arm-$i exit=$? :: $(grep -E 'W5 .* trueMs/draw' "logs/bench-$arm-$i.txt" | tail -1)"
  done
done
echo ALL_DONE
