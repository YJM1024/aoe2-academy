#!/bin/bash
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
export NO_PROXY=127.0.0.1,localhost
node scripts/bench.mjs --label gl30-r1 --snap "$PWD/snap" --query "" --mode headless --play-ms 30000 --sample-ms 0 --shot shots/gl30-r1.png > logs/gl30-r1.log 2>&1
node scripts/bench.mjs --label base30-r1 --snap "$PWD/base" --query "" --mode headless --play-ms 30000 --sample-ms 0 --shot shots/base30-r1.png > logs/base30-r1.log 2>&1
node scripts/bench.mjs --label off30-r1 --snap "$PWD/snap" --query "colorlight=0" --mode headless --play-ms 30000 --sample-ms 0 --shot shots/off30-r1.png > logs/off30-r1.log 2>&1
echo ALLDONE
