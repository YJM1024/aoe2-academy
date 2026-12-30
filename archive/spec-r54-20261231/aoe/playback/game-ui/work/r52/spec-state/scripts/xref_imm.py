#!/usr/bin/env python3
"""Find instructions with a given unsigned-immediate offset in ldr/ldrh/ldrsh/str forms (base register any).
Usage: xref_imm.py 0x140 0x146 ...   -> prints address, mnemonic, op_str"""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-state/scripts')
from lib import TEXTBUF, TEXT_VA
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
def scan(offs):
    md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    want=set(offs)
    out={o:[] for o in offs}
    for i in range(0,len(TEXTBUF)-4,4):
        w=int.from_bytes(TEXTBUF[i:i+4],'little')
        # LDR unsigned imm: size 00/01/10/11, opc any, offset>>(size) encoded in bits 21:10
        # pattern: (w & 0x3b000000)==0x39000000 for load/store register unsigned offset
        if (w & 0x3b000000)==0x39000000:
            sz=(w>>30)&3
            imm=((w>>10)&0xfff)<<sz
            if imm in want:
                ins=next(md.disasm(TEXTBUF[i:i+4],TEXT_VA+i),None)
                if ins: out[imm].append((TEXT_VA+i,ins.mnemonic,ins.op_str))
    return out
if __name__=='__main__':
    offs=[int(a,0) for a in sys.argv[1:]]
    r=scan(offs)
    for o in offs:
        print("== offset %#x: %d hits"%(o,len(r[o])))
        for a,m,s in r[o][:40]:
            print("  %x: %-8s %s"%(a,m,s))
