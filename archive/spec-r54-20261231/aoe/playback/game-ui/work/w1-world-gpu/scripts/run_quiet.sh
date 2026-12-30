#!/bin/bash
# W1-WORLD-GPU: pre-registered N=7 interleaved pairs in fixed order (odd rounds base->cand, even cand->base).
set -uo pipefail
WORK="$(cd "$(dirname "$0")/.." && pwd)"; cd "$WORK" || exit 2
run(){ local label="$1" app="$2"; echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] START $label ($app) load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/quiet-window.log; scripts/run_one.sh "$label" "$app" > "logs/${label}.log" 2>&1; local rc=$?; echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] END $label rc=$rc load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/quiet-window.log; return $rc; }
for r in 1 2 3 4 5 6 7; do
  if [ $((r % 2)) -eq 1 ]; then run gpu2-base-r$r snapshot/app.js; run gpu2-cand-r$r variants/gpu-fogfold.js; else run gpu2-cand-r$r variants/gpu-fogfold.js; run gpu2-base-r$r snapshot/app.js; fi
done
echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] QUIET DONE load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/quiet-window.log
ls -1 results/perf/gpu-{base,cand}-r*.json | wc -l
