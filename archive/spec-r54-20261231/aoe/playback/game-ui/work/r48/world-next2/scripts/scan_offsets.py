#!/usr/bin/env python3
"""Scan the Mac binary .text for instructions whose operands mention [xN, #imm] offsets.
Usage: scan_offsets.py 0x308 0x338 ...
Read-only."""
import sys, re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
wanted=[int(a,0) for a in sys.argv[1:]]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.skipdata=True
pat=re.compile(r'\[(?:x\d+|w\d+|sp), #(0x[0-9a-f]+)\]')
for ins in md.disasm(text, TEXT_VA):
    for m in pat.finditer(ins.op_str):
        v=int(m.group(1),16)
        if v in wanted:
            print("%x: %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
