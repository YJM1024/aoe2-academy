#!/bin/bash
# R46-world-gap: per-frame comp vs aa comparison + AA diagnostics.
cd "$(dirname "$0")/.."
PY=/Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3
"$PY" scripts/analyze_aa.py
