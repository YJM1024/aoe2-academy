#!/usr/bin/env python3
"""Find code that loads global dispatcher pointer at 0x105708280 and then touches queue fields near +0xa18."""
import struct
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
t=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
# adrp+ldr [rd,#0x280] on page 0x105708000
hits=[]
for off in range(0,len(t)-8,4):
    w=struct.unpack_from('<I',t,off)[0]
    if (w & 0x9f000000)==0x90000000:
        rd=w&0x1f; imm=((w>>5)&0x7ffff)<<2 | ((w>>29)&3)
        if imm & (1<<20): imm-=(1<<21)
        pc=TEXT_VA+off
        if (pc & ~0xfff)+(imm<<12)!=0x105708000: continue
        w2=struct.unpack_from('<I',t,off+4)[0]
        if (w2 & 0xffc00000)==0xf9400000 and (w2&0x1f)==rd and ((w2>>10)&0xfff)==0x280:
            hits.append((pc,rd))
print('dispatcher global ldr sites',len(hits))
for pc,rd in hits:
    # scan next 400 bytes for unsigned-offset load/store with disp 0xa18/0xa38/0xa40
    o=pc-TEXT_VA
    for k in range(4, 800, 4):
        w=struct.unpack_from('<I',t,o+k)[0]
        if (w & 0xffc00000) in (0xb9400000,0xf9400000,0xb9000000,0xf9000000) and ((w>>10)&0xfff) in (0xa18,0xa38,0xa40):
            print('  near',hex(pc),'k',k,hex(TEXT_VA+pc-TEXT_VA+k),'disp',hex((w>>10)&0xfff)); break
