#!/usr/bin/env python3
"""Read-only: list stores whose destination covers [obj+0x54] (stp w at #0x50 .. ) in 0x10343f000..0x103442000."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
lo=0x10343f000-TEXT_VA; hi=0x103442000-TEXT_VA
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
for ins in md.disasm(text[lo:hi], TEXT_VA+lo):
    if ins.mnemonic.startswith('st') and ('#0x54]' in ins.op_str or '#0x50]' in ins.op_str or '#0x4c]' in ins.op_str):
        print("%x: %s %s" % (ins.address, ins.mnemonic, ins.op_str))
