#!/bin/bash
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
node scripts/r26_capture.mjs --ids hd-02,hd-09,hd-14 --variants base,css --query "" --file-prefix "off-" --out results/r26-default-off.json > logs/r26-default-off.log 2>&1
echo OFF_RC=$? >> logs/r26-default-off.log
