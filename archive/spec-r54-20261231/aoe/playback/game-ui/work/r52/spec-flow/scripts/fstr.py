#!/usr/bin/env python3
"""List string constants / globals referenced by a function (by VA or range). Usage: fstr.py VA [--all VA2 ...]"""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import *
from macho import func_containing
def refmap(lo, hi):
    out=[]; page={}
    # decode adrp, add imm, ldr imm
    tb=read(lo, hi-lo)
    for i in range(0,len(tb)-4,4):
        va=lo+i; w=struct.unpack_from('<I',tb,i)[0]
        if (w & 0x9f000000)==0x90000000:
            immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
            imm=(immhi<<2)|immlo
            if imm & (1<<20): imm-=(1<<21)
            page[w&0x1f]=(va&~0xfff)+(imm<<12); continue
        op=w & 0xff800000; rd=w&0x1f; rn=(w>>5)&0x1f
        if rn in page:
            base=page[rn]
            if op in (0x91000000,):
                imm=(w>>10)&0xfff
                if (w>>22)&1: imm<<=12
                out.append((va,base+imm,'addr',rd)); page.pop(rd,None); continue
            if op==0xf9400000:
                imm=((w>>10)&0xfff)*8
                out.append((va,base+imm,'ldr64',rd)); page.pop(rd,None); continue
            if op==0xb9400000:
                imm=((w>>10)&0xfff)*4
                out.append((va,base+imm,'ldr32',rd)); page.pop(rd,None); continue
            if op==0x90000000: pass
        if (w & 0x9f000000)==0x90000000: continue
        if rd in page and op not in (0x91000000,0xf9400000,0xb9400000):
            page.pop(rd,None)
    return out
def func_strings(f0, f1):
    res=refmap(f0,f1); strs=[]; others=[]
    for va,t,kind,rd in res:
        s=None
        try:
            b=read(t,120)
            if b and all(32<=c<127 or c in (9,10,13) for c in b[:max(1,min(len(b),40))]):
                z=b.find(b'\0')
                if z>2: s=b[:z].decode('latin1')
        except Exception: pass
        if s and len(s)>1: strs.append((va,t,kind,s))
        else: others.append((va,t,kind))
    return strs, others
if __name__=='__main__':
    for a in sys.argv[1:]:
        v=int(a,0)
        if v in (0x10290c5c0,):
            f0,f1=0x10290c5c0,0x10290d2dc
        else:
            r=func_containing(v); f0,f1=(r[0],r[1]) if r else (v,v+0x500)
        print("=== func %x..%x"%(f0,f1))
        strs,others=func_strings(f0,f1)
        for va,t,kind,s in strs: print("  %x -> %x (%s) %r"%(va,t,kind,s))
