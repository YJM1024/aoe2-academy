#!/bin/bash
# W5-R19 HEADLESS-ONLY repeatability runs (base-2, opt2-2; all 18 anchors; same flags as anchors-base/anchors-opt2).
# anchors.mjs hard-codes --headless=new and refuses to spawn otherwise.
cd "$(dirname "$0")/.." || exit 1
for spec in "base-2:snapshot/app.js" "opt2-2:variants/app.opt2-cellcache.js"; do
  name="${spec%%:*}"; app="${spec##*:}"
  label="anchors-${name}"
  echo "=== $(date +%H:%M:%S) start $label app=$app"
  node scripts/anchors.mjs --mode headless --label "$label" --app "$app" --select --outdir "shots/anchors-${name}" > "logs/$label.log" 2>&1
  echo "=== $(date +%H:%M:%S) done $label rc=$? load=$(uptime | sed 's/.*load averages: //')"
  tail -3 "logs/$label.log"
done
echo ANCHORS_HEADLESS_REPEAT_DONE
