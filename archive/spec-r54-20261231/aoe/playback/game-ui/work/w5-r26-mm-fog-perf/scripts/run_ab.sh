#!/bin/bash
# Interleaved A/B perf rounds: base (4818bdd9) vs v3-final candidate. Same bench-final.mjs method as R25 N=9.
# Usage: scripts/run_ab.sh 3   (number of rounds; each round = base then v3, alternating order by round)
set -u
cd "$(dirname "$0")/.." || exit 1
for v in HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy NO_PROXY no_proxy NODE_USE_ENV_PROXY; do unset $v; done
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_USE_ENV_PROXY=0
ROUNDS=${1:-3}
LOG=logs/ab-run.log
for i in $(seq 4 5); do
  for v in base v3; do
    if [ "$v" = base ]; then app="$PWD/snapshot-base/app.js"; lab="ab-r$i-base"; else app="$PWD/variants/v3-final.js"; lab="ab-r$i-v3"; fi
    l=$(sysctl -n vm.loadavg)
    echo "$(date '+%F %T') $lab load=$l" | tee -a "$LOG"
    node scripts/bench-final.mjs --label "$lab" --app "$app" --frame 1200 --playMs 6000 > "logs/$lab.log" 2>&1
    echo "$lab rc=$? $(grep '^W5 ' "logs/$lab.log" | cut -c1-260)" | tee -a "$LOG"
  done
done
echo ALLDONE | tee -a "$LOG"
