#!/usr/bin/env python3
"""Scan 32-bit LDR/STR (unsigned imm) to [xN,#imm] of a given byte offset. Usage: fieldscan.py OFF [OFF2..]"""
import sys, struct
sys.path.insert(0,'.')
from lib import TEXT_VA, TEXT_SIZE, read
from macho import func_containing
def scan(off):
    out=[]
    tb=read(TEXT_VA,TEXT_SIZE)
    for i in range(0,len(tb)-4,4):
        w=struct.unpack_from('<I',tb,i)[0]
        if (w & 0xbfc00000) not in (0xb9400000,0xb9000000,0xf9400000,0xf9000000): continue
        sz=8 if (w & 0xc0000000)==0xc0000000 else 4
        imm=((w>>10)&0xfff)*sz
        if imm!=off: continue
        op=(w>>22)&3  # 0 str, 1 ldr, 2 str? actually size bits...
        # bit22-23: 00 STR, 01 LDR for unsigned offset class 11 111 0 01 01 imm
        kind='ldr' if (w & 0x00400000) else 'str'
        rn=(w>>5)&0x1f
        out.append((TEXT_VA+i, kind, sz, rn))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        off=int(a,0); rs=scan(off)
        print("offset %#x: %d accesses"%(off,len(rs)))
        agg={}
        for va,kind,sz,rn in rs:
            f=func_containing(va)[0]
            agg.setdefault((f,kind),[]).append(va)
        for (f,kind),vas in sorted(agg.items()):
            print("   %x %s x%d  first %x"%(f,kind,len(vas),vas[0]))
