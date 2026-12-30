#!/bin/bash
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
node scripts/r26_capture.mjs --ids hd-09 --variants filter --query "?wtone=filter&hp=1" --file-prefix "hp-" --out results/r26-hp-filter.json > logs/r26-hp-filter.log 2>&1
node scripts/r26_capture.mjs --ids hd-09 --variants css --query "?wtone=css&hp=1" --file-prefix "hp-" --out results/r26-hp-css.json > logs/r26-hp-css.log 2>&1
node scripts/r26_capture.mjs --ids hd-09 --variants base --query "?hp=1" --file-prefix "hp-" --out results/r26-hp-base.json > logs/r26-hp-base.log 2>&1
echo HP_RC=$? >> logs/r26-hp-base.log
