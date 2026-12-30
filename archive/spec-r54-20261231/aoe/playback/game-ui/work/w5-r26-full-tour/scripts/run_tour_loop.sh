#!/bin/bash
# Wrapper: one node segment per invocation; auto-restart on retryable exit code 2 (browser/CDP/page-load failure).
# Exit 0 = traversal complete + all checks pass; 10 = traversal complete but one or more checks failed (stop, report).
cd "$(dirname "$0")/.." || exit 1
export NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost NODE_USE_ENV_PROXY=0
for k in http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY; do unset "$k"; done
LOG=logs/tour-node.log
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) run_tour_loop start args=$*" >> "$LOG"
attempt=0
while true; do
  attempt=$((attempt+1))
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) invoking node segment (wrapper invocation #$attempt)" >> "$LOG"
  if [ "$attempt" -eq 1 ]; then
    node scripts/w5_full_tour_current.mjs "$@" >> "$LOG" 2>&1
  else
    # --fresh applies to the first invocation only; restarts must resume from the journal
    args=(); for a in "$@"; do [ "$a" = "--fresh" ] || args+=("$a"); done
    node scripts/w5_full_tour_current.mjs "${args[@]}" >> "$LOG" 2>&1
  fi
  rc=$?
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) node exited rc=$rc (wrapper invocation #$attempt)" >> "$LOG"
  if [ "$rc" -eq 0 ]; then exit 0; fi
  if [ "$rc" -eq 10 ]; then exit 10; fi
  if [ "$attempt" -ge 40 ]; then echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) wrapper giving up after $attempt attempts" >> "$LOG"; exit 2; fi
  sleep 3
done
