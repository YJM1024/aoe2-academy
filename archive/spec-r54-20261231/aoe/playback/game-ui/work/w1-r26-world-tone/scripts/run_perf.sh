#!/bin/bash
# interleaved perf: base / filter / lut(getImageData control) x 3 reps
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
for rep in 1 2 3; do
  node scripts/bench-r26.mjs --label r26-base-$rep --app "$(pwd)/snap-base/app.js" --query "" --frame 1200 --playMs 6000 > logs/perf-base-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26-filter-$rep --app "$(pwd)/variants/wtone-filter.js" --query "?wtone=filter" --frame 1200 --playMs 6000 > logs/perf-filter-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26-lut-$rep --app "$(pwd)/variants/wtone-both.js" --query "?wtone=lut" --frame 1200 --playMs 6000 > logs/perf-lut-$rep.log 2>&1
done
echo PERF_DONE
