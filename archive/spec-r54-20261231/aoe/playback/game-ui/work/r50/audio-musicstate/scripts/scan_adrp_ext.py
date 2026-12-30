#!/usr/bin/env python3
"""Find ADRP+ADD/LDR code refs to targets that may have ANY low-12 offset (target VA exact)."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True
targets={int(a,0) for a in sys.argv[1:]}
found={t:[] for t in targets}
for off in range(0,len(text)-4,4):
    w=int.from_bytes(text[off:off+4],'little')
    if (w & 0x9f000000)==0x90000000:
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=1<<21
        va=TEXT_VA+off
        pg=(va & ~0xfff)+(imm<<12)
        for t in targets:
            if (t & ~0xfff)!=pg: continue
            start=max(0,off-8); chunk=text[start:off+40]
            insns=list(md.disasm(chunk,TEXT_VA+start))
            for i,ins in enumerate(insns):
                if ins.address!=va: continue
                rd=ins.reg_name(ins.operands[0].reg) if ins.operands else None
                for j in range(i+1,min(i+6,len(insns))):
                    n=insns[j]
                    if n.mnemonic in ('add','ldr','ldrb','ldrh','ldrsw','ldrsh','ldurb') and rd and rd in n.op_str and ('#0x%x'%(t&0xfff) in n.op_str or ('#0x%x'%(t&0xff)) in n.op_str and (t&0xfff)<256):
                        found[t].append((hex(va),hex(n.address),n.mnemonic,n.op_str)); break
for t in sorted(found):
    print(hex(t),len(found[t]))
    for h in found[t][:12]: print('   ',h)
