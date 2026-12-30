#!/usr/bin/env python3
"""Find all instructions referencing offset 0xec via [reg,#0xec] (read-only)."""
import sys
from capstone import *
from capstone.arm64 import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
hits=[]
for ins in md.disasm(text, TEXT_VA):
    if '#0xec' not in ins.op_str: continue
    hits.append("%x: %-6s %s"%(ins.address, ins.mnemonic, ins.op_str))
print("\n".join(hits)); print(len(hits))
