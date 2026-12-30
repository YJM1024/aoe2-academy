#!/usr/bin/env python3
"""One-pass index: BL/B call graph + string literals table. Writes callgraph.pkl."""
import struct, pickle, re, os
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
BASE=0x100000000
TOFF=0x14000; TVA=0x100014000; TS=0x3daaa80
D=open(BIN,'rb').read()
buf=D[TOFF:TOFF+TS]
cg={}
n=len(buf)//4
for i in range(n):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    op=ins & 0xFC000000
    if op==0x94000000 or op==0x14000000:
        imm=ins & 0x3FFFFFF
        if imm & 0x2000000: imm-=0x4000000
        va=TVA+i*4
        t=va+imm*4
        cg.setdefault(t,[]).append((va,1 if op==0x94000000 else 0))
pickle.dump(cg,open(os.path.join(os.path.dirname(__file__),'callgraph.pkl'),'wb'))
print('callgraph targets',len(cg))
