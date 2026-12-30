#!/bin/bash
# usage: run.sh disasm <start> <end>
PY=/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python
D="$(cd "$(dirname "$0")/.." && pwd)"
case "$1" in
  disasm) "$PY" "$D/scripts/disasm_range.py" "$2" "$3" ;;
  va) "$PY" "$D/scripts/read_va.py" "$2" "${3:-64}" ;;
  bl) "$PY" "$D/scripts/find_bl.py" "$2" ;;
esac
