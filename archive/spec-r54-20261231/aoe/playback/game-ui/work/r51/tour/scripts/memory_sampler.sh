#!/bin/bash
# R51 tour: sample free memory (vm_stat) and headless Chrome RSS used by the r51 tour every ~20s until stopped.
cd "$(dirname "$0")/.." || exit 1
OUT=logs/memory-samples.log
echo "# started $(date '+%F %T') free_mb = vm_stat Pages free * 16384 / 1048576 (same as wrapper gate)" >> "$OUT"
while true; do
  fm=$(vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}')
  rss=$(ps -axo rss=,command= | grep -E "Google Chrome.*--user-data-dir=[^ ]*/work/r51/tour/tmp/" | grep -v grep | awk '{s+=$1} END {printf "%d", s/1024}')
  n=$(ps -axo command= | grep -E "Google Chrome.*--user-data-dir=[^ ]*/work/r51/tour/tmp/" | grep -v grep | wc -l | tr -d ' ')
  echo "$(date '+%F %T') free_mb=$fm chrome_procs=$n chrome_rss_mb=${rss:-0}" >> "$OUT"
  if [ ! -f results/active-session.json ] && ! pgrep -f "w5_full_tour_r51.mjs" >/dev/null 2>&1 && ! pgrep -f "run_tour_r51.sh" >/dev/null 2>&1; then
    echo "# stopped $(date '+%F %T') (no active tour process)" >> "$OUT"; exit 0
  fi
  sleep 20
done
