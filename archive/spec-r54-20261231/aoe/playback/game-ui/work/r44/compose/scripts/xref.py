#!/usr/bin/env python3
"""Register-tracking adrp/add xref scanner for the arm64 AoE2DE executable (read-only).
Usage: xref.py <hexaddr> [...]  -> callers that materialize that address (adrp + add/ldr with same reg)
"""
import struct, sys
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80

def scan(targets, window=8):
    data=open(BIN,'rb').read()
    buf=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
    n=len(buf)//4
    res={t:[] for t in targets}
    # last adrp per reg: (va, page)
    adrp={}
    for i in range(n):
        ins=struct.unpack_from('<I',buf,i*4)[0]
        va=TEXT_VA+i*4
        if (ins & 0x9F000000)==0x90000000:
            immlo=(ins>>29)&3; immhi=(ins>>5)&0x7FFFF
            imm=(immhi<<2)|immlo
            if imm & (1<<20): imm-=(1<<21)
            page=(va & ~0xFFF)+(imm<<12)
            rd=ins & 0x1F
            adrp[rd]=(va,page)
            continue
        op=ins & 0xFF800000
        if op in (0x91000000,0xB9400000,0xF9400000):
            rd=ins&0x1F; rn=(ins>>5)&0x1F
            if rn in adrp:
                av,page=adrp[rn]
                if va-av <= window*4:
                    imm12=(ins>>10)&0xFFF
                    if (ins>>22)&1: imm12<<=12
                    addr=page+imm12
                    if addr in res:
                        res[addr].append((va, hex(av)))
    return res

if __name__=='__main__':
    tg=[int(x,16) for x in sys.argv[1:]]
    r=scan(tg)
    for t in tg:
        print(hex(t), len(r[t]))
        for va,av in r[t][:40]:
            print('   ', hex(va), 'adrp', av)
