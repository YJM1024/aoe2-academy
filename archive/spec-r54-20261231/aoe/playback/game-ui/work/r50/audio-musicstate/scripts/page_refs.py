#!/usr/bin/env python3
"""List all ADRP refs to a 4K page with following ADD/STR/LDR lines mentioning exact low12 offset."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
pages={int(a,0)&~0xfff for a in sys.argv[1:]}
want={int(a,0) for a in sys.argv[1:]}
import re
res={}
for off in range(0,len(text)-4,4):
    w=int.from_bytes(text[off:off+4],'little')
    if (w & 0x9f000000)==0x90000000:
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=1<<21
        va=TEXT_VA+off
        pg=(va & ~0xfff)+(imm<<12)
        if pg not in pages: continue
        for j in range(1,8):
            w2=int.from_bytes(text[off+4*j:off+4*j+4],'little')
            # ADD (immediate) 64-bit: 0x91000000 mask 0xff800000
            if (w2 & 0xff800000)==0x91000000:
                imm12=(w2>>10)&0xfff
                if (w2>>22)&1: imm12<<=12
                t=pg+imm12
                if t in want: res.setdefault(t,[]).append(hex(va))
            if (w2 & 0xff800000)==0x51000000 or (w2 & 0xffc00000)==0xf9400000: pass
for t in sorted(res): print(hex(t),sorted(set(res[t])))
print('missing', [hex(t) for t in sorted(want) if t not in res])
