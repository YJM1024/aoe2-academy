#!/usr/bin/env python3
"""Reverse FNV-1 hash of all binary strings against a list of Wwise ids."""
import re,sys,json
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
targets={}
for a in sys.argv[1:]:
    targets[int(a,0)]=a
def fnv1(b):
    h=2166136261
    for c in b:
        h=(h*16777619)&0xffffffff; h^=c
    return h
hits={}
for m in re.finditer(rb'[ -~]{3,80}', data):
    s=m.group()
    for cand in (s, s.lower()):
        h=fnv1(cand)
        if h in targets:
            hits.setdefault(hex(h),set()).add(cand.decode('latin1'))
    # also segments
for k,v in hits.items(): print(k, sorted(v)[:8])
print('missing',[targets[int(k,0)] for k in (hex(t) for t in targets) if k not in hits])
