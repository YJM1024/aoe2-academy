#!/usr/bin/env python3
"""Find arm64 code references (adrp+add) and literal strings for widget alignment names."""
import struct, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
BASE=0x100000000
# locate __TEXT segment and text section offsets via macho? simple: find the strings
for s in [b'BottomLeft\0', b'TopRight\0', b'CentreCentre\0', b'TopLeft\0']:
    i=d.find(s); print('str',s,hex(BASE+i))
# scan every 4 bytes in whole file for adrp whose page = 0x10414e000
target=0x10414e000
hits=[]
for off in range(0, len(d)-4, 4):
    w=struct.unpack_from('<I', d, off)[0]
    if (w & 0x9f000000)==0x90000000:
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-= (1<<21)
        page=(BASE+off) & ~0xfff
        addr=page + (imm<<12)
        if addr==target:
            hits.append(off)
print('adrp to page hits:', len(hits))
for off in hits:
    for j in range(1, 12):
        w2=struct.unpack_from('<I', d, off+4*j)[0]
        if (w2 & 0xff800000)==0x91000000:  # add imm
            imm12=(w2>>10)&0xfff
            if imm12 in (0x8b4,0x8bd,0x8a2,0x8a3-1):
                print('ref @', hex(BASE+off), hex(BASE+off+4*j), hex(imm12))
