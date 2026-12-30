#!/bin/bash
# W5-R18 baseline runner: sequential arms, fresh profile/server per run. ITT: no retries, no drops.
set -u
cd "$(dirname "$0")/.."
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
OUT=logs/run-perf.out
: > "$OUT"
run_one() { # label  extra-args...
  local label="$1"; shift
  local log="logs/$label.log"
  local t0=$(date '+%H:%M:%S')
  node scripts/bench-gpu.mjs --label "$label" --play-ms 30000 --sample-ms 10000 --shot "shots/$label.png" "$@" > "$log" 2>&1
  local rc=$?
  echo "$t0..$(date '+%H:%M:%S') rc=$rc $label :: $(grep -E '^W5R18 ' "$log" | tail -1)" >> "$OUT"
  echo "rc=$rc $label $(grep -E '^W5R18 ' "$log" | tail -1)" >&2
  sleep 2
}
for i in 1 2 3; do run_one "hf-gpu-r$i" --mode headful; done
for i in 1 2 3; do run_one "hf-sw-r$i" --mode headful --disable-gpu; done
for i in 1 2 3; do run_one "hl-gpu-r$i" --mode headless; done
for i in 1 2 3; do run_one "hl-sw-r$i" --mode headless --disable-gpu; done
for i in 1 2; do run_one "hf-gpu-no2dcanvas-r$i" --mode headful --extra-flags "--disable-accelerated-2d-canvas"; done
run_one "hf-gpu-live-r1" --mode headful --url http://127.0.0.1:54420/
echo "ALL_DONE $(date '+%H:%M:%S')" >> "$OUT"
