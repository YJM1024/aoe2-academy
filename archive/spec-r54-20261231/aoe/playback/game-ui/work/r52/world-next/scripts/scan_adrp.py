#!/usr/bin/env python3
"""Brute-scan ADRP instructions referencing a target page, and the following few insns.
Usage: scan_adrp.py <hexaddr> [range_lo_hex range_hi_hex]"""
import sys, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
TEXT_VA=0x100000000; TEXT_SIZE=0x47d8000
text=d[0:TEXT_SIZE]
target=int(sys.argv[1],16)
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
for i in range(0,len(text)-4,4):
    w=struct.unpack_from('<I',text,i)[0]
    if (w & 0x9f000000)!=0x90000000: continue
    va=TEXT_VA+i
    # decode ADRP
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
    imm=(immhi<<2)|immlo
    if imm & (1<<20): imm-=1<<21
    page=(va & ~0xfff) + (imm<<12)
    if page!=(target & ~0xfff): continue
    reg=w&0x1f
    print("== %x -> page %x"%(va,page))
    for j in range(0,20,4):
        for ci in md.disasm(text[i+j:i+j+4], va+j):
            print("   %x %s %s"%(ci.address,ci.mnemonic,ci.op_str))
