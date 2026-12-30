#!/usr/bin/env python3
"""Scan ADRP refs to a page and print following instructions, optionally filter by offset range.
Usage: scan_adrp_page.py <pagehex> [lo_off_hex hi_off_hex]"""
import sys, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); text=d[:0x47d8000]
target=int(sys.argv[1],16)
lo=int(sys.argv[2],16) if len(sys.argv)>2 else 0
hi=int(sys.argv[3],16) if len(sys.argv)>3 else 0xfff
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
for i in range(0,len(text)-4,4):
    w=struct.unpack_from('<I',text,i)[0]
    if (w & 0x9f000000)!=0x90000000: continue
    va=0x100000000+i
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff; imm=(immhi<<2)|immlo
    if imm&(1<<20): imm-=1<<21
    page=(va&~0xfff)+(imm<<12)
    if page!=target: continue
    out=[]
    hit=False
    for j in range(0,32,4):
        for ci in md.disasm(text[i+j:i+j+4], va+j):
            out.append("   %x %s %s"%(ci.address,ci.mnemonic,ci.op_str))
            if ci.mnemonic in ('add','ldr','ldur') and '#' in ci.op_str:
                try:
                    off=int(ci.op_str.split('#')[-1],0)
                    if lo<=off<=hi: hit=True
                except: pass
    if hit:
        print("== %x"%va); print("\n".join(out))
