#!/usr/bin/env python3
"""Fast raw instruction scan: find ADRP to a page followed within N instructions by an access at given offset.
Read-only. Usage: raw_refs.py 0x1059ee000 0xaf8 [span=6]"""
import sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
page=int(sys.argv[1],0); off=int(sys.argv[2],0); span=int(sys.argv[3]) if len(sys.argv)>3 else 8
# decode adrp: bit31=1 (op), immlo bits 30:29, immhi bits 23:5, Rd bits 4:0
hits=[]
n=len(text)//4
for i in range(n):
    w=int.from_bytes(text[i*4:i*4+4],'little')
    if (w & 0x9f000000) != 0x90000000: continue
    immhi=(w>>5)&0x7ffff; immlo=(w>>29)&3
    imm=(immhi<<2)|immlo
    if imm & 0x100000: imm-=0x200000
    rd=w&0x1f
    pc=TEXT_VA+i*4
    base=(pc & ~0xfff)+(imm<<12)
    if base!=page: continue
    # look ahead for load/add with offset
    for j in range(1,span+1):
        if i+j>=n: break
        w2=int.from_bytes(text[(i+j)*4:(i+j)*4+4],'little')
        # ldr (imm) 64-bit: 0xF9400000 mask page; unsigned offset imm12 bits 21:10; rn bits 9:5
        if (w2 & 0xffc00000)==0xf9400000:
            imm12=(w2>>10)&0xfff; rn=(w2>>5)&0x1f
            if rn==rd and (imm12<<3)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "ldr64 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0xb9400000:
            imm12=(w2>>10)&0xfff; rn=(w2>>5)&0x1f
            if rn==rd and (imm12<<2)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "ldr32 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0xf9000000:
            imm12=(w2>>10)&0xfff; rn=(w2>>5)&0x1f
            if rn==rd and (imm12<<3)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "str64 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0xb9000000:
            imm12=(w2>>10)&0xfff; rn=(w2>>5)&0x1f
            if rn==rd and (imm12<<2)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "str32 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0xa9400000:  # ldp x
            imm7=(w2>>15)&0x7f; rn=(w2>>5)&0x1f
            if imm7 & 0x40: imm7-=0x80
            if rn==rd and (imm7<<3)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "ldp64 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0xa9000000:  # stp x
            imm7=(w2>>15)&0x7f; rn=(w2>>5)&0x1f
            if imm7 & 0x40: imm7-=0x80
            if rn==rd and (imm7<<3)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "stp64 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0x29000000:  # stp w
            imm7=(w2>>15)&0x7f; rn=(w2>>5)&0x1f
            if imm7 & 0x40: imm7-=0x80
            if rn==rd and (imm7<<2)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "stp32 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0x29400000:  # ldp w
            imm7=(w2>>15)&0x7f; rn=(w2>>5)&0x1f
            if imm7 & 0x40: imm7-=0x80
            if rn==rd and (imm7<<2)==off:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "ldp32 rn=x%d" % rn, "%x"%((base+off))))
        if (w2 & 0xffc00000)==0x91000000:  # add imm
            imm12=(w2>>10)&0xfff; sh=(w2>>22)&1
            rn=(w2>>5)&0x1f
            if rn==rd and imm12==off and not sh:
                hits.append(("%x"%pc, "%x"%(pc+j*4), "add rn=x%d"%rn, "%x"%((base+off))))
for h in hits: print(*h)
print("total", len(hits))
