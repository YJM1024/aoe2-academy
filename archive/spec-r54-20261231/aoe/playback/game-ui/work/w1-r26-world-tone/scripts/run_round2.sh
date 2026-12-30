#!/bin/bash
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
node scripts/r26_capture.mjs --ids hd-01,hd-02,hd-03,hd-04,hd-05,hd-06,hd-07,hd-08,hd-09,hd-10,hd-11,hd-12,hd-13,hd-14,hd-15,hd-16,hd-17,hd-18 --variants css,simple --query "?wtone=css" --out results/r26-capture2.json > logs/r26-capture2.log 2>&1
echo CAPTURE2_RC=$? >> logs/r26-capture2.log
for rep in 1 2; do
  node scripts/bench-r26.mjs --label r26b-base-$rep --app "$(pwd)/snap-base/app.js" --query "" --frame 1200 --playMs 6000 > logs/perf2-base-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26b-css-$rep --app "$(pwd)/variants/wtone-css.js" --query "?wtone=css" --frame 1200 --playMs 6000 > logs/perf2-css-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26b-simple-$rep --app "$(pwd)/variants/wtone-filter-simple.js" --query "?wtone=filter" --frame 1200 --playMs 6000 > logs/perf2-simple-$rep.log 2>&1
  node scripts/bench-r26.mjs --label r26b-filter-$rep --app "$(pwd)/variants/wtone-filter.js" --query "?wtone=filter" --frame 1200 --playMs 6000 > logs/perf2-filter-$rep.log 2>&1
done
echo ROUND2_DONE
