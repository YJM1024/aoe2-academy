#!/usr/bin/env python3
import sys
sys.path.insert(0, '/private/tmp/pycam')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE = 0x100000000
d = open(BIN, 'rb').read()
a = int(sys.argv[1], 16); n = int(sys.argv[2]) if len(sys.argv) > 2 else 80
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
for i, ins in enumerate(md.disasm(d[a-BASE:a-BASE+n*4], a)):
    print('%x: %s %s' % (ins.address, ins.mnemonic, ins.op_str))
    if i > 2 and ins.mnemonic == 'ret':
        break
