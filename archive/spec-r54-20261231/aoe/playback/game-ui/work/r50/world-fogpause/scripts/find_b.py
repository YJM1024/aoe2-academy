#!/usr/bin/env python3
"""Find B (tail-call) and BL references to target VA in Mac binary text."""
import sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
tgts=[int(x,0) for x in sys.argv[1:]]
for tgt in tgts:
    hits=[]
    for i in range(0,len(text)-4,4):
        w=int.from_bytes(text[i:i+4],'little')
        if (w & 0x7c000000)==0x14000000:  # B or BL
            imm = w & 0x03ffffff
            if imm & 0x02000000: imm -= 0x04000000
            t = TEXT_VA+i + imm*4
            if t==tgt: hits.append((TEXT_VA+i, "BL" if (w&0x80000000) else "B"))
    print("tgt %x n=%d"%(tgt,len(hits)))
    for h,k in hits[:30]: print("  %x %s"%(h,k))
