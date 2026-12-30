#!/usr/bin/env python3
"""Exact ADRP+ADD/LDR target scan (validates register and exact immediate)."""
import sys,re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
want={int(a,0) for a in sys.argv[1:]}
pages={t&~0xfff for t in want}
targets={}
for off in range(0,len(text)-4,4):
    w=int.from_bytes(text[off:off+4],'little')
    if (w & 0x9f000000)!=0x90000000: continue
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
    imm=(immhi<<2)|immlo
    if imm & (1<<20): imm-=1<<21
    va=TEXT_VA+off
    # adrp Rd, page: decode rd
    rd=(w&0x1f)
    pg=(va & ~0xfff)+(imm<<12)
    if pg not in pages: continue
    for j in range(1,10):
        w2=int.from_bytes(text[off+4*j:off+4*j+4],'little')
        kind=None; imm12=None
        if (w2 & 0xff800000)==0x91000000: kind='ADD'
        elif (w2 & 0xff800000)==0x51000000: kind='SUB'
        elif (w2 & 0xffc00000)==0xf9400000: kind='LDR'
        elif (w2 & 0xffc00000)==0xf9000000: kind='STR'
        if not kind: continue
        rn=w2&0x1f
        if rn!=rd: continue
        imm12=(w2>>10)&0xfff
        if kind in ('LDR','STR'): imm12*=8
        elif (w2>>22)&1: imm12<<=12
        for t in want:
            if pg+imm12==t:
                targets.setdefault(t,[]).append((kind,hex(va),hex(TEXT_VA+off+4*j)))
for t in sorted(want):
    v=targets.get(t,[])
    print(hex(t),len(v),v[:20])
