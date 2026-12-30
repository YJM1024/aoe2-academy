#!/bin/bash
# W1-R8-PERF: exploratory attribution arms, run AFTER the 14 primary runs. Not part of the gate.
set -uo pipefail
WORK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$WORK" || exit 2
run() { # label query
  local label="$1" query="$2"
  echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] DIAG START $label query=$query load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/diag-window.log
  scripts/run_one.sh "$label" candidate "$query" > "logs/${label}.log" 2>&1
  local rc=$?
  echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] DIAG END   $label rc=$rc load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/diag-window.log
  grep -h '^W5 r8-' "logs/${label}.log"
  return $rc
}
run r8-diag-softonly-r1 '?grade=off'
run r8-diag-softonly-r2 '?grade=off'
run r8-diag-gradeonly-r1 '?soft=0'
run r8-diag-gradeonly-r2 '?soft=0'
run r8-diag-rollback-r1 '?grade=off&soft=0'
echo "[$(date '+%Y-%m-%dT%H:%M:%S%z')] DIAG DONE load=$(uptime | sed 's/.*load averages: //')" | tee -a logs/diag-window.log
