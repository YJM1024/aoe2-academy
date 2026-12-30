#!/usr/bin/env python3
"""Find adrp+add/ldr refs that land in a given address interval (loose window, per-reg tracking)."""
import struct, sys
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
lo=int(sys.argv[1],16); hi=int(sys.argv[2],16)
data=open(BIN,'rb').read()
buf=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
n=len(buf)//4
adrp={}
hits=[]
for i in range(n):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    va=TEXT_VA+i*4
    if (ins & 0x9F000000)==0x90000000:
        immlo=(ins>>29)&3; immhi=(ins>>5)&0x7FFFF
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=(1<<21)
        page=(va & ~0xFFF)+(imm<<12)
        adrp[ins&0x1F]=(va,page)
        continue
    op=ins & 0xFF800000
    rd=ins&0x1F; rn=(ins>>5)&0x1F
    # any register-modifying instr clears adrp for rd (approximate: most instructions with rd==rn other than add/ldr)
    if rn in adrp and op in (0x91000000,0xB9400000,0xF9400000,0x39000000,0x39000000):
        av,page=adrp[rn]
        if va-av<=32*4:
            imm12=(ins>>10)&0xFFF
            if (ins>>22)&1: imm12<<=12
            addr=page+imm12
            if lo<=addr<hi:
                hits.append((va,av,addr))
    if op not in (0x91000000,0xB9400000,0xF9400000):
        if rd!=31: adrp.pop(rd,None)
for h in hits[:80]:
    print(f'{h[0]:#x} adrp@{h[1]:#x} -> {h[2]:#x}')
print('total',len(hits))
