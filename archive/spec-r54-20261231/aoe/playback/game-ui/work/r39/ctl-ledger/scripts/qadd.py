#!/usr/bin/env python3
"""Find ADD/SUB immediate instructions touching the dispatcher queue field offsets, plus BL callers of the enqueue function."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_IMM
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
for ins in md.disasm(text, TEXT_VA):
    if not (0x102000000 <= ins.address < 0x103800000): continue
    if ins.mnemonic in ('add',):
        for op in ins.operands:
            if op.type==ARM64_OP_IMM and op.imm in (0xa18,0xa38,0xa40,0xa48,0xa28,0xa20):
                print(hex(ins.address), ins.mnemonic, ins.op_str); break
