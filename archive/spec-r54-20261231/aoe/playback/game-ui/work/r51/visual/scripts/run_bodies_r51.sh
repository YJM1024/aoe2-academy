#!/bin/bash
# R51 visual: Chrome-using bodies executed under ONE holding of work/r51/.chrome-lock (by scripts/with_lock.sh wrapper).
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r51/visual || exit 1
echo "[$(date +%H:%M:%S)] bodies START"
# memory gate: free<1700MB -> wait; relaxation per Lead 02:11: free>=300MB && pressure==1 && inactive+free>=4GB allowed (logged)
for i in $(seq 1 120); do
  V=$(./scripts/memcheck.sh)
  echo "[$(date +%H:%M:%S)] mem $V"
  echo "[$(date +%H:%M:%S)] mem $V" >> logs/mem.log
  FREE=$(echo "$V" | sed -E 's/.*free_MB=([0-9]+).*/\1/'); GI=$(echo "$V" | sed -E 's/.*free\+inactive_GB=([0-9.]+).*/\1/'); PL=$(echo "$V" | sed -E 's/.*pressure_level=([0-9A-Za-z]+).*/\1/')
  if [ "$FREE" -ge 1700 ]; then echo "mem gate: normal pass"; break; fi
  if [ "$FREE" -ge 300 ] && [ "$PL" = "1" ] && [ "$(echo "$GI >= 4" | bc)" = "1" ]; then echo "mem gate: relaxed pass (free>=300MB, pressure=1, free+inactive>=4GB)"; break; fi
  sleep 10
done
node scripts/capture_merge.mjs --variants cand --query '?ab=1' --out results/r51-visual-capture.json > logs/ab18-capture.out 2> logs/ab18-capture.err
echo "[$(date +%H:%M:%S)] ab18 rc=$?"
node scripts/capture_r49_a3.mjs > logs/a3-capture.out 2> logs/a3-capture.err
echo "[$(date +%H:%M:%S)] a3 rc=$?"
node scripts/capture_promoted.mjs stats1 > logs/stats1-capture.out 2> logs/stats1-capture.err
echo "[$(date +%H:%M:%S)] stats1 rc=$?"
node scripts/probe_kinds_r45.mjs probe > logs/kinds-probe.out 2> logs/kinds-probe.err
echo "[$(date +%H:%M:%S)] kinds rc=$?"
echo "[$(date +%H:%M:%S)] bodies DONE"
