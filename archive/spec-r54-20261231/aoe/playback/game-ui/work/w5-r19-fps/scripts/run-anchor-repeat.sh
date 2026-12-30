#!/bin/bash
# W5-R19 repeatability experiment: base x2 + opt2 x2, fixed sRGB color profile, subset anchors (with selection shots).
# Headless=new only; same base flags as bench-gpu.mjs plus --force-color-profile=srgb (stabilises screenshot colour transform).
cd "$(dirname "$0")/.." || exit 1
export W5R19_RUN="${W5R19_RUN:-srgb}"
EXTRA="--force-color-profile=srgb"
ONLY="${ONLY:-hd-01,hd-07,hd-12,hd-14}"
for spec in "base-1:snapshot/app.js" "opt2-1:variants/app.opt2-cellcache.js" "base-2:snapshot/app.js" "opt2-2:variants/app.opt2-cellcache.js"; do
  name="${spec%%:*}"; app="${spec##*:}"
  label="anchor-${W5R19_RUN}-${name}"
  echo "=== $(date +%H:%M:%S) start $label app=$app"
  node scripts/anchors.mjs --label "$label" --app "$app" --only "$ONLY" --select --extra-flags "$EXTRA" --outdir "shots/anchors-$label" > "logs/$label.log" 2>&1
  echo "=== $(date +%H:%M:%S) done  $label rc=$? load=$(uptime | sed 's/.*load averages: //')"
  tail -4 "logs/$label.log"
done
echo ANCHOR_REPEAT_DONE
