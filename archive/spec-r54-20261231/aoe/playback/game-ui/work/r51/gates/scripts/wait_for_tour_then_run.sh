#!/bin/bash
# R51: per Lead 02:34, after tour releases, let d7 (already done 03:01:16) and visual A3 go first, then run remaining gates + C1 rescore rerun in one lock hold.
cd "$(dirname "$0")/.." || exit 1
SUM=logs/r51-gates-chain.log
log() { echo "[$(date '+%F %T')] $*" | tee -a "$SUM"; }
for i in $(seq 1 600); do
  o=$(python3 -c "import os;t=open('../.chrome-lock/owner.txt').read() if os.path.exists('../.chrome-lock/owner.txt') else '';print(t.splitlines()[0].replace('\\\\n',' ') if t else 'none')" 2>/dev/null)
  case "$o" in *r51-tour*) sleep 5;; *) log "NOTE tour released (lock now: $o); waiting 100s for visual A3 per Lead 02:34"; break;; esac
done
sleep 100
log "NOTE starting remainder+c1 wrapper"
bash scripts/run_r51_remainder.sh "av hudfaces terlayer checks31 rules smoke flags capture c1"
