#!/usr/bin/env python3
"""Find all str/ldr instructions with a given unsigned immediate offset in __TEXT, print VA+word and whether str or ldr."""
import struct, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
want=int(sys.argv[1],16)
hits=[]
for i in range(len(buf)//4):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    if ((ins>>27)&7)==7 and ((ins>>24)&3)==1:
        size=(ins>>30)&3
        imm12=(ins>>10)&0xFFF
        val=imm12<<size if size<4 else imm12<<4
        if val==want and (ins>>22)&1==0:  # unsigned offset (bit22=0)
            op=(ins>>22)&1
            kind='STR' if ins&0x80000000 else 'LDR'
            # bit 30..31: size 00=byte,01=half,10=word,11=x
            sz=(ins>>30)&3
            pass
            hits.append((TEXT_VA+i*4, ins, kind, sz))
for va,ins,kind,sz in hits[:500]:
    print(f'{va:#x} {ins:08x} {kind}{[8,16,32,64][sz]}')
print('total',len(hits))
