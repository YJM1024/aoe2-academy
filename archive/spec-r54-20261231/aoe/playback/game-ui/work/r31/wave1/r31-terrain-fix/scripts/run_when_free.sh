#!/bin/bash
# run the headless selftest only when the host has a real free-memory window
cd "$(dirname "$0")"
for i in $(seq 1 100); do
  free=$(node -e 'const os=require("os");console.log(Math.round(os.freemem()/1048576))')
  if [ "$free" -ge 900 ]; then
    echo "[$(date +%T)] free=${free}MB -> launching"
    R30_MIN_FREE=500 R30_WAIT_FREE=30000 node fix_shot.mjs --out fix-selftest > ../results/fix-selftest.log 2>&1
    ec=$?
    echo "exit=$ec" >> ../results/fix-selftest.log
    if [ $ec -eq 0 ]; then exit 0; fi
    if grep -q "MEM_GATE" ../results/fix-selftest.log; then echo "[$(date +%T)] gate refused, retry"; sleep 5; continue; fi
    exit $ec
  fi
  sleep 4
done
echo "no memory window" ; exit 3
