#!/usr/bin/env python3
"""List string/data refs (ADRP+ADD / ADRP+LDR) in an address range. Usage: srefs.py START END"""
import sys, struct
sys.path.insert(0,'.')
from lib import read, TEXT_VA, TEXT_SIZE, vaoff, DATA
from xml.sax.saxutils import escape
def cstr(va):
    o=vaoff(va)
    if o is None: return None
    e=DATA.find(b'\0',o,o+300)
    if e<0: return None
    b=DATA[o:e]
    try: s=b.decode('utf-8')
    except: return None
    if len(s)<2: return None
    if not all(32<=ord(c)<127 for c in s): return None
    return s
def srefs(s,e):
    out=[]; base=read(TEXT_VA,TEXT_SIZE)
    i=0
    tb=read(s,e-s)
    for i in range(0,len(tb)-4,4):
        w=struct.unpack_from('<I',tb,i)[0]
        if (w & 0x9f000000)!=0x90000000: continue
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=(1<<21)
        rd=w&0x1f
        page=((s+i) & ~0xfff)+(imm<<12)
        for j in range(1,8):
            v=struct.unpack_from('<I',tb,i+4*j)[0]
            rn=(v>>5)&0x1f
            if rn!=rd: continue
            op=v & 0xffc00000
            if op==0x91000000:
                imm12=(v>>10)&0xfff
                if (v>>22)&1: imm12<<=12
                a=page+imm12
                st=cstr(a)
                if st: out.append((s+i+j,st))
            elif op in (0xf9400000,0xf9000000,0xb9400000,0xb9000000,0xf9000000):
                imm12=((v>>10)&0xfff)*(8 if op in (0xf9400000,0xf9000000) else 4)
                a=page+imm12
                # pointer in data section to string?
                if 0x104000000<=a<0x105000000:
                    q=struct.unpack_from('<Q',DATA,vaoff(a) or 0)[0] if vaoff(a) else 0
                    if 0x104000000<=q<0x105000000:
                        st=cstr(q)
                        if st: out.append((s+i+j,'[ptr]'+st))
    return out
if __name__=='__main__':
    s=int(sys.argv[1],0); e=int(sys.argv[2],0)
    for a,st in srefs(s,e): print("%x: %s"%(a,st))
