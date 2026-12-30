#!/usr/bin/env python3
"""Scan text for direct BL targets equal to given VAs; print caller sites."""
import sys, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def blt(va):
    ins=struct.unpack_from('<I',buf,va-TEXT_VA)[0]
    if (ins>>26)==0x25:
        off=ins&0x3FFFFFF
        if off&(1<<25): off-=1<<26
        return (va+(off<<2))&0xffffffffffffffff
    return None
targets=[int(a,16) for a in sys.argv[1:]]
res={t:[] for t in targets}
# iterate 4-byte aligned over the whole text; BL pattern test
for i in range(0, len(buf)-4, 4):
    ins=struct.unpack_from('<I',buf,i)[0]
    if (ins>>26)==0x25:
        off=ins&0x3FFFFFF
        if off&(1<<25): off-=1<<26
        va=(TEXT_VA+i)
        t=(va+(off<<2))&0xffffffffffffffff
        if t in res: res[t].append(va)
for t in targets:
    print(hex(t), len(res[t]))
    for c in res[t][:200]: print('  caller', hex(c))
