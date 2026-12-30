#!/bin/bash
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
for rep in 1 2; do
  node scripts/bench-r26.mjs --label r26g-base-$rep --app "$(pwd)/snap-base/app.js" --query "" --frame 1200 --playMs 6000 --gpu > logs/perfg-base-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26g-css-$rep --app "$(pwd)/snap-css/app.js" --query "?wtone=css" --frame 1200 --playMs 6000 --gpu > logs/perfg-css-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26g-filter-$rep --app "$(pwd)/variants/wtone-filter.js" --query "?wtone=filter" --frame 1200 --playMs 6000 --gpu > logs/perfg-filter-$rep.log 2>&1
done
echo GPU_PERF_DONE
