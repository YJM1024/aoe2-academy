#!/usr/bin/env python3
"""Find ADRP x,page + LDR x,[x,#imm] refs to exact addresses (base=0x1049fd000 page)."""
import sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
want={int(a,0):[] for a in sys.argv[1:]}
for off in range(0,len(text)-4,4):
    w=int.from_bytes(text[off:off+4],'little')
    if (w & 0x9f000000)==0x90000000:
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=1<<21
        va=TEXT_VA+off
        pg=(va & ~0xfff)+(imm<<12)
        for t in want:
            if (t & ~0xfff)!=pg: continue
            lo=t&0xfff
            for j in range(1,10):
                w2=int.from_bytes(text[off+4*j:off+4*j+4],'little')
                # LDR (unsigned offset) 64-bit: size=11 111 0 01 01 imm12 Rn Rt -> 0xf9400000 mask 0xffc00000
                if (w2 & 0xffc00000)==0xf9400000:
                    imm12=((w2>>10)&0xfff)*8
                    if imm12==lo:
                        want[t].append(('LDR',hex(va),hex(TEXT_VA+off+4*j)))
                # ADD/STR
                if (w2 & 0xffc00000)==0xf9000000:
                    imm12=((w2>>10)&0xfff)*8
                    if imm12==lo: want[t].append(('STR',hex(va),hex(TEXT_VA+off+4*j)))
for t,v in want.items():
    print(hex(t),len(v),v[:16])
