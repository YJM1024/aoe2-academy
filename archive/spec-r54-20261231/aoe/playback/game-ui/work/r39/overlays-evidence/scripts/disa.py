#!/usr/bin/env python3
"""Disassemble a VA range from Mac binary (capstone arm64)."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE = 0x100000000
def main():
    lo = int(sys.argv[1], 16); hi = int(sys.argv[2], 16)
    d = open(BIN, 'rb').read()
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    for ins in md.disasm(d[lo-BASE:hi-BASE], lo):
        print(f"{ins.address:x}: {ins.mnemonic} {ins.op_str}")
main()
