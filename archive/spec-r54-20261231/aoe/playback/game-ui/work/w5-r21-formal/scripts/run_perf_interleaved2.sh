#!/bin/bash
# W5-R21 perf part 2: remaining runs after r21-prod-1 / r21-stock-1 (which ran WITH --pixels 1200,1800).
# Perf measurement flags are identical to part 1 (headless=new GPU, play 30s, sample 10s); --pixels only controls a
# post-measurement screenshot step (after pause) and is omitted here: on this host the first post-pause full-page GPU
# screenshot added ~5 min per run; anchors + r21-prod-1 already cover pixel parity (r21-prod-1 pixels == R20 exactly).
# Wait for the in-flight r21-stock-1 bench (from part 1) to exit before starting.
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD; PROD="$ROOT/../../public/app.js"; STOCK="$ROOT/../w5-r19-fps/snapshot/app.js"
while pgrep -f "scripts/bench-gpu.mjs" >/dev/null; do sleep 5; done
for i in 2 3 4 5 6; do
  if [ $((i % 2)) -eq 0 ]; then order="stock prod"; else order="prod stock"; fi
  for v in $order; do
    if [ "$v" = prod ]; then app="$PROD"; else app="$STOCK"; fi
    label="r21-$v-$i"
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START $label"
    node scripts/bench-gpu.mjs --label "$label" --app "$app" --play-ms 30000 --sample-ms 10000 > "logs/bench-$label.log" 2>&1
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END $label rc=$? $(tail -1 "logs/bench-$label.log" | cut -c1-180)"
  done
done
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) PERF-PART2-DONE"
