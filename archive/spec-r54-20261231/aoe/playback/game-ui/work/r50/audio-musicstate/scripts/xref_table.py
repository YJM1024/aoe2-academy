#!/usr/bin/env python3
"""Raw ADRP+ADD/LDR page scan for references to given target VAs in the Mac AoE2DE binary.
Usage: xref_table.py 0x10464479c [0x...]
Prints instruction VA of the adrp that forms the page and any ADD/LDR resolving to target within +-8 insns."""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-engine/scripts')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True
def xrefs(target):
    page=target & ~0xfff
    out=[]
    for off in range(0,len(text)-4,4):
        w=int.from_bytes(text[off:off+4],'little')
        if (w & 0x9f000000)==0x90000000:
            immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
            imm=(immhi<<2)|immlo
            if imm & (1<<20): imm-=1<<21
            va=TEXT_VA+off
            pg=(va & ~0xfff)+(imm<<12)
            if pg!=page: continue
            start=max(0,off-8); chunk=text[start:off+40]
            insns=list(md.disasm(chunk,TEXT_VA+start))
            for i,ins in enumerate(insns):
                if ins.address!=va: continue
                rd=ins.reg_name(ins.operands[0].reg) if ins.operands else None
                # find next up to 4 insns using rd in add/ldr with immediate equal low 12 bits
                for j in range(i+1,min(i+5,len(insns))):
                    n=insns[j]
                    if n.mnemonic in ('add','ldr','ldrb','ldrh','ldrsw') and rd and rd in n.op_str and '#0x%x'%(target&0xfff) in n.op_str:
                        out.append((va,n.address,n.mnemonic,n.op_str))
                        break
    return out
for a in sys.argv[1:]:
    t=int(a,0)
    print(hex(t),'xrefs:',len(xrefs(t)))
    for va,na,m,ops in xrefs(t)[:40]:
        print('  ',hex(va),hex(na),m,ops)
