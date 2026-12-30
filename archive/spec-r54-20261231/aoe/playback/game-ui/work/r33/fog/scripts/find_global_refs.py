import sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
md.detail=False
PAGE=0x1059ee000
hits=[]
adrp={}
n=0
for i in range(0,len(text)-4,4):
    w=int.from_bytes(text[i:i+4],'little')
    # adrp: (w & 0x9f000000) == 0x90000000
    if (w & 0x9f000000)==0x90000000:
        rd=w&0x1f
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=1<<21
        adrp[rd]=(TEXT_VA+i)&~0xfff
        adrp[rd]+=imm<<12
        continue
    # ldr x, [x, #imm12] : (w&0xffc00000)==0xf9400000
    if (w & 0xffc00000)==0xf9400000:
        rn=(w>>5)&0x1f; imm12=(w>>10)&0xfff; rt=w&0x1f
        if rn in adrp and adrp[rn] is not None:
            addr=adrp[rn]+imm12*8
            if addr==PAGE+0xaf8:
                hits.append((TEXT_VA+i, rt))
    # str w, [x, #imm12]: (w & 0xffc00000)==0xb9000000 ; str x: 0xf9000000
    if (w & 0xffc00000) in (0xb9000000, 0xf9000000):
        rn=(w>>5)&0x1f; imm12=(w>>10)&0xfff
        if rn in adrp and adrp[rn]==PAGE and imm12*8 in (0x90,0x98,0xa0):
            hits.append((TEXT_VA+i, 'store_off_%x'%(imm12*8)))
print(len(hits))
for h in hits: print(hex(h[0]), h[1])
