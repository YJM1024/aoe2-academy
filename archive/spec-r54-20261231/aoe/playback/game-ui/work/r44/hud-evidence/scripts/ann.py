#!/usr/bin/env python3
"""Annotated arm64 slice of the AoE2DE mac binary (read-only).
Usage: ann.py START END [--hex]   (symbols resolved from objdump full disasm when available)
"""
import sys, re, subprocess, os
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE = 0x100000000
D = None
def load():
    global D
    if D is None:
        with open(BIN, 'rb') as f:
            f.seek(0)
            D = f.read()
    return D
def s_at(va):
    d = load(); o = va - BASE
    if 0 <= o < len(d):
        m = re.match(rb'[\x20-\x7e]{3,}', d[o:o+120])
        if m: return m.group().decode('latin1')
    return None
def main():
    start = int(sys.argv[1], 0); end = int(sys.argv[2], 0)
    d = load()
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    pend = {}
    for ins in md.disasm(d[start-BASE:end-BASE], start):
        ann = ''
        if ins.mnemonic == 'adrp':
            p = [x.strip() for x in ins.op_str.split(',')]
            if len(p) == 2:
                try: pend[p[0]] = int(p[1].lstrip('#'), 0)
                except Exception: pass
        elif ins.mnemonic in ('add', 'ldr', 'ldrb', 'ldrh', 'ldrsw', 'ldrsb', 'ldrsh', 'str', 'strb', 'strh', 'strq', 'strd', 'ldrq', 'ldrd'):
            mm = re.match(r'(x\d+|w\d+), (x\d+|w\d+), #(0x[0-9a-fA-F]+|\d+)', ins.op_str)
            if mm and mm.group(1).replace('w','x') == mm.group(2).replace('w','x'):
                reg = mm.group(1).replace('w','x')
                if reg in pend:
                    t = pend[reg] + int(mm.group(3), 0)
                    ann = '; -> %s' % hex(t)
                    s = s_at(t)
                    if s: ann += ' %r' % s[:80]
        print('%x  %-7s %s%s' % (ins.address, ins.mnemonic, ins.op_str, ann))
if __name__ == '__main__':
    main()
