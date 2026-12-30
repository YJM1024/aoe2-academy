#!/usr/bin/env python3
"""Scan ADRP+ADD/LDR targets across the whole read-only data region of __TEXT
(cstring + const + objc/ustring) and resolve each target to a printable string if any.
Outputs data/rodata_refs.tsv: va \t kind \t nrefs \t first_refs \t string"""
import struct, sys, re

BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF = 0x14000
TEXT_VA = 0x100014000
TEXT_SIZE = 0x3daaa80
D = open(BIN, 'rb').read()
LO = 0x1040851e0
HI = 0x1046dc000


def va2off(va):
    return va - 0x100000000


def read_str(va, maxlen=200):
    o = va2off(va)
    if o < 0 or o >= len(D):
        return None
    e = D.find(b'\0', o, o + maxlen)
    if e < 0:
        return None
    b = D[o:e]
    if len(b) < 3:
        return ''
    if all(32 <= c < 127 or c in (9, 10, 13) for c in b):
        return b.decode('latin1')
    return None


def scan():
    buf = D[TEXT_OFF:TEXT_OFF + TEXT_SIZE]
    n = len(buf) // 4
    adrp = {}
    res = {}
    for i in range(n):
        ins = struct.unpack_from('<I', buf, i * 4)[0]
        va = TEXT_VA + i * 4
        if (ins & 0x9F000000) == 0x90000000:
            immlo = (ins >> 29) & 3
            immhi = (ins >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= (1 << 21)
            adrp[ins & 31] = (va & ~0xFFF) + (imm << 12)
            continue
        rn = (ins >> 5) & 31
        if rn not in adrp:
            continue
        page = adrp[rn]
        tgt = None
        if (ins & 0xFF800000) == 0x91000000:
            imm12 = (ins >> 10) & 0xFFF
            if (ins >> 22) & 1:
                imm12 <<= 12
            tgt = page + imm12
        elif (ins & 0xFFC00000) == 0xF9400000:
            tgt = page + ((ins >> 10) & 0xFFF) * 8
        if tgt is not None and LO <= tgt < HI:
            res.setdefault(tgt, []).append(va)
    return res


if __name__ == '__main__':
    res = scan()
    out = []
    nstr = 0
    for va, refs in res.items():
        s = read_str(va)
        if s is None:
            continue
        nstr += 1
        out.append((va, refs, s))
    with open('data/rodata_refs.tsv', 'w') as f:
        for va, refs, s in out:
            f.write('%x\t%d\t%s\t%s\n' % (va, len(refs), ','.join('%x' % r for r in refs[:8]), s.replace('\t', ' ').replace('\n', ' ')))
    print('targets', len(res), 'printable strings', nstr)
