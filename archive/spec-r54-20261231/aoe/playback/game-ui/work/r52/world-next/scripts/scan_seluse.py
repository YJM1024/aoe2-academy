import sys,struct
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); text=d[:0x47d8000]
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
page=0x105663000
slot=sys.argv[1]
for i in range(0,len(text)-4,4):
    w=struct.unpack_from('<I',text,i)[0]
    if (w & 0x9f000000)!=0x90000000: continue
    va=0x100000000+i
    immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff; imm=(immhi<<2)|immlo
    if imm&(1<<20): imm-=1<<21
    if (va&~0xfff)+(imm<<12)!=page: continue
    ins=list(md.disasm(text[i:i+40],va))
    s=" ; ".join(x.mnemonic+" "+x.op_str for x in ins[:5])
    if "add " in ins[1].mnemonic+" "+ins[1].op_str if len(ins)>1 else False:
        pass
    if len(ins)>2 and ins[1].mnemonic=="add" and ("#"+slot) in ins[1].op_str and ins[2].mnemonic.startswith("ldr"):
        print("%x: %s"%(va,s))
