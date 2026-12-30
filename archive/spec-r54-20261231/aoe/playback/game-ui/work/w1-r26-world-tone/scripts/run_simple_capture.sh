#!/bin/bash
cd "$(dirname "$0")/.."
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY NODE_USE_ENV_PROXY
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
node scripts/r26_capture.mjs --ids hd-01,hd-02,hd-03,hd-04,hd-05,hd-06,hd-07,hd-08,hd-09,hd-10,hd-11,hd-12,hd-13,hd-14,hd-15,hd-16,hd-17,hd-18 --variants simple --query "?wtone=filter" --out results/r26-capture-simple.json > logs/r26-capture-simple.log 2>&1
echo SIMPLE_CAPTURE_RC=$? >> logs/r26-capture-simple.log
