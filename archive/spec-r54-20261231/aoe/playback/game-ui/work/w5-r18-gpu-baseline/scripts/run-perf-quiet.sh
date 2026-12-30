#!/bin/bash
# W5-R18 addendum (lead 21:15): post-cleanup primary baseline round. HEADLESS=new + GPU ONLY (never pass --disable-gpu, never --url), N=5, 30 s play each.
# Fresh temp profile + ephemeral debugging port + isolated snapshot server per run; no headed Chrome is launched here.
set -u
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
cd "$(dirname "$0")/.." || exit 1
OUT=logs/run-quiet.out
: > "$OUT"
run_one() {
  label="$1"; shift
  s=$(date +%T)
  node scripts/bench-gpu.mjs --label "$label" --mode headless --play-ms 30000 --sample-ms 10000 --shot "shots/$label.png" "$@" > "logs/$label.log" 2>&1
  rc=$?
  line=$(grep -E '^W5R18 ' "logs/$label.log" | tail -1)
  e=$(date +%T)
  echo "$s..$e rc=$rc $label :: $line" | tee -a "$OUT"
  sleep 2
}
for i in 1 2 3 4 5; do run_one "hq-gpu-r$i"; done
echo "ALL_DONE $(date '+%F %T')" | tee -a "$OUT"
