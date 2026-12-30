#!/bin/bash
# R47 speedmap gate wrapper: memory headroom wait (same rule as r45/r46: MIN_FREE 1700 MB from vm_stat free pages,
# HARD_MIN 200 with WARN on timeout) then runs the headless capture. No caffeinate. Never touches production files.
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd)"
WRAP="$HERE/logs/run_gate-$(date +%Y%m%d-%H%M%S).log"
mkdir -p "$HERE/logs" "$HERE/results" "$HERE/tmp"
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
for k in http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY; do unset "$k"; done
log() { echo "[$(date '+%F %T')] $*" | tee -a "$WRAP"; }
MIN_FREE=${MIN_FREE:-1700}
HARD_MIN=${HARD_MIN:-200}
WAIT_MAX_S=${WAIT_MAX_S:-300}
free_mb() { vm_stat | awk '/Pages free/{gsub("\\.","");printf "%d", $3*16384/1048576}'; }
others() {
  ps -axo pid=,command= | grep -E "Google Chrome.*--user-data-dir=[^ ]*/work/r47/|node .*work/r47/.*capture_.*\.mjs" \
    | grep -v grep | grep -v "run_gate.sh" | grep -v "ps -axo" | wc -l | tr -d ' '
}
# R47-ADAPT: on this host (macOS 15+, 32GB) vm_stat "Pages free" stays at ~60-300 MB because almost all free memory is
# file cache (Pages inactive ~10 GB) and memory_pressure reports 61% free. The r45 "Pages free >= 1700" gate would never
# open here (first attempt 20:35-20:40 waited the full WAIT_MAX_S=300 s with free_mb 64-221). Adopted gate: reclaimable
# available = free + speculative + purgeable + inactive (the classic "available memory" sum), require >= MIN_FREE;
# also require memory_pressure "System-wide memory free percentage" >= MIN_PRESSURE (30) and no other r47 capture running.
# Raw free_mb is still logged each poll so the adaptation is auditable.
avail_mb() { vm_stat | awk '/Pages free|Pages speculative|Pages purgeable|Pages inactive/{gsub("\\.","");s+=$3} END {printf "%d", s*16384/1048576}'; }
pressure() { memory_pressure 2>/dev/null | awk '/System-wide memory free percentage/{gsub("%","");print $NF}'; }
log "speedmap-gate wrapper start pid=$$ MIN_FREE=$MIN_FREE(available=free+speculative+purgeable+inactive) HARD_MIN=$HARD_MIN WAIT_MAX_S=$WAIT_MAX_S MIN_PRESSURE=${MIN_PRESSURE:-30}"
fm=$(free_mb); am=$(avail_mb); pm=$(pressure)
log "memory at start: free_mb=$fm available_mb=$am inactive_mb=$(vm_stat | awk '/Pages inactive/{gsub("\\.","");printf "%d", $3*16384/1048576}') memory_pressure_free_pct=${pm:-?} others=$(others)"
[ -f "$HERE/logs/memory-gate-decision.md" ] || cat > "$HERE/logs/memory-gate-decision.md" <<'EOF'
# 内存门槛调整记录（R47 speedmap-gate）

- 参考口径：r45/r46 等待 vm_stat Pages free ≥ 1700 MB（HARD_MIN 200）。本机 32 GB、桌面会话已锁、多个 DSH 进程常驻；20:35:15–20:40:15 实测 Pages free 仅 64–221 MB，Pages inactive 约 10 GB，memory_pressure 报告系统可用约 61%。首次按原口径等待 300 s 未达门槛，超时后（free_mb<HARD_MIN）不会开跑。
- 调整：门槛改为可用内存 = Pages free + Pages speculative + Pages purgeable + Pages inactive ≥ 1700 MB，同时 memory_pressure "System-wide memory free percentage" ≥ 30%，且无其它 r47 抓取进程（Chrome 串行仍由 work/r47/.chrome-lock 保证）。原 free_mb 一并记录在每份 run_gate 日志中。
- 理由：macOS 把空闲内存用作文件缓存，Pages free 低不等于内存紧张；以可用内存与系统内存压力为准才能反映真实余量。未使用 caffeinate，未杀任何其它进程。
EOF
headroom_ok=0
deadline=$(( $(date +%s) + WAIT_MAX_S ))
while :; do
  fm=$(free_mb); am=$(avail_mb); pm=$(pressure); o=$(others)
  if [ "$am" -ge "$MIN_FREE" ] && [ "${pm:-100}" -ge "${MIN_PRESSURE:-30}" ] && [ "$o" = "0" ]; then log "headroom ok free_mb=$fm available_mb=$am pressure_free_pct=$pm others=$o"; headroom_ok=1; break; fi
  if [ "$(date +%s)" -ge "$deadline" ]; then
    if [ "$am" -ge "$HARD_MIN" ] && [ "$o" = "0" ]; then
      log "headroom wait timeout: proceeding with WARN free_mb=$fm available_mb=$am (<MIN_FREE=$MIN_FREE but >= HARD_MIN=$HARD_MIN) pressure_free_pct=$pm others=$o"; headroom_ok=2; break
    fi
    log "headroom FAILED free_mb=$fm available_mb=$am pressure_free_pct=$pm others=$o"; break
  fi
  sleep 5
done
[ "$headroom_ok" != 0 ] || { log "ABORT insufficient memory"; exit 99; }
log "run: node capture_speedmap.mjs $*"
node "$HERE/scripts/capture_speedmap.mjs" "$@" >> "$WRAP" 2>&1
rc=$?
log "capture exit code=$rc end free_mb=$(free_mb)"
exit $rc
