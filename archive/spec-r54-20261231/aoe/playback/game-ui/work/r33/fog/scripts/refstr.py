import sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
TARGETS={int(x,16) for x in sys.argv[1:]}
# scan all instructions, track adrp+add within window
import collections
hits=[]
# fast: find adrp instructions then check next few insns
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
for i in range(0,len(text)-4,4):
    w=int.from_bytes(text[i:i+4],'little')
    if (w & 0x9f000000)==0x90000000:
        rd=w&0x1f
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff; imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=1<<21
        page=((TEXT_VA+i)&~0xfff)+ (imm<<12)
        # look ahead up to 6 insn for add xd, rd, #imm
        for j in range(1,7):
            ww=int.from_bytes(text[i+4*j:i+4*j+4],'little')
            if (ww & 0xff800000)==0x91000000:  # add imm
                rn=(ww>>5)&0x1f; rd2=ww&0x1f; sh=(ww>>22)&1
                if rn==rd:
                    imm12=(ww>>10)&0xfff
                    va=page+imm12*(1<<(12*sh))
                    if va in TARGETS:
                        hits.append((va, TEXT_VA+i))
for h in hits: print(hex(h[0]),'ref at',hex(h[1]))
