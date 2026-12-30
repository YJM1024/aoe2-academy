#!/bin/bash
# Start the isolated W3-HUD-NEXT copy on 127.0.0.1:54512 (never touches prod 54420).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
cd "$HERE/copy"
if [ -f "$HERE/server.pid" ] && kill -0 "$(cat "$HERE/server.pid")" 2>/dev/null; then echo "already running pid $(cat "$HERE/server.pid")"; exit 0; fi
nohup node server.mjs --port 54512 > "$HERE/logs/server.log" 2>&1 &
echo $! > "$HERE/server.pid"
sleep 1
echo "isolated server pid $(cat "$HERE/server.pid") at http://127.0.0.1:54512/"
