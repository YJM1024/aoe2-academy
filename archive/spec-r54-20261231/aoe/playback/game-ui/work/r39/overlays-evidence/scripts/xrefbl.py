#!/usr/bin/env python3
"""Find BL callers of target VAs in Mac arm64 Mach-O __text."""
import sys, struct
BASE = 0x100000000
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d = open(BIN,'rb').read()
lo = 0x14000; n = 0x3daaa80
words = struct.unpack_from('<%dI' % (n//4), d, lo)
tg = set(int(x,16) for x in sys.argv[1:])
for i,w in enumerate(words):
    if (w & 0xFC000000) == 0x94000000:
        imm = w & 0x3ffffff
        if imm & 0x2000000: imm -= 0x4000000
        pc = BASE + 0x14000 + i*4
        if pc + imm*4 in tg:
            print(hex(pc), '->', hex(pc + imm*4))
