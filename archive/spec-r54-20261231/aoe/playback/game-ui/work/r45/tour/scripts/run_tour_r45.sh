#!/bin/bash
# R45 tour wrapper (adapted from work/r29/tour/scripts/run_tour_loop.sh):
#   - shared Chrome lock work/r45/.chrome-lock (mkdir; wait while held; stale only if owner pid gone)
#   - memory gate (vm_stat free pages; wait for MIN_FREE, at least HARD_MIN before proceeding with a warning)
#   - snapshot integrity check against results/snapshot-manifest.json before the run
#   - one node segment per invocation; auto-restart on retryable exit code 2
# Exit 0 = traversal complete + all checks pass; 10 = traversal complete but one or more checks failed.
set -u
cd "$(dirname "$0")/.." || exit 1
ROOT=$PWD
LOCK=$ROOT/../.chrome-lock
NODE=${NODE:-/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node}
[ -x "$NODE" ] || NODE=node
MIN_FREE=${MIN_FREE:-1700}
HARD_MIN=${HARD_MIN:-200}
WAIT_MAX_S=${WAIT_MAX_S:-3600}
LOG=logs/tour-node.log
WRAP=logs/wrapper.log
mkdir -p logs results tmp
log() { echo "[$(date '+%F %T')] $*" | tee -a "$WRAP"; }

export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_USE_ENV_PROXY=0
for k in http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY; do unset "$k"; done

free_mb() { vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
# other Chrome/tour/bench processes under work/r45 (excluding this wrapper family)
others() {
  ps -axo pid=,command= | grep -E "Google Chrome.*--user-data-dir=[^ ]*/work/r45/|node .*work/r45/.*\.mjs" \
    | grep -v grep | grep -v "run_tour_r45.sh" | grep -v "ps -axo" | wc -l | tr -d ' '
}

# ---------- lock ----------
acquired=0
t0=$(date +%s)
for i in $(seq 1 240); do
  if mkdir "$LOCK" 2>/dev/null; then
    printf 'owner: r45-tour\npid: %s\nacquired_at: %s\n' "$$" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$LOCK/owner.txt"
    acquired=1; log "LOCK acquired attempt=$i pid=$$"; break
  fi
  # stale only if the recorded owner process is gone
  opid=$(awk '/^pid:/{print $2}' "$LOCK/owner.txt" 2>/dev/null)
  if [ -n "${opid:-}" ] && ! kill -0 "$opid" 2>/dev/null; then
    log "LOCK stale owner pid=$opid not alive -> clearing (owner file: $(tr '\n' ' ' < "$LOCK/owner.txt" 2>/dev/null))"
    rm -f "$LOCK/owner.txt"; rmdir "$LOCK" 2>/dev/null
    continue
  fi
  log "LOCK busy (attempt $i owner=$(awk '/^owner:/{print $2}' "$LOCK/owner.txt" 2>/dev/null) pid=${opid:-?})"; sleep 30
done
[ "$acquired" = 1 ] || { log "LOCK_FAILED"; exit 98; }
release() {
  if grep -q '^owner: r45-tour$' "$LOCK/owner.txt" 2>/dev/null && grep -q "^pid: $$" "$LOCK/owner.txt" 2>/dev/null; then
    rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null && log "LOCK released at $(date '+%T')"
  else
    log "LOCK not ours at release; left as is"
  fi
}
trap release EXIT INT TERM

# ---------- snapshot integrity ----------
python3 scripts/make_snapshot.py --verify | tee -a "$WRAP" || { log "ABORT snapshot verification failed"; exit 97; }
log "SNAP_OK snapshot verified against manifest"

# ---------- memory gate ----------
headroom_ok=0
deadline=$(( $(date +%s) + WAIT_MAX_S ))
while :; do
  fm=$(free_mb); o=$(others)
  if [ "$fm" -ge "$MIN_FREE" ] && [ "$o" = "0" ]; then
    log "headroom ok free_mb=$fm others=$o"; headroom_ok=1; break
  fi
  if [ "$(date +%s)" -ge "$deadline" ]; then
    if [ "$fm" -ge "$HARD_MIN" ] && [ "$o" = "0" ]; then
      log "headroom wait timeout: proceeding with WARN free_mb=$fm (<MIN_FREE=$MIN_FREE but >= HARD_MIN=$HARD_MIN) others=$o"
      headroom_ok=2; break
    fi
    log "headroom FAILED free_mb=$fm others=$o"; break
  fi
  sleep 5
done
[ "$headroom_ok" != 0 ] || { log "ABORT insufficient memory"; exit 99; }

# ---------- segment loop ----------
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) run_tour_r45 start args=$*" >> "$LOG"
attempt=0
while true; do
  attempt=$((attempt+1))
  log "invoking node segment (wrapper invocation #$attempt) free_mb=$(free_mb)"
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) invoking node segment (wrapper invocation #$attempt)" >> "$LOG"
  if [ "$attempt" -eq 1 ]; then
    "$NODE" scripts/w5_full_tour_r45.mjs "$@" >> "$LOG" 2>&1
  else
    args=(); for a in "$@"; do [ "$a" = "--fresh" ] || args+=("$a"); done
    "$NODE" scripts/w5_full_tour_r45.mjs "${args[@]}" >> "$LOG" 2>&1
  fi
  rc=$?
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) node exited rc=$rc (wrapper invocation #$attempt)" >> "$LOG"
  log "node exited rc=$rc (attempt #$attempt)"
  if [ "$rc" -eq 0 ]; then exit 0; fi
  if [ "$rc" -eq 10 ]; then exit 10; fi
  if [ "$attempt" -ge 40 ]; then log "wrapper giving up after $attempt attempts"; exit 2; fi
  sleep 3
done
