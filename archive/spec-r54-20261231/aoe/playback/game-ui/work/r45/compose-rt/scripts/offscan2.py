#!/usr/bin/env python3
"""Scan __TEXT for unsigned-immediate load/store (any size) with a given offset.
Usage: offscan2.py <hexoff> [loVA hiVA]"""
import struct, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
off=int(sys.argv[1],16); lo=int(sys.argv[2],16) if len(sys.argv)>2 else 0; hi=int(sys.argv[3],16) if len(sys.argv)>3 else 1<<64
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
n=len(buf)//4
hits=[]
for i in range(n):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    va=TEXT_VA+i*4
    if not (lo<=va<hi): continue
    # ld/st immediate unsigned offset: bits 29..27 == 111, bits 25..24 == 01
    if ((ins>>27)&0x7)==0x7 and ((ins>>24)&3)==1:
        size=(ins>>30)&3
        imm12=(ins>>10)&0xFFF
        val=(imm12<<size) if size<4 else (imm12<<4)
        if val==off:
            hits.append((va,ins))
print(len(hits))
for va,ins in hits[:400]:
    print(f'{va:#x} {ins:08x}')
