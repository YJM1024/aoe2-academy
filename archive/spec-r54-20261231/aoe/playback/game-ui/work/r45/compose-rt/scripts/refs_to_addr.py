#!/usr/bin/env python3
"""Find ADRP+ADD (and ADRP+ADRP+ADD) references to a target VA in __TEXT."""
import struct, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
buf=open(BIN,'rb').read()[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
tgt=int(sys.argv[1],16)
res=[]
for i in range(len(buf)//4-2):
    w=struct.unpack_from('<I',buf,i*4)[0]
    # ADRP: bits 31 =1 (op), 28..24=10000
    if (w & 0x9F000000)==0x90000000:
        immlo=(w>>29)&3; immhi=(w>>5)&0x7FFFF
        imm=(immhi<<2)|immlo
        if imm&(1<<20): imm-=1<<21
        page=(TEXT_VA+i*4)&~0xFFF
        base=(page+(imm<<12))&0xffffffffffffffff
        # look ahead for ADD imm
        for j in range(i+1, min(i+4, len(buf)//4)):
            w2=struct.unpack_from('<I',buf,j*4)[0]
            if (w2 & 0xFF800000)==0x91000000:  # ADD (immediate) 64-bit
                sh=(w2>>22)&1; imm12=(w2>>10)&0xFFF
                if sh: imm12<<=12
                if base+imm12==tgt: res.append(TEXT_VA+i*4)
for r in res[:80]: print(hex(r))
print('total',len(res))
