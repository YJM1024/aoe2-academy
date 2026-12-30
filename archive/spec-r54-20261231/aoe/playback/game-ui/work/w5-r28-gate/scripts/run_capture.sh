#!/bin/bash
cd "$(dirname "$0")/.."
node scripts/r25_capture.mjs --variants base,new --out results/r25-capture.json > logs/r25-capture.log 2>&1
echo EXIT=$? >> logs/r25-capture.log
