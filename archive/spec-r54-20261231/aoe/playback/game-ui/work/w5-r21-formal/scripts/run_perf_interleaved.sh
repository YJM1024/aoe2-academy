#!/bin/bash
# W5-R21 perf: N=6 interleaved A/B pairs, prod85 vs stock c6b32502; same headless-new GPU flags & 30s play as R20.
# pair i odd: prod then stock; pair i even: stock then prod. Each run: fresh Chrome, fresh private upstream.
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
PROD="$ROOT/../../public/app.js"
STOCK="$ROOT/../w5-r19-fps/snapshot/app.js"
[ "$(shasum -a 256 "$PROD" | cut -c1-64)" = "85d7aa842841e0106cff9e216fcf30910d533312155aa36afe1463d24b56b97e" ] || { echo "PROD sha mismatch"; exit 1; }
[ "$(shasum -a 256 "$STOCK" | cut -c1-64)" = "c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b" ] || { echo "STOCK sha mismatch"; exit 1; }
for i in 1 2 3 4 5 6; do
  if [ $((i % 2)) -eq 1 ]; then order="prod stock"; else order="stock prod"; fi
  for v in $order; do
    if [ "$v" = prod ]; then app="$PROD"; else app="$STOCK"; fi
    label="r21-$v-$i"
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START $label"
    node scripts/bench-gpu.mjs --label "$label" --app "$app" --play-ms 30000 --sample-ms 10000 --pixels 1200,1800 > "logs/bench-$label.log" 2>&1
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END $label rc=$? $(tail -1 "logs/bench-$label.log" | cut -c1-200)"
  done
done
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) PERF-ALL-DONE"
