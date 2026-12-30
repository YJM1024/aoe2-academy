#!/usr/bin/env python3
"""Linear-sweep arm64 disassembler for the local macOS AGE2DE binary.
usage: dis.py <va_hex> <count_insns> [--gap=1]
The r33 script stops at the first undecodable word; this one skips it (4 bytes).
File is mapped at VA-0x100000000 (__TEXT fileoff 0x14000 == VA 0x100014000).
"""
import sys
sys.path.insert(0, '/private/tmp/pycam')
from capstone import *

BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data = open(BIN, 'rb').read()
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)

va = int(sys.argv[1], 16)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
ptr_off = lambda a: a - 0x100000000
off = ptr_off(va)
out = 0
cur = va
count = 0
# decode sequentially; skip invalid words
while count < n and cur < 0x104afc000:
    chunk = data[ptr_off(cur): ptr_off(cur) + 4 * min(n - count + 16, 64)]
    got = 0
    for ins in md.disasm(chunk, cur):
        if ins.address != cur:
            break
        print(f"{ins.address:#x}: {ins.mnemonic} {ins.op_str}")
        cur += ins.size
        count += 1
        got += 1
        if count >= n:
            break
    if got == 0:
        print(f"{cur:#x}: .word {int.from_bytes(data[ptr_off(cur):ptr_off(cur)+4],'little'):#010x}")
        cur += 4
        count += 1
