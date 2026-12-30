#!/usr/bin/env python3
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); BASE=0x100000000
lo=0x14000; n=0x3daaa80
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM); md.detail=True
out=[]
for i in md.disasm(d[lo:lo+n], BASE+lo):
    if i.mnemonic.startswith(('str','stp')) and '#0x318' in i.op_str and 'sp' not in i.op_str:
        out.append(i)
print(len(out))
for i in out: print(hex(i.address), i.mnemonic, i.op_str)
