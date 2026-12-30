#!/usr/bin/env python3
"""Scan for arm64e chained-fixup rebase pointers: 8-byte words whose low 36 bits == (target - 0x100000000)."""
import sys, struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
for a in sys.argv[1:]:
    t=int(a,0)
    low=t & 0xFFFFFFFFF
    pat=struct.pack('<Q',low)
    i=data.find(pat); hits=[]
    while i>=0:
        hits.append(i); i=data.find(pat,i+1)
    # also try with high 32-ish bits patterns: small endian 8-byte where word&0xFFFFFFFFF==low
    print(hex(t),'cptr hits:',len(hits),[hex(0x100000000+h) for h in hits[:20]])
