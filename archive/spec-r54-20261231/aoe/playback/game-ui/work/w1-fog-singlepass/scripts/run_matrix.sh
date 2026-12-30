#!/bin/bash
# W1-FOG-SINGLEPASS N=5 interleaved matrix, one fresh upstream + fresh Chrome per run, headless --disable-gpu, 6 s @frame1200.
#   oldoff    = old production 8907 (default, no fog)                    -> W5 baseline off arm
#   olddefault= w1-fog-fast-default candidate 19cefd45 (two drawImage)   -> previous default-on, same environment
#   default   = variants/fog-singlepass.js, NO query                     -> single multiply drawImage
# Already-completed runs (results/perf/<arm>-<i>.json) are skipped, never overwritten.
set -u
cd "$(dirname "$0")/.."
W=$(pwd)
ENVV="env -u NODE_USE_ENV_PROXY -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy -u NPM_CONFIG_PROXY -u npm_config_proxy NO_PROXY=127.0.0.1,54420,127.0.0.1,localhost"
N=${N:-5}
for i in $(seq 1 "$N"); do
  for arm in oldoff olddefault default; do
    case "$arm" in
      oldoff) app=app.production-8907.js; q='' ;;
      olddefault) app=base-default-19cefd45.js; q='' ;;
      default) app=variants/fog-singlepass.js; q='' ;;
    esac
    if [ -f "results/perf/$arm-$i.json" ]; then echo "[$(date +%H:%M:%S)] SKIP $arm-$i (exists)"; continue; fi
    echo "[$(date +%H:%M:%S)] START $arm-$i load=$(sysctl -n vm.loadavg | tr -d '{}')"
    $ENVV node scripts/bench-fog-fast.mjs --label "$arm-$i" --app "$app" --query "$q" > "logs/bench-$arm-$i.txt" 2>&1
    rc=$?
    echo "[$(date +%H:%M:%S)] END $arm-$i exit=$rc :: $(grep -E 'W5 .* trueMs/draw' "logs/bench-$arm-$i.txt" | tail -1)"
  done
done
echo ALL_DONE
