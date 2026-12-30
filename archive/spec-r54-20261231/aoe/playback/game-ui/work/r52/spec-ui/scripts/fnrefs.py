#!/usr/bin/env python3
"""fnrefs.py <fnva> : list string/adrp refs in function, then optionally disasm."""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-ui/scripts')
import struct, aoe, ui
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
MD=Cs(CS_ARCH_ARM64, CS_MODE_ARM); MD.detail=True
from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_REG, ARM64_OP_MEM
def s_at(va):
    d=aoe.data(); i=va-aoe.BASE
    if not (0<=i<len(d)-4): return ''
    j=i
    while j<len(d) and 32<=d[j]<127 and j-i<90: j+=1
    if j-i>=3 and j<len(d) and d[j]==0: return d[i:j].decode('latin1')
    return ''
def refs_in(lo, hi):
    d=aoe.data(); out=[]
    pg={}
    for ins in MD.disasm(d[lo-aoe.BASE:hi-aoe.BASE], lo):
        ops=ins.operands
        if ins.mnemonic=='adrp' and len(ops)>=2 and ops[1].type==ARM64_OP_IMM:
            pg[ops[0].reg]=ops[1].imm
        if ins.mnemonic=='add' and len(ops)>=3 and ops[2].type==ARM64_OP_IMM and ops[1].type==ARM64_OP_REG:
            base=pg.get(ops[1].reg)
            if base is not None:
                t=base+ops[2].imm
                s=s_at(t)
                out.append((ins.address,t,s))
    return out
if __name__=='__main__':
    f=int(sys.argv[1],16)
    hi=f+ui.fsize(f)
    print('fn %x size %x' % (f, ui.fsize(f)))
    for va,t,s in refs_in(f,hi):
        print('%x -> %x %r' % (va,t,s))
