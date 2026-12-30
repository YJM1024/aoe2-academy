#!/usr/bin/env python3
"""Find ADRP+ADD/LDR references to a VA (or page+offset) in Mac binary .text. Read-only."""
import sys, re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
target=int(sys.argv[1],0)
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
regs={}; prev={}
for ins in md.disasm(text, TEXT_VA):
    m=re.match(r'(x\d+), #(-?0x[0-9a-f]+)$', ins.op_str)
    if ins.mnemonic=='adrp' and m:
        regs[m.group(1)]=int(m.group(2),16); prev[m.group(1)]=ins.address
    elif m and m.group(1) in regs and ins.mnemonic in ('add','ldr','ldrb','str','ldrh'):
        mo=re.match(r'\w+, \[(\w+), #(0x[0-9a-f]+)\]$', ins.op_str)
        if mo and mo.group(1) in regs:
            v=regs[mo.group(1)]+int(mo.group(2),16)
            if v==target:
                print("%x (adrp@%x): %s %s" % (ins.address, prev[mo.group(1)], ins.mnemonic, ins.op_str))
