#!/usr/bin/env python3
"""Bounded BFS over direct BL edges from roots; scan each function's linear run up to first RET.
Report if any reachable function calls the blend-state selector 0x10343722c / 0x103437850 or
contains an indirect call through the ID3D11DeviceContext vtable slot 0x118 (OMSetBlendState)."""
import struct, sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def word(va): return struct.unpack_from('<I',buf,va-TEXT_VA)[0]
def blt(va):
    ins=word(va)
    if (ins>>26)==0x25:
        off=ins&0x3FFFFFF
        if off&(1<<25): off-=1<<26
        return (va+(off<<2))&0xffffffffffffffff
    return None
ROOTS=[0x102957e94, 0x102957bd0, 0x102957e78]
MAXD=8
seen={}; frontier=[(r,0) for r in ROOTS]
for r,_ in frontier: seen.setdefault(r,0)
targets={0x10343722c:'blend-select',0x103437850:'state-restore',0x1034372c0:'bind-target'}
hits=[]
depths={r:0 for r in ROOTS}
while frontier:
    f,dep=frontier.pop(0)
    if dep>=MAXD: continue
    va=f; n=0
    while n<4000 and TEXT_VA<=va<TEXT_VA+TEXT_SIZE:
        ins=word(va)
        t=blt(va)
        if t:
            if t in targets:
                hits.append((targets[t],hex(f),hex(va),dep+1))
            if t not in depths and TEXT_VA<=t<TEXT_VA+TEXT_SIZE:
                depths[t]=dep+1; frontier.append((t,dep+1))
        if ins==0xD65F03C0: break
        va+=4; n+=1
print('functions seen (depth<=%d):'%MAXD, len(depths))
print('hits:',len(hits))
for h in hits[:100]: print(h)
# indirect vtable slot 0x118 references among reached functions
import re
cnt=0
for f,dep in depths.items():
    code=buf[f-TEXT_VA:f-TEXT_VA+4*2000]
    for ci in md.disasm(code, f):
        if ci.mnemonic=='ldr' and '#0x118]' in ci.op_str:
            cnt+=1
            print('ldr#118 in', hex(f), hex(ci.address), ci.op_str, 'dep',dep)
print('ldr 0x118 total', cnt)
# depth distribution
from collections import Counter
print(Counter(depths.values()))
