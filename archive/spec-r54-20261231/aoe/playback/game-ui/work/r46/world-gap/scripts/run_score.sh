#!/bin/bash
# R46-world-gap: score comp vs aa shot sets with the R45 scorer (read-only).
cd "$(dirname "$0")/.."
PY=/Users/yangjunmin/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3
"$PY" ../../r45/ab/scripts/score_shotsets.py --set comp=shots/comp --set aa=shots/aa --out results/score_comp_vs_aa.json
