#!/usr/bin/env python3
"""Scan for references to an absolute global VA via ADRP+ADD/LDR pair (read-only)."""
import sys, struct
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
target=int(sys.argv[1],16); page=target & ~0xfff; off=target & 0xfff
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
hits=[]
for i in range(0,len(text)-4,4):
    w=struct.unpack_from('<I',text,i)[0]
    if (w & 0x9f000000)!=0x90000000: continue
    va=TEXT_VA+i
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff; imm=(immhi<<2)|immlo
    if imm&(1<<20): imm-=1<<21
    if (va&~0xfff)+(imm<<12)!=page: continue
    ins=list(md.disasm(text[i:i+32],va))
    for j in range(1,min(5,len(ins))):
        if ins[j].mnemonic in ('add','ldr') and '#' in ins[j].op_str:
            try: a=int(ins[j].op_str.split('#')[-1],0)
            except: a=-1
            if off<=a<off+16:
                hits.append((va, " ; ".join(x.mnemonic+" "+x.op_str for x in ins[:j+1])))
                break
print("n=",len(hits))
for h in hits[:80]: print("%x %s"%h)
