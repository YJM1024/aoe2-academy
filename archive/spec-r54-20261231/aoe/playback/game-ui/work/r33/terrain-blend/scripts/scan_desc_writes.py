#!/usr/bin/env python3
"""Find code touching the runtime terrain descriptor table (stride 0x1f0, global 0x1059ee000+0xb00 -> +0x5fc0):
scan __text for reads/writes at offsets 0x60/0x64/0x38/0xf8 combined with stride 0x1f0."""
import sys
sys.path.insert(0, '/private/tmp/pycam')
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
md.detail=False
OUT='tmp/desc_access.txt'
lines=[]
for ins in md.disasm(data, TEXT_VA):
    o=ins.op_str
    if '#0x1f0' in o or ('0x60]' in o and ins.mnemonic in ('str','stur','strb','strh')) or ('0x64]' in o):
        lines.append(f"{ins.address:x}: {ins.mnemonic} {o}")
open(OUT,'w').write('\n'.join(lines))
print(len(lines))
