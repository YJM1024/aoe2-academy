#!/usr/bin/env python3
"""Disassemble a VA range [start, start+size) from the Mac binary."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()
start=int(sys.argv[1],0); size=int(sys.argv[2],0) if len(sys.argv)>2 else 0x100
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
lo=start-TEXT_VA
for ins in md.disasm(data[TEXT_OFF+lo:TEXT_OFF+lo+size], start):
    print("%x: %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
