#!/usr/bin/env python3
"""Disassemble a VA range from the game binary (arm64). Usage: disasm_range.py start end"""
import sys, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
s=int(sys.argv[1],16); e=int(sys.argv[2],16)
for ci in md.disasm(buf[s-TEXT_VA:e-TEXT_VA], s):
    print(f"{ci.address:x}: {ci.bytes.hex()}   {ci.mnemonic} {ci.op_str}")
