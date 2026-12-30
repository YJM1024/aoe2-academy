#!/usr/bin/env python3
import sys
sys.path.insert(0, '/private/tmp/pycam')
from capstone import *
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000
def dump(va, n_bytes, out=sys.stdout):
    with open(BIN,'rb') as f:
        f.seek(TEXT_OFF + (va - TEXT_VA)); code = f.read(n_bytes)
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM); md.detail=False
    for ins in md.disasm(code, va):
        print("%x: %s %s" % (ins.address, ins.mnemonic, ins.op_str), file=out)
if __name__ == '__main__':
    va = int(sys.argv[1], 16); n = int(sys.argv[2], 16)
    dump(va, n)
