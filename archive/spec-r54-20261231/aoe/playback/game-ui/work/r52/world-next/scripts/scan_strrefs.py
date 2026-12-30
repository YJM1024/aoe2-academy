#!/usr/bin/env python3
"""Find ADRP(+ADD) references to a target string VA page/offset in __TEXT (read-only)."""
import sys, struct
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
target=int(sys.argv[1],16)
page=target & ~0xfff; off=target & 0xfff
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
hits=[]
for i in range(0,len(text)-4,4):
    w=struct.unpack_from('<I',text,i)[0]
    if (w & 0x9f000000)!=0x90000000: continue
    va=TEXT_VA+i
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff; imm=(immhi<<2)|immlo
    if imm&(1<<20): imm-=1<<21
    if (va&~0xfff)+(imm<<12)!=page: continue
    # look at next up to 3 insns for add x?, x?, #off
    ins=list(md.disasm(text[i:i+28],va))
    for j in range(1,min(4,len(ins))):
        if ins[j].mnemonic=='add' and '#' in ins[j].op_str:
            try:
                addoff=int(ins[j].op_str.split('#')[-1],0)
            except: addoff=-1
            if addoff>=off-0x40 and addoff<=off+0x40:
                hits.append((va, ins[0].op_str, ins[j].op_str))
                break
print("n=",len(hits))
for h in hits: print("%x %s | %s"%h)
