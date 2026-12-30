#!/usr/bin/env python3
"""List call sites of settings getter 0x1028ebf54 with preceding mov w1,#imm."""
import sys, struct
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); BASE=0x100000000
lo=0x14000; n=0x3daaa80
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
words=struct.unpack_from('<%dI'%(n//4), d, lo)
target=int(sys.argv[1],16)
want=set(int(x,16) for x in sys.argv[2:]) if len(sys.argv)>2 else None
hits=[]
for i,w in enumerate(words):
    if (w & 0xFC000000) == 0x94000000:
        imm=w&0x3ffffff
        if imm&0x2000000: imm-=0x4000000
        pc=BASE+lo+i*4
        if pc+imm*4==target:
            # look back 5 insns for mov w1,#imm
            st=max(0,i-6)
            ins=list(md.disasm(d[lo+st*4:lo+(i+1)*4], BASE+lo+st*4))
            key=None
            for x in ins[-4:]:
                if x.mnemonic=='mov' and x.op_str.startswith('w1, #'):
                    key=int(x.op_str.split('#')[1],0)
            hits.append((pc,key))
for pc,key in hits:
    if want is None or key in want:
        print(hex(pc), key)
print('total calls',len(hits),file=sys.stderr)
