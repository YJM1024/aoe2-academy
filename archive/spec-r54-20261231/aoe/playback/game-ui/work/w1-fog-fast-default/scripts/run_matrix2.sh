#!/bin/bash
# W1-FOG-FAST-DEFAULT run2: stability confirmation after primary matrix (independent fresh Chrome + upstream per run).
# Supplementary repeat (diagnostic, not the pre-registered matrix): default-only, 5 fresh runs, new label prefix default2.
# Goal: check whether the default-4 anomaly (only 3 playing draws) reproduces. Control distribution already in primary matrix.
# Bench writes itself into results/perf/default2-i.json and results/perf/oldoff2-i.json (bench derives out from --label).
set -u
cd "$(dirname "$0")/.."
W=$(pwd)
ENVV="env -u NODE_USE_ENV_PROXY -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy -u NPM_CONFIG_PROXY -u npm_config_proxy NO_PROXY=127.0.0.1,localhost"
N=${N:-5}
for i in $(seq 1 "$N"); do
  for arm in default2; do
    app=variants/fog-fast-default.js; q=''
    echo "[$(date +%H:%M:%S)] START $arm-$i load=$(sysctl -n vm.loadavg | tr -d '{}')"
    # shellcheck disable=SC2086
    $ENVV node scripts/bench-fog-fast.mjs --label "$arm-$i" --app "$app" --query "$q" > "logs/bench-$arm-$i.txt" 2>&1
    echo "[$(date +%H:%M:%S)] END $arm-$i exit=$? :: $(grep -E 'W5 .* trueMs/draw' "logs/bench-$arm-$i.txt" | tail -1)"
  done
done
echo ALL_DONE
