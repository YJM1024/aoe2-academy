#!/usr/bin/env python3
"""W-07: find writes of a double/float-pair at struct offset 0x54 (the MIR message's ageIndex/ageProgress pair) plus
str d / stp s at 0x50..0x58; candidate senders build the message body."""
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_MEM
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
for ins in md.disasm(text, TEXT_VA):
    if not (0x102000000 <= ins.address < 0x103800000): continue
    if ins.mnemonic in ('stp','str','stur'):
        for op in ins.operands:
            if op.type==ARM64_OP_MEM and op.mem.disp in (0x54,) and ins.reg_name(op.mem.base) not in ('sp','wsp'):
                print(hex(ins.address), ins.mnemonic, ins.op_str)
