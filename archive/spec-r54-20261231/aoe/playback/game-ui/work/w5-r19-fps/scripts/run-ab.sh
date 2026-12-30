#!/bin/bash
# W5-R19 A/B runner: args are label=apppath pairs. Runs sequentially, 30s playback window + deterministic pixel pass.
cd "$(dirname "$0")/.." || exit 1
PIXELS="${PIXELS:-1200,1800}"
PLAYMS="${PLAYMS:-30000}"
for spec in "$@"; do
  name=${spec%%=*}; app=${spec#*=}
  echo "== $name app=$app start $(date +%T) load=$(uptime | sed 's/.*load averages: //')"
  node scripts/bench-gpu.mjs --label "$name" --mode headless --play-ms "$PLAYMS" --sample-ms 10000 --app "$app" --shot "shots/$name.png" --pixels "$PIXELS" > "logs/$name.log" 2>&1
  echo "== $name rc=$? end $(date +%T) $(grep -h '^W5R19' logs/$name.log | tail -1 | cut -c1-420)"
done
echo "== AB_DONE $(date +%T)"
