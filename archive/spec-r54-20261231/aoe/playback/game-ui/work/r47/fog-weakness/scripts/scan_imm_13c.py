#!/usr/bin/env python3
"""Scan text for every instruction whose op_str mentions an immediate 0x13c (or 0x14c) - to find
non-immediate/address-computed references to the FogWeakness field sub+0x13c."""
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
for ins in md.disasm(text, TEXT_VA):
    o=ins.op_str
    if '#0x13c' in o and ins.mnemonic in ('add','sub','mov','movz','movk','adr','ldr','str','ldur','stur','ldp','stp','cmp'):
        print("%x %s %s" % (ins.address, ins.mnemonic, o))
