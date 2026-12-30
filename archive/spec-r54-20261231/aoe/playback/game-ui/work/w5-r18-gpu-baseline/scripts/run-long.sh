#!/bin/bash
# W5-R18 addendum long memory run: HEADLESS=new + GPU ONLY (no --disable-gpu, no --url), snapshot c6b32502.
# 300 s play, memory sample every 10 s, then HeapProfiler GC sample, then 6 read-only navigations (seekFrame+waitAssets, no apReset),
# then 30 s post-jump play. Whole-tree RSS + CDP heap + DOM + app heap + AP pixels at each checkpoint.
set -u
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
cd "$(dirname "$0")/.." || exit 1
echo "== $(date '+%F %T') long run start: $(uptime) ==" >> logs/host-notes.txt
s=$(date +%T)
node scripts/bench-gpu.mjs --label hq-gpu-long --mode headless --play-ms 300000 --sample-ms 10000 --jumps "600,2400,3600,4800,6000,9000" --post-jump-play-ms 30000 --shot shots/hq-gpu-long.png > logs/hq-gpu-long.log 2>&1
rc=$?
line=$(grep -E '^W5R18 ' logs/hq-gpu-long.log | tail -1)
e=$(date +%T)
echo "$s..$e rc=$rc hq-gpu-long :: $line" | tee -a logs/run-long.out
echo "== $(date '+%F %T') long run end: $(uptime) ==" >> logs/host-notes.txt
echo "rc=$rc" > logs/long-rc.txt
