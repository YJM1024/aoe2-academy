#!/usr/bin/env python3
import sys,struct
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE=0x100000000
d=open(BIN,'rb').read()
start=int(sys.argv[1],16); n=int(sys.argv[2]) if len(sys.argv)>2 else 60
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
for ins in md.disasm(d[start-BASE:start-BASE+n*4], start):
    print(f"{ins.address:x}: {ins.mnemonic} {ins.op_str}")
