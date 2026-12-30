#!/bin/bash
# W5-R19 APMB64 GATE bench runner: prereg order AB,BA,AB,BA,AB,BA (r1..r6)
cd "$(dirname "$0")/.." || exit 1
for r in 1 2 3 4 5 6; do
  if [ $((r % 2)) -eq 1 ]; then order="base cand"; else order="cand base"; fi
  for arm in $order; do
    if [ "$arm" = base ]; then app=variants/app-baseline.js; b=48; else app=variants/app-apmb64.js; b=64; fi
    label=bench2-r${r}-${arm}
    echo "=== $(date +%H:%M:%S) start $label load=$(sysctl -n vm.loadavg | tr -d '{}')"
    node scripts/gate-bench.mjs --label $label --app $app --expect-budget $b > logs/$label.log 2>&1
    rc=$?
    echo "=== $(date +%H:%M:%S) end $label rc=$rc | $(grep -o 'GATE-BENCH ' logs/$label.log | head -1) $(tail -c 500 logs/$label.log | tr '\n' ' ' | cut -c1-400)"
    rm -rf tmp/bench/profile-* tmp/bench/cache-* 2>/dev/null
  done
done
echo ALLDONE
