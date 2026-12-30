#!/usr/bin/env python3
"""Find code references to an absolute string address (adrp page + add imm)."""
import struct, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE=0x100000000
d=open(BIN,'rb').read()
def refs(addr):
    page=addr & ~0xfff; off=addr & 0xfff
    hits=[]
    for offi in range(0,len(d)-8,4):
        w=struct.unpack_from('<I',d,offi)[0]
        if (w & 0x9f000000)==0x90000000:
            immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
            imm=(immhi<<2)|immlo
            if imm & (1<<20): imm-=(1<<21)
            if ((BASE+offi)&~0xfff) + (imm<<12)==page:
                for j in range(1,8):
                    w2=struct.unpack_from('<I',d,offi+4*j)[0]
                    if (w2&0xff800000)==0x91000000:
                        if ((w2>>10)&0xfff)==off:
                            hits.append(BASE+offi)
                            break
    return hits
if __name__=='__main__':
    for a in sys.argv[1:]:
        print(hex(int(a,0)), [hex(h) for h in refs(int(a,0))])
