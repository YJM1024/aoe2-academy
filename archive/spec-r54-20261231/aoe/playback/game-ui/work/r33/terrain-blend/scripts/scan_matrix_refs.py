#!/usr/bin/env python3
"""Scan __text for adrp/add (or ldr) sequences that reference the blend matrix at 0x104d38168."""
import sys, struct
sys.path.insert(0, '/private/tmp/pycam')
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
TARGET=0x104d38168
adr={}
hits=[]
# linear scan, decodestring in large chunks
for ins in md.disasm(data, TEXT_VA):
    m=ins.mnemonic; ops=ins.op_str
    if m=='adrp':
        try:
            reg=ops.split(',')[0].strip(); imm=int(ops.split('#')[1],16)
        except Exception: continue
        adr[reg]=imm
    else:
        # check for add reg, reg2, #0x168 or ldr ... [reg2, #0x168]
        page=None
        for reg,imm in list(adr.items()):
            if f'[{reg}, #0x168]' in ops or f'[{reg},#0x168]' in ops or ops.endswith('0x168'):
                pass
        if '0x168' in ops:
            # find base register
            for reg,imm in adr.items():
                if imm==0x104d38000 and (f'[{reg},' in ops or ops.split(',')[1].strip()==reg if ',' in ops else False):
                    hits.append((ins.address, f"{m} {ops}"))
print(len(hits))
for a,t in hits[:80]: print(hex(a),t)
