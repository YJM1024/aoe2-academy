#!/bin/bash
# W1-R28 postproc gate: 1 round each (non-gate, advisory): default vs ?cc=1 vs ?vig=1 vs ?cc=1&vig=1.
# Same bench-final.mjs as w5-r26-perf (copied), --app points to snapshots; snapshot/ holds the default app.js (dec0de0c...) + identical css/index/ui-fonts.
set -u
cd "$(dirname "$0")/.." || exit 1
for spec in "default:" "cc1:?cc=1" "vig1:?vig=1" "cc1vig1:?cc=1&vig=1"; do
  label="${spec%%:*}"; q="${spec#*:}"
  app="$PWD/snapshot-base/app.js"
  if [ "$label" != "default" ]; then app="$PWD/snapshot-new/app.js"; fi
  echo "=== $label query='$q' app=$app load=$(sysctl -n vm.loadavg)"
  node scripts/bench-final.mjs --label "r28pp-$label-r1" --app "$app" --query "$q" --frame 1200 --playMs 6000 > "logs/perf-$label.log" 2>&1
  echo "rc=$? label=$label"
  grep -h '^W5 ' "logs/perf-$label.log" | tail -1
done
