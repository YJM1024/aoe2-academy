#!/usr/bin/env python3
"""Find instructions touching dispatcher field +0xa00 (the 0x22 receiver slot) plus nearby +0x9f8..+0xa10."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_MEM, ARM64_OP_IMM
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
want=set(range(0x9f0,0xa11,8))
for ins in md.disasm(text, TEXT_VA):
    if not (0x102000000 <= ins.address < 0x103800000): continue
    hit=False
    if ins.mnemonic in ('ldr','str','ldrb','strb','ldrh','strh','ldur','stur','ldp','stp','ldrsw'):
        for op in ins.operands:
            if op.type==ARM64_OP_MEM and op.mem.disp in want and ins.reg_name(op.mem.base) not in ('sp','wsp'):
                hit=True
    elif ins.mnemonic=='add':
        for op in ins.operands:
            if op.type==ARM64_OP_IMM and op.imm in want:
                hit=True
    if hit: print(hex(ins.address), ins.mnemonic, ins.op_str)
