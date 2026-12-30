#!/usr/bin/env python3
"""Annotated disasm: follows adrp+add string refs, prints ASCII strings."""
import sys, struct
sys.path.insert(0,'/private/tmp/pycam')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
from aoe import data, BASE
MD=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
_STR={}
def istr(va):
    if va in _STR: return _STR[va]
    d=data()
    if not (0<=va-BASE<len(d)-4): return ''
    # printable ascii until nul, len>=3
    i=va-BASE
    j=i
    while j<len(d) and 32<=d[j]<127 and j-i<80: j+=1
    s=''
    if j-i>=3 and j<len(d) and d[j]==0: s=d[i:j].decode()
    _STR[va]=s
    return s
def dis(lo, n=60, annot=True):
    d=data()
    out=[]
    pg={}
    for ins in MD.disasm(d[lo-BASE:lo-BASE+n*4], lo):
        s='%x: %-7s %-40s'%(ins.address,ins.mnemonic,ins.op_str)
        if annot:
            m=ins.mnemonic; ops=ins.op_str
            if m=='adrp':
                try:
                    rd=int(ops.split(',')[0].strip()[1:]); pg[rd]=int(ops.split('#')[1],16)
                except Exception: pass
            elif m=='add' and '#' in ops:
                try:
                    a,b=ops.split(',')[:2]; rn=int(b.strip()[1:]); imm=int(ops.split('#')[1],16)
                    if rn in pg: s=istr(pg[rn]+imm)
                except Exception: pass
                s='%x: %-7s %-40s %s'%(ins.address,ins.mnemonic,ins.op_str,s)
            elif m in ('ldr','ldrb','ldrh','ldrsw','str','strb'):
                if 'adrp' not in ops and 'x' in ops.split(',')[0][:2]:
                    pass
            if m=='bl':
                pass
        out.append(s)
    return '\n'.join(out)
if __name__=='__main__':
    lo=int(sys.argv[1],16); n=int(sys.argv[2]) if len(sys.argv)>2 else 60
    print(dis(lo,n))
