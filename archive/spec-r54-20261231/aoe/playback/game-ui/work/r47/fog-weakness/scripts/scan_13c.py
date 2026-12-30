#!/usr/bin/env python3
"""Scan the Mac AoE2DE binary for every STR S (32-bit float) with unsigned-offset +0x13c,
and print the containing instruction window. Read-only."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF = 0x14000; TEXT_VA = 0x100014000; TEXT_SIZE = 0x3daaa80
data = open(BIN,'rb').read()
text = data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
hits=[]
for i in range(0, len(text)-4, 4):
    w = int.from_bytes(text[i:i+4],'little')
    # STR (immediate, unsigned offset) S: size=10, V=1, opc=00 -> bits: 1011 1101 00 imm12 Rn Rt
    if (w & 0xbfc00000) != 0xbd000000:
        continue
    imm = (w >> 10) & 0xfff
    if imm*4 != 0x13c:
        continue
    hits.append(TEXT_VA+i)
print("n=",len(hits))
for h in hits:
    off = h - TEXT_VA
    print("=== %x ===" % h)
    lo = max(0, off-64); hi = min(len(text), off+64)
    for ins in md.disasm(text[lo:hi], TEXT_VA+lo):
        mark = " <== " if ins.address == h else " "
        print("%x%s%s %s" % (ins.address, mark, ins.mnemonic, ins.op_str))
