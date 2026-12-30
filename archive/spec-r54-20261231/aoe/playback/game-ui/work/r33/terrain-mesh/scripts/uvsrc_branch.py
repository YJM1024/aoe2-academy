# Scalar u/v convention extraction for UpdateSolidVertices (0x102960114).
# For each register of interest we record every scalar def for branch targets and
# then print the linear form in terms of the cell fractions (fx=col-frac, fy=row-frac).
# Run: .venv-mac/bin/python uvsrc_branch.py
import re
L = open('tmp/usv.asm').read().splitlines()
OPS = {}
for i, ln in enumerate(L):
    a, rest = ln.split(':', 1)
    rest = rest.strip()
    m = re.match(r'(\S+)\s*(.*)', rest)
    mn, ops = m.group(1), [o.strip() for o in m.group(2).split(',')]
    OPS[int(a, 16)] = (mn, ops)

def flow(start, stop):
    out = []
    pc = start
    for _ in range(200):
        if pc not in OPS: break
        out.append((pc,) + OPS[pc])
        if pc == stop: break
        nxt = pc + 4
        mn, ops = OPS[pc]
        if mn in ('b',):
            nxt = int(ops[0].lstrip('#'), 16)
        elif mn.startswith('b.'):
            # record conditional target too
            out.append((int(ops[0].lstrip('#'), 16), 'BRANCH_TARGET', []))
            nxt = pc + 4
        pc = nxt
    return out

import sys
s = int(sys.argv[1], 16)
e = int(sys.argv[2], 16)
for pc in sorted(OPS):
    if s <= pc < e:
        mn, ops = OPS[pc]
        print(f"{pc:x}: {mn:8s} {', '.join(ops)}")
