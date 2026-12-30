#!/usr/bin/env python3
"""Find raw pointer references (8-byte LE) and adrp-page refs to target VAs in the binary file."""
import sys, struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
for a in sys.argv[1:]:
    t=int(a,0)
    pat=struct.pack('<Q',t)
    i=data.find(pat)
    hits=[]
    while i>=0:
        hits.append(i)
        i=data.find(pat,i+1)
    print(hex(t),'raw-ptr hits:',len(hits),[hex(0x100000000+h) for h in hits[:20]])
