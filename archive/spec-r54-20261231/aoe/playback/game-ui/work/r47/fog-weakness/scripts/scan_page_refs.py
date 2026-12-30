#!/usr/bin/env python3
"""List ADRP target pages for a given page VA, then show add/ldr offsets that point to interesting strings."""
import sys, re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
page=int(sys.argv[1],0); lo_off=int(sys.argv[2],0) if len(sys.argv)>2 else 0; hi_off=int(sys.argv[3],0) if len(sys.argv)>3 else 0xfff
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
regs={}
out=0
for ins in md.disasm(text, TEXT_VA):
    if ins.mnemonic=='adrp':
        m=re.search(r'(x\d+), #(-?0x[0-9a-f]+)', ins.op_str)
        if m: regs[m.group(1)]=int(m.group(2),16)
    else:
        m=re.match(r'(\w+|w\d+|x\d+), (\w+), #(0x[0-9a-f]+)$', ins.op_str)
        if m and m.group(2) in regs and ins.mnemonic in ('add','ldr','ldrb','ldrh','str'):
            val=regs[m.group(2)]+int(m.group(3),16)
            if (val & ~0xfff)==page and lo_off <= (val&0xfff) <= hi_off:
                print("%x  %s %s  val=%x" % (ins.address, ins.mnemonic, ins.op_str, val)); out+=1
                if out>200: break
