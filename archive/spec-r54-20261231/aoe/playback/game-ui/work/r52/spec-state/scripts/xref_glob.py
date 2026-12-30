#!/usr/bin/env python3
"""Find ADRP+ADD/LDR/STR xrefs to data target(s). Usage: xref_glob.py TARGET_ADDR [window]"""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-state/scripts')
from lib import TEXTBUF, TEXT_VA
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
def scan(target):
    md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    hits=[]
    # linear decode of whole text is heavy; do raw pattern: ADRP sets page; find adrp then scan next ~40 insns
    n=len(TEXTBUF)
    for i in range(0,n-4,4):
        w=int.from_bytes(TEXTBUF[i:i+4],'little')
        if (w & 0x9f000000)==0x90000000:  # ADRP
            rd=w&0x1f
            imm=((w>>5)&0x7ffff)<<2 | ((w>>29)&3)
            imm=imm<<12
            if imm & (1<<32): imm-=(1<<34)
            pc=TEXT_VA+i
            page=(pc & ~0xfff)+imm
            if page<=target<page+0x1000:
                # look ahead 60 insns for ADD/LDR/STR with rd same reg and imm
                base=i+4; found=[]
                for j in range(0,60):
                    o=base+j*4
                    if o>=n: break
                    w2=int.from_bytes(TEXTBUF[o:o+4],'little')
                    # ADD imm / LDR / STR unsigned imm with rn=rd
                    if (w2 & 0xffc00000)==0x91000000 and (w2&0x1f)==rd:  # ADD imm 64bit
                        imm12=(w2>>10)&0xfff; sh=(w2>>22)&1
                        if sh: imm12<<=12
                        if page+imm12==target:
                            found.append((TEXT_VA+o,'add'))
                    if (w2 & 0x3b000000)==0x39000000 and (w2>>5&0x1f)==rd:  # LDR/STR unsigned imm
                        sz=(w2>>30)&3; opc=(w2>>22)&3
                        imm12=((w2>>10)&0xfff)<<sz
                        if page+imm12==target:
                            found.append((TEXT_VA+o,'ldr/str sz%d'%sz))
                if found:
                    hits.append((pc,found))
    return hits
if __name__=='__main__':
    t=int(sys.argv[1],0)
    h=scan(t)
    print("xrefs to %x: %d adrp sites"%(t,len(h)))
    for pc,f in h:
        print("  adrp @%x ->"%pc, ', '.join("%s@%x"%(k,a) for a,k in f))
