#!/usr/bin/env python3
"""Scan whole __TEXT once, record (ins_va, target, kind) for adrp+add and adrp+ldr; pickle to refs.pkl."""
import struct, pickle, sys
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read()
buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
n=len(buf)//4
adrp={}
res={}   # target -> list of (va, kind)
for i in range(n):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    va=TEXT_VA+i*4
    if (ins & 0x9F000000)==0x90000000:
        immlo=(ins>>29)&3; immhi=(ins>>5)&0x7FFFF; imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=(1<<21)
        adrp[ins&31]=(va&~0xFFF)+(imm<<12)
        continue
    rd=ins&31; rn=(ins>>5)&31
    top=(ins>>24)&0x3F
    if rn in adrp:
        page=adrp[rn]
        if top in (0x39,0x79,0xB9,0xF9):
            imm12=((ins>>10)&0xFFF)<<((ins>>30)&3)
            if top in (0x39,0x79,0xB9,0xF9):
                pass
            tgt=page+imm12
            res.setdefault(tgt,[]).append((va,'ldr' if ((ins>>22)&1) else 'str'))
        elif (ins & 0xFF800000)==0x91000000:
            imm12=(ins>>10)&0xFFF
            if (ins>>22)&1: imm12<<=12
            tgt=page+imm12
            res.setdefault(tgt,[]).append((va,'add'))
            if rd!=31: adrp[rd]=tgt
            continue
        elif (ins & 0x7F800000)==0x39000000 or (ins & 0x3B800000)==0x38000000:
            # ldur/stur unscaled
            imm9=(ins>>12)&0x1FF
            if imm9&0x100: imm9-=0x200
            tgt=page+(imm9<<((ins>>30)&3))
            res.setdefault(tgt,[]).append((va,'ldur' if ((ins>>22)&1) else 'stur'))
        elif (ins & 0x7F800000)==0x39000000:
            pass
    if rd!=31 and not ((ins & 0xFF800000)==0x91000000):
        adrp.pop(rd,None)
pickle.dump(res, open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-ui/scripts/refs.pkl','wb'), protocol=4)
print('targets', len(res))
