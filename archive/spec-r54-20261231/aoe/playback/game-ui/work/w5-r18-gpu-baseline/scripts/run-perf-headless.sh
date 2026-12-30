#!/bin/bash
# W5-R18 addendum (lead 21:08): headless=new as default baseline path.
# Probes first showed default headless=new (no --disable-gpu) already gets ANGLE Metal (Apple M1 Pro) + gpu_compositing enabled.
# Arms: hn-gpu-r1..3 (headless=new, GPU on), hn-sw-r1..3 (headless=new --disable-gpu), hn-gpu-live-r1 (read-only production :54420, headless=new, GPU on).
# Fresh temp profile + ephemeral port per run; no user profile/window touched. Same frozen snapshot/app hash as headful runs.
set -u
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
cd "$(dirname "$0")/.." || exit 1
OUT=logs/run-headless.out
run_one() {
  label="$1"; shift
  s=$(date +%T)
  node scripts/bench-gpu.mjs --label "$label" --mode headless --play-ms 30000 --sample-ms 10000 --shot "shots/$label.png" "$@" > "logs/$label.log" 2>&1
  rc=$?
  msg=$(grep '^W5R18 report' "logs/$label.log" | head -1)
  e=$(date +%T)
  echo "$s..$e rc=$rc $label :: $msg" | tee -a "$OUT"
  sleep 2
}
: > "$OUT"
for i in 1 2 3; do run_one "hn-gpu-r$i"; done
for i in 1 2 3; do run_one "hn-sw-r$i" --disable-gpu; done
run_one "hn-gpu-live-r1" --url http://127.0.0.1:54420/
echo "ALL_DONE $(date '+%F %T')" | tee -a "$OUT"
