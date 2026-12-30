#!/usr/bin/env python3
"""Linear adrp-tracker: report every load/store/add whose effective address falls in [lo,hi).
Usage: scanrefs.py LO HI [--writes] ; prints va, kind, target."""
import struct, sys

BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF = 0x14000
TEXT_VA = 0x100014000
TEXT_SIZE = 0x3daaa80

D = open(BIN, 'rb').read()


def scan(lo, hi, start=None, end=None):
    buf = D[TEXT_OFF:TEXT_OFF + TEXT_SIZE]
    n = len(buf) // 4
    adrp = {}
    res = []
    for i in range(n):
        ins = struct.unpack_from('<I', buf, i * 4)[0]
        va = TEXT_VA + i * 4
        if start is not None and not (start <= va < end):
            continue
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
        # ADR? skip
        op6 = ins & 0x3B000000
        # integer load/store unsigned immediate: (op0 x x 1 1 1) => bits 29:27 = 111 and bit26=0
        if ((ins >> 24) & 0x3F) in (0x39, 0x79, 0xB9, 0xF9) and rn in adrp:
            imm12 = (ins >> 10) & 0xFFF
            size = (ins >> 30) & 3
            if (ins >> 24) & 0x40:
                imm12 <<= 12  # unscaled form (LDUR/STUR)
            addr = adrp[rn] + (imm12 << size if ((ins >> 24) & 0x3F) in (0x39, 0x79, 0xB9, 0xF9) else imm12)
            if lo <= addr < hi:
                kind = 'ldr' if ((ins >> 22) & 1) else 'str'
                res.append((va, kind, addr, ins))
        if ((ins >> 24) & 0x3F) in (0x39, 0x79, 0xB9, 0xF9) and ((ins >> 24) & 0x40):
            # unscaled ldur/stur
            imm9 = (ins >> 12) & 0x1FF
            if imm9 & 0x100:
                imm9 -= 0x200
            if rn in adrp:
                size = (ins >> 30) & 3
                addr = adrp[rn] + (imm9 << size)
                if lo <= addr < hi:
                    kind = 'ldur' if ((ins >> 22) & 1) else 'stur'
                    res.append((va, kind, addr, ins))
        if ((ins & 0xFF800000) == 0x91000000) and rn in adrp:
            imm12 = (ins >> 10) & 0xFFF
            if (ins >> 22) & 1:
                imm12 <<= 12
            addr = adrp[rn] + imm12
            if lo <= addr < hi:
                res.append((va, 'add', addr, ins))
            if rd != 31:
                adrp[rd] = addr
        # clobber approximations: any instruction writing rd != 31 and not above
        elif rd != 31 and op6 not in (0x39000000,):
            adrp.pop(rd, None)
    return res


if __name__ == '__main__':
    lo = int(sys.argv[1], 16)
    hi = int(sys.argv[2], 16)
    for va, kind, addr, ins in scan(lo, hi):
        print('%x %-4s -> %x (%08x)' % (va, kind, addr, ins))
