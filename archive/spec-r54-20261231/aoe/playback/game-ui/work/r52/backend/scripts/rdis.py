#!/usr/bin/env python3
"""Range disassembly: rdis.py START END [--filter regex]"""
import sys, re, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import read
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
def dis_range(s,e,filt=None):
    out=[]
    for ci in MD.disasm(read(s,e-s), s):
        line="%x: %-8s %s"%(ci.address, ci.mnemonic, ci.op_str)
        if filt and not re.search(filt, line): continue
        out.append(line)
    return out
if __name__=='__main__':
    def hx(x): return int(x,0) if x.startswith('0x') or x.isdigit() and len(x)<8 else int(x,16)
    s=hx(sys.argv[1]); e=hx(sys.argv[2])
    filt=sys.argv[3] if len(sys.argv)>3 else None
    for l in dis_range(s,e,filt): print(l)
