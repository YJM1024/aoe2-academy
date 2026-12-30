#!/bin/bash
# r51-gates: fresh behavior gates on the promoted default public/app.js 2ec6dd0a (R51).
# Adapted from work/r49/gates/scripts/run_r49_gates.sh: lock -> work/r51/.chrome-lock, owner r51-gates, retry 4 s up to 60 min (900 attempts),
# stale owner clearing only when recorded pid is dead (tolerates literal \n owner file written by other lines), tags -> r51-gates, variants -> 2ec6dd0a.
# Holds the shared work/r51/.chrome-lock (mkdir; retry every 4 s; up to 60 min) for the whole chain.
# Single headless Chrome at a time (scripts are sequential). Memory gate MIN_FREE (vm_stat Pages free) 200 MB.
# Usage: scripts/run_r49_gates.sh "c1 c3 order ctl av hudfaces terlayer checks31 rules smoke flags capture"
set -u
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
GUI=$(cd ../../.. && pwd)
NODE=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node
[ -x "$NODE" ] || NODE=node
export PATH=/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin:$PATH
export R30_MIN_FREE=${R30_MIN_FREE:-200} MIN_FREE_MB=${MIN_FREE_MB:-200} RUN29_MIN_FREE=${RUN29_MIN_FREE:-200}
export R49_LOCK_HELD=1
TAG=${TAG:-r51-gates}
GATES=${1:-"c1 c3 order ctl av hudfaces terlayer checks31 rules smoke flags capture"}
LOCK=$GUI/work/r51/.chrome-lock
SUM=logs/$TAG-chain.log
mkdir -p logs results shots tmp
log() { echo "[$(date '+%F %T')] $*" | tee -a "$SUM"; }
owner_field() { python3 - "$LOCK/owner.txt" "$1" <<'PY' 2>/dev/null
import sys
try:
    txt=open(sys.argv[1]).read().replace('\\n','\n')
except Exception:
    sys.exit(0)
key=sys.argv[2]+':'
for line in txt.splitlines():
    line=line.strip()
    if line.startswith(key):
        print(line[len(key):].strip()); break
PY
}

# --- shared lock ---
acquired=0
t0=$(date +%s)
for i in $(seq 1 900); do
  if mkdir "$LOCK" 2>/dev/null; then
    printf 'owner: r51-gates\npid: %s\nacquired_at: %s\n' "$$" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$LOCK/owner.txt"
    acquired=1; log "LOCK acquired attempt=$i pid=$$"; break
  fi
  opid=$(owner_field pid)
  if [ -n "${opid:-}" ] && ! kill -0 "$opid" 2>/dev/null; then
    log "LOCK stale owner pid=$opid not alive -> clearing (owner file: $(tr '\n' ' ' < "$LOCK/owner.txt" 2>/dev/null))"
    rm -f "$LOCK/owner.txt"; rmdir "$LOCK" 2>/dev/null
    continue
  fi
  if [ $((i % 15)) -eq 1 ]; then log "LOCK busy (attempt $i owner=$(owner_field owner) pid=${opid:-?}) waited=$(( $(date +%s) - t0 ))s"; fi
  sleep 4
done
[ "$acquired" = 1 ] || { log "LOCK_FAILED waited=$(( $(date +%s) - t0 ))s"; exit 98; }
release() {
  if [ "$(owner_field owner)" = "r51-gates" ] && [ "$(owner_field pid)" = "$$" ]; then
    rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date '+%T')"
  else
    log "LOCK not ours at release; left as is"
  fi
}
on_signal() { log "SIGNAL received, releasing lock and exiting"; release; trap - EXIT; exit 143; }
trap release EXIT
trap on_signal INT TERM

free_mb() { vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
wait_headroom() {
  for i in $(seq 1 120); do
    local f=$(free_mb)
    if [ "$f" -ge "${MIN_FREE_MB}" ]; then echo "[$(date +%T)] headroom ok free_mb=$f"; return 0; fi
    sleep 2
  done
  echo "[$(date +%T)] headroom wait timeout free_mb=$(free_mb)"; return 0
}

FAILED=0
run() {
  local name=$1; shift
  log "BEGIN $name"
  wait_headroom >> "$SUM" 2>&1
  local attempt=1
  while [ $attempt -le 3 ]; do
    "$@" > "logs/$TAG-$name.log" 2>&1
    local rc=$?
    if [ $rc -ne 0 ] && grep -q "MEM_GATE" "logs/$TAG-$name.log"; then log "  $name MEM_GATE, retry $attempt"; sleep 10; attempt=$((attempt+1)); continue; fi
    break
  done
  log "END $name rc=$rc"
  [ $rc -ne 0 ] && FAILED=$((FAILED+1))
  return 0
}

for g in $GATES; do
  case "$g" in
    c1) run c1 env W5_VARIANT="prod-r24-2ec6dd0a" RUN29_SHOTS="${RUN29_SHOTS:-run29-2ec6dd0a}" "$NODE" scripts/run29_mac.mjs ;;
    c3) run c3 env R44_C3_TAG="2ec6dd0a" "$NODE" scripts/run-r29.mjs ;;
    order) run order env R44_C3_TAG="2ec6dd0a" R44_ORDER_VERSION="2ec6dd0a" "$NODE" scripts/r44_order_control.mjs ;;
    ctl) run ctl "$NODE" scripts/probe_r40_ctl.mjs --snap tmp/snap-cand --out "$TAG-ctl" ;;
    av) run av "$NODE" scripts/r40_av_smoke.mjs --snap tmp/snap-cand --out "$TAG-av" ;;
    hudfaces) run hudfaces "$NODE" scripts/probe_hudfaces.mjs --snap tmp/snap-cand --out "$TAG-hudfaces" ;;
    terlayer) run terlayer "$NODE" scripts/probe_terlayer.mjs --snap tmp/snap-cand --out "$TAG-terlayer" ;;
    checks31) run checks31 "$NODE" scripts/r31_checks.mjs --snap tmp/snap-cand --out "$TAG-checks31" ;;
    rules) run rules "$NODE" scripts/r30_rules.mjs --snap tmp/snap-cand --out "$TAG-rules" ;;
    smoke) run smoke "$NODE" scripts/r39_smoke.mjs --snap tmp/snap-cand --out "$TAG-smoke" ;;
    flags) run flags "$NODE" scripts/probe_merge_flags.mjs --snap tmp/snap-cand
           [ -f results/merge-flags.json ] && cp results/merge-flags.json "results/$TAG-flags.json" ;;
    capture) run capture "$NODE" scripts/capture_merge.mjs --variants cand,base --out "results/$TAG-capture.json" ;;
    *) log "unknown gate $g" ;;
  esac
done
log "CHAIN_DONE failed=$FAILED"
release
trap - EXIT INT TERM
exit 0
