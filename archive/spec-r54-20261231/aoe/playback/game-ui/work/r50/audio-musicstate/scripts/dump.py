#!/usr/bin/env python3
"""Disassemble N bytes at VA from Mac AoE2DE binary using capstone."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
va=int(sys.argv[1],0); n=int(sys.argv[2],0) if len(sys.argv)>2 else 0x200
off=0x14000+(va-0x100014000)
for ins in md.disasm(data[off:off+n], va):
    print('%x: %-8s %s'%(ins.address, ins.mnemonic, ins.op_str))
    if ins.mnemonic in ('ret','br','b') and ins.mnemonic!='bl':
        if ins.mnemonic in ('ret',) or (ins.mnemonic=='b' and not ins.op_str.startswith('#')): break
