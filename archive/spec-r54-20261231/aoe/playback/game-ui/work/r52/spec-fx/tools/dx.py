#!/usr/bin/env python3
"""Spec-fx disassembly helper over Mac arm64 binary. Usage:
  dx.py dis VA [NBYTES] [--full]
  dx.py calls VA
  dx.py callers VA
  dx.py funcinfo VA
  dx.py funcs TEXT...
"""
import sys, struct, bisect
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS, TEXT_VA, TEXT_OFF, TEXT_SIZE, read, dis
import macho
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)

def finfo(va):
    f=macho.func_containing(va)
    return f

def listing(va, end=None, full=True):
    if end is None:
        f=macho.func_containing(va)
        end=f[1] if f else va+0x400
    out=[]
    for ci in MD.disasm(read(va,end-va), va):
        out.append((ci.address,ci.mnemonic,ci.op_str))
    return out

def fmt(addr,m,op):
    s="%x: %-8s %s"%(addr,m,op)
    if '#0x' in op:
        # annotate bl targets if in text
        if m=='bl':
            try:
                t=int(op.split('#')[1],16)
                f=macho.func_containing(t)
                s+="  ; func %x..%x"%(f[0],f[1]) if f else ''
            except Exception: pass
    return s

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='dis':
        va=int(sys.argv[2],0)
        n=int(sys.argv[3],0) if len(sys.argv)>3 and not sys.argv[3].startswith('--') else None
        end=va+2*n if n else None
        for a,m,op in listing(va,end): print(fmt(a,m,op))
    elif cmd=='calls':
        va=int(sys.argv[2],0)
        L=listing(va)
        for a,m,op in L:
            if m in ('bl','b') and '#0x' in op:
                t=int(op.split('#')[1],16)
                f=macho.func_containing(t) if TEXT_VA<=t<TEXT_VA+TEXT_SIZE else None
                print("%x: %s %x %s"%(a,m,t,("func %x"%(f[0])) if f else ''))
    elif cmd=='callers':
        tgt=int(sys.argv[2],0)
        from lib import find_bl_callers
        for a in find_bl_callers(tgt): print("%x"%a)
    elif cmd=='funcinfo':
        va=int(sys.argv[2],0)
        print([hex(x) if x else None for x in macho.func_containing(va)])
    elif cmd=='funcs':
        for va in sys.argv[2:]:
            print(hex(int(va,0)), macho.func_containing(int(va,0)))
