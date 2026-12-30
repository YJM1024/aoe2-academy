#!/bin/bash
# Minimal interleaved A/B runner without any power keeper. Uses bench.mjs directly.
cd "$(dirname "$0")/.." || exit 1
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
PLAY=40000; SKIP=10000; RATE=2000
NEW=$PWD/tmp/snap-new; BASE=$PWD/tmp/snap-base
for r in 1 2 3; do
  if [ $((r % 2)) -eq 1 ]; then order="new base"; else order="base new"; fi
  echo "### pair $r order $order"
  for arm in $order; do
    snap=$NEW; [ $arm = base ] && snap=$BASE
    ok=0
    for att in 1 2 3 4 5; do
      lab="r42-recheck-$arm-r$r"
      date +%T
      R30_MIN_FREE=300 $NODE scripts/bench.mjs --label "$lab" --mode headless --play-ms $PLAY --steady-skip-ms $SKIP --sample-ms 0 --snap "$snap" --query "" > "logs/$lab.log" 2>&1
      rc=$?
      if [ $rc -eq 0 ] && grep -q "W5R18 report" "logs/$lab.log" && ! grep -q "W5R18 BENCH ERROR" "logs/$lab.log"; then ok=1; break; fi
      echo "[$(date +%T)] retry $lab rc=$rc"
    done
    echo "ARM_DONE $arm r$r ok=$ok"
  done
done
echo ALL_DONE
