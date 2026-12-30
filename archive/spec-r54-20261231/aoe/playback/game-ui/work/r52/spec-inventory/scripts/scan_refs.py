#!/usr/bin/env python3
"""Linear adrp tracker: for string targets in __cstring, report referencing instruction VAs.
Emits TSV: string_va \t string \t ref_va ..."""
import struct, sys, re

BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF = 0x14000
TEXT_VA = 0x100014000
TEXT_SIZE = 0x3daaa80
D = open(BIN, 'rb').read()


def _off(va):
    return va - 0x100000000 if va < 0x1047d8000 else 0x47d8000 + (va - 0x1047d8000)


def build_string_map(lo, hi):
    """scan cstring section, map address->string"""
    out = {}
    i = _off(lo)
    e = _off(hi)
    while i < e:
        j = D.find(b'\0', i, e)
        if j < 0:
            break
        if j - i >= 3:
            out[0x100000000 + i if i < 0x47d8000 else 0x1047d8000 + (i - 0x47d8000)] = D[i:j].decode('latin1', 'replace')
        i = j + 1
    return out


def scan_string_refs(lo, hi):
    """return {target_va: [ref_vas]} for adrp+add/ldr whose target in [lo,hi)."""
    smap = build_string_map(lo, hi)
    buf = D[TEXT_OFF:TEXT_OFF + TEXT_SIZE]
    n = len(buf) // 4
    adrp = {}
    res = {}
    text_base = TEXT_VA
    for i in range(n):
        ins = struct.unpack_from('<I', buf, i * 4)[0]
        va = text_base + i * 4
        if (ins & 0x9F000000) == 0x90000000:
            immlo = (ins >> 29) & 3
            immhi = (ins >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= (1 << 21)
            page = (va & ~0xFFF) + (imm << 12)
            adrp[ins & 31] = page
            continue
        rd = ins & 31
        rn = (ins >> 5) & 31
        if rn not in adrp:
            continue
        page = adrp[rn]
        # add xd, xn, #imm12 : 0x91 / 0x11 (64-bit add)
        if (ins & 0xFF800000) == 0x91000000:
            imm12 = (ins >> 10) & 0xFFF
            if (ins >> 22) & 1:
                imm12 <<= 12
            tgt = page + imm12
            if lo <= tgt < hi:
                res.setdefault(tgt, []).append(va)
        # ldr xd,[xn,#imm12] : 0xF9400000 (8-byte unscaled offset form)
        elif (ins & 0xFFC00000) == 0xF9400000:
            imm12 = ((ins >> 10) & 0xFFF) * 8
            tgt = page + imm12
            if lo <= tgt < hi:
                res.setdefault(tgt, []).append(va)
    return smap, res


if __name__ == '__main__':
    lo = int(sys.argv[1], 16)
    hi = int(sys.argv[2], 16)
    smap, res = scan_string_refs(lo, hi)
    print('strings', len(smap), 'referenced', len(res), file=sys.stderr)
    for tgt, refs in res.items():
        print('%x\t%s\t%s' % (tgt, smap.get(tgt, '?').replace('\t', ' '), ','.join('%x' % r for r in refs)))
