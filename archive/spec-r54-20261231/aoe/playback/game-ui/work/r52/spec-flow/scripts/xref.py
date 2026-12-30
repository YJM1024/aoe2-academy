#!/usr/bin/env python3
"""Find code refs to a VA: scan ADRP words, then next up to 6 words for ADD/LDR/STR imm with same reg."""
import sys, struct
sys.path.insert(0,'.')
from lib import read, TEXT_VA, TEXT_SIZE
from macho import func_containing
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
def refs(tgt):
    out=[]
    page_lo=tgt & ~0xfff
    n=TEXT_SIZE
    tb=read(TEXT_VA,n)
    for i in range(0,len(tb)-4,4):
        w=struct.unpack_from('<I',tb,i)[0]
        if (w & 0x9f000000)!=0x90000000: continue
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=(1<<21)
        rd=w&0x1f
        page=(TEXT_VA+i & ~0xfff)+(imm<<12)
        if page!=page_lo: continue
        for j in range(1,7):
            v=struct.unpack_from('<I',tb,i+4*j)[0]
            rn=(v>>5)&0x1f
            if rn!=rd: continue
            op=v & 0xffc00000
            # ADD (imm) 64-bit: 0x91000000; LDR/STR 64: 0xf9400000/0xf9000000; 32: 0xb9400000/0xb9000000
            if op==0x91000000:
                imm12=(v>>10)&0xfff
                if (v>>22)&1: imm12<<=12
                a=page+imm12
                if a==tgt: out.append((TEXT_VA+i+j,'add',rd))
            elif op in (0xf9400000,0xf9000000,0xb9400000,0xb9000000):
                imm12=((v>>10)&0xfff)*(8 if op in (0xf9400000,0xf9000000) else 4)
                a=page+imm12
                if a==tgt: out.append((TEXT_VA+i+j,{0xf9400000:'ldr64',0xf9000000:'str64',0xb9400000:'ldr32',0xb9000000:'str32'}[op],rd))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        t=int(a,0); rs=refs(t)
        print("target %x refs=%d"%(t,len(rs)))
        for va,kind,rd in rs:
            f=func_containing(va)
            print("  %x %-5s x%d  in func %s"%(va,kind,rd,hex(f[0]) if f else None))
