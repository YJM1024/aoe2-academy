#!/usr/bin/env python3
"""List non-stack accesses to the dispatcher queue fields (+0xa18/+0xa38/+0xa40) in the UI code region only."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_MEM
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
want={0xa18,0xa38,0xa40}
for ins in md.disasm(text, TEXT_VA):
    if not (0x102000000 <= ins.address < 0x103800000): continue
    if ins.mnemonic not in ('ldr','str','ldrb','strb','ldrh','strh','ldur','stur','ldar','stlr','ldp','stp'): continue
    for op in ins.operands:
        if op.type==ARM64_OP_MEM and op.mem.disp in want:
            b=ins.reg_name(op.mem.base)
            if b in ('sp','wsp'): continue
            print(hex(ins.address), ins.mnemonic, ins.op_str)
