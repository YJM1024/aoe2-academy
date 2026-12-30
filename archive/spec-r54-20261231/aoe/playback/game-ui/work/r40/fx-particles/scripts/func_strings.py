#!/usr/bin/env python3
"""For each function start:end (hex, from mac_unwind_funcs.json), list referenced cstrings and BL targets."""
import sys, struct, bisect
from capstone import *
from capstone.arm64 import *
B = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d = open(B, 'rb').read()
TEXT_OFF, TEXT_SIZE, BASE = 0x14000, 0x3daaa80, 0x100000000
md = Cs(CS_ARCH_ARM64, CS_MODE_ARM); md.detail = True

def cstr(o, n=90):
    e = d.find(b'\0', o, o + n)
    s = d[o:e]
    try: t = s.decode('utf-8')
    except: return None
    if all(32 <= ord(c) < 127 or c in '\n\t' for c in t) and len(t) > 2: return t
    return None

def scan(lo, hi):
    strs = []; calls = []
    page = 0; regs = {}
    for ins in md.disasm(d[lo:hi], BASE + lo):
        m = ins.mnemonic
        if m == 'adrp':
            rd = ins.operands[0].reg
            imm = ins.operands[1].imm
            regs[rd] = imm - BASE
        elif m == 'add' and len(ins.operands) == 3 and ins.operands[1].type == ARM64_OP_REG and ins.operands[2].type == ARM64_OP_IMM:
            src = ins.operands[1].reg; imm = ins.operands[2].imm
            if src in regs:
                tgt = regs[src] + imm
                s = cstr(tgt)
                if s: strs.append((ins.address - BASE, hex(tgt), s))
        elif m == 'bl':
            t = ins.operands[0].imm
            calls.append(t - BASE)
    return strs, calls

if __name__ == '__main__':
    for a in sys.argv[1:]:
        lo, hi = [int(x, 16) for x in a.split(':')]
        strs, calls = scan(lo, hi)
        print('== func', hex(lo), hex(hi), 'len', hi-lo)
        for x in strs: print('  str', hex(x[0]), x[1], repr(x[2]))
        print('  calls', len(calls), ' '.join('0x%x' % c for c in calls))
