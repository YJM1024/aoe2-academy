#!/bin/bash
# W1-R8-PERF: execute the pre-registered 7 interleaved pairs in the exact pre-registered order.
# Order is fixed in results/perf-gate-preregistration.json (odd rounds base->cand, even rounds cand->base).
set -uo pipefail
WORK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$WORK" || exit 2
run() { # label arm
  local label="$1" arm="$2"
  echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] START $label ($arm) load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/primary-window.log
  scripts/run_one.sh "$label" "$arm" > "logs/${label}.log" 2>&1
  local rc=$?
  echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] END   $label rc=$rc load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/primary-window.log
  tail -n 2 "logs/${label}.log"
  return $rc
}
# round 1: base -> cand
run r8-base-r1 baseline; run r8-cand-r1 candidate
# round 2: cand -> base
run r8-cand-r2 candidate; run r8-base-r2 baseline
# round 3: base -> cand
run r8-base-r3 baseline; run r8-cand-r3 candidate
# round 4: cand -> base
run r8-cand-r4 candidate; run r8-base-r4 baseline
# round 5: base -> cand
run r8-base-r5 baseline; run r8-cand-r5 candidate
# round 6: cand -> base
run r8-cand-r6 candidate; run r8-base-r6 baseline
# round 7: base -> cand
run r8-base-r7 baseline; run r8-cand-r7 candidate
echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] PRIMARY DONE load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/primary-window.log
ls -1 results/perf/r8-*.json | wc -l
