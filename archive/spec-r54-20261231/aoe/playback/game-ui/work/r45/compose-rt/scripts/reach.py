#!/usr/bin/env python3
"""Reachability over direct BL from sprite submit/flush; report calls to 0x10343722c and loads of vt[0x118]."""
import struct
from collections import deque
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
def word(va): return struct.unpack_from('<I',buf,va-TEXT_VA)[0]
def bl_target(va):
    ins=word(va)
    if (ins>>26)==0x25:  # BL
        off=ins & 0x3FFFFFF
        if off & (1<<25): off -= (1<<26)
        return (va+(off<<2)) & 0xffffffffffffffff
    return None
def b_target(va):
    ins=word(va)
    if (ins>>26)==0x5:  # B
        off=ins & 0x3FFFFFF
        if off & (1<<25): off -= (1<<26)
        return va+(off<<2)
    return None
# function extent heuristic: find entry from callers is hard; do linear scan from entry until 'ret' (0xD65F03C0) then round.
def func_insns(start):
    vs=[]; va=start
    for _ in range(20000):
        if va < TEXT_VA or va >= TEXT_VA+TEXT_SIZE: break
        ins=word(va); vs.append((va,ins))
        if ins==0xD65F03C0: break   # ret
        va+=4
    return vs
def analyze(start):
    callees=set(); vt118=[]; bls=[]
    for va,ins in func_insns(start):
        t=bl_target(va)
        if t: callees.add(t); bls.append((va,t))
        if (ins & 0xFFFFFC00)==(0xF9400000|0x23<<10): vt118.append(va)
    return callees, vt118, bls
seen=set(); q=deque([0x102957e94, 0x102957bd0]); found=[]; vt=[]; blmap={}
while q:
    f=q.popleft()
    if f in seen: continue
    seen.add(f)
    if not (TEXT_VA<=f<TEXT_VA+TEXT_SIZE): continue
    callees, v, bls=analyze(f)
    blmap[f]=bls
    for va,t in bls:
        if t==0x10343722c: found.append((f,va))
    for va in v: vt.append((f,va))
    for c in callees:
        if c not in seen: q.append(c)
print('reachable funcs', len(seen))
print('calls to 0x10343722c:', [(hex(a),hex(b)) for a,b in found])
print('vt[0x118]-load sites in reachable funcs:', [(hex(a),hex(b)) for a,b in vt])
