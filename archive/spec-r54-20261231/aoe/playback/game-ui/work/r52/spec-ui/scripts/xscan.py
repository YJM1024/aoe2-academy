#!/usr/bin/env python3
"""Scan a function range for all BL calls and adrp string refs; print summary."""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-ui/scripts')
import aoe, ui
from q import REFS
from dis2 import istr
_BYVA={}
for tgt,lst in REFS.items():
    for va,k in lst:
        if k in ('add','ldr','str'): _BYVA[va]=tgt

def bltargets(lo,hi):
    d=aoe.data()
    out=[]
    for va in range(lo,hi,4):
        ins=struct.unpack_from('<I',d,va-aoe.BASE)[0]
        op=ins & 0xFC000000
        if op in (0x94000000,0x14000000):
            imm=ins & 0x3FFFFFF
            if imm & 0x2000000: imm-=0x4000000
            t=va+imm*4
            out.append((va,t,'bl' if op==0x94000000 else 'b'))
    return out

def bl_all(lo,hi):
    return bltargets(lo,hi)

def strings(lo,hi):
    out=[]
    for va in range(lo,hi,4):
        t=_BYVA.get(va)
        if t is not None:
            s=istr(t)
            if s: out.append((va,s))
    return out

if __name__=='__main__':
    lo=int(sys.argv[1],16); hi=int(sys.argv[2],16)
    for va,t,k in bl_all(lo,hi):
        print('%x %s %x fn=%x'%(va,k,t,ui.fstart(t) or 0))
    print('--- strings')
    for va,s in strings(lo,hi):
        print('%x %s'%(va,s))
