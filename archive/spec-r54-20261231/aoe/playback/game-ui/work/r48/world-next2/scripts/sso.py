#!/usr/bin/env python3
"""Dump std::string-like objects (SSO: inline if byte+0x17 < 0x80 else ptr at [0]+maybe) read-only."""
import sys,struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
SEGS=[(0x100000000,0x47d8000,0),(0x1047d8000,0x324000,0x47d8000),(0x104afc000,0xf10000,0x4afc000)]
data=open(BIN,'rb').read()
def off(va):
    for base,size,fo in SEGS:
        if base<=va<base+size: return fo+(va-base)
    return None
def rd(va,n=64):
    o=off(va); return data[o:o+n]
for a in sys.argv[1:]:
    va=int(a,0); b=rd(va,32)
    if b[0x17]&0x80:
        p=struct.unpack_from('<Q',b,0)[0]; n=struct.unpack_from('<q',b,8)[0]
        s=rd(p,n & 0xff)
        print(hex(va),"LONG ptr",hex(p),"len",n&0xff,repr(s.split(b'\0')[0][:60]))
    else:
        s=b.split(b'\0')[0]
        print(hex(va),"SSO",repr(s[:40]), "b17=%#x"%b[0x17])
