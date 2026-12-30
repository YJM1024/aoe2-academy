#!/usr/bin/env python3
"""List instructions (unsigned imm offset) touching a struct offset (ldr/str x/w, q) in __TEXT."""
import struct, sys
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
off=int(sys.argv[1],16); lo=int(sys.argv[2],16) if len(sys.argv)>2 else 0; hi=int(sys.argv[3],16) if len(sys.argv)>3 else 0xFFFFFFFFFFFFFFFF
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
n=len(buf)//4
hits=[]
for i in range(n):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    va=TEXT_VA+i*4
    if not (lo<=va<hi): continue
    # unsigned immediate load/store: (op & 0x3B000000)==0x39000000 style; simply decode bits 21..10
    top=ins & 0xFFC00000
    # LDR/STR (unsigned imm) with 64/32-bit: classes 0xF9000000 (64-bit), 0xB9000000 (32), 0x3D000000 (simd 128), 0xBD000000 (simd 32), 0x3D800000? etc
    if (top & 0x3B000000)==0x39000000 or (top & 0x3B000000)==0x39000000:
        imm=((ins>>10)&0xFFF)<<2 if (ins>>26)&1 else ((ins>>10)&0xFFF)<<2
        # scale: size bits [31:30]
        size=(ins>>30)&3
        imm12=(ins>>10)&0xFFF
        if (ins>>26)&1: imm12<<=12
        val=imm12<<size if size<4 else imm12<<4
        if val==off:
            hits.append((va,ins))
print(len(hits))
for va,ins in hits[:120]:
    print(f'{va:#x} {ins:08x}')
