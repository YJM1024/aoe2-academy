#!/usr/bin/env python3
"""Find occurrences of a VA as little-endian 64-bit pointer in the Mac binary (data section)."""
import sys, struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
tgt=int(sys.argv[1],0)
pat=struct.pack('<Q',tgt)
i=0; hits=[]
while True:
    i=data.find(pat,i)
    if i<0: break
    hits.append(i); i+=1
print("n=",len(hits))
for h in hits[:40]:
    print("off=0x%x"%h)
