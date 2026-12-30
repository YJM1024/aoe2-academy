#!/usr/bin/env python3
"""Find adrp+add pairs forming 0x1059ef8f0 (byte read by SetHealthBarColors as trough index)."""
import struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); BASE=0x100000000
lo=0x14000; n=0x3daaa80
w=struct.unpack_from('<%dI'%(n//4), d, lo)
out=[]
for i in range(len(w)-5):
    ins=w[i]
    if (ins & 0x9F000000) != 0x90000000: continue
    rd=ins&0x1f
    imm=((ins>>29)&3)<<12 | ((ins>>5)&0x7ffff)
    if imm&0x40000: imm-=0x80000
    if BASE + imm != 0x1059ef000: continue
    for k in range(1,5):
        ins2=w[i+k]
        if (ins2 & 0xFFC00000)==0x91000000 and (ins2&0x1f)==rd:
            imm12=(ins2>>10)&0xfff
            if imm12==0x8f0:
                out.append(f"{(BASE+lo+i*4):x}")
                break
open('evidence/refs-1059ef8f0.txt','w').write('\n'.join(out)+'\n')
print(len(out)); print(' '.join(out))
