#!/usr/bin/env python3
"""R52 spec-ui static analysis helpers (read-only on game install)."""
import struct, sys
sys.path.insert(0, '/private/tmp/pycam')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN

BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
BASE = 0x100000000
TEXT_OFF = 0
TEXT_VA = 0x100000000
TEXT_SIZE = 0x47d8000
D = None
MD = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)


def data():
    global D
    if D is None:
        D = open(BIN, 'rb').read()
    return D


def words(va, n):
    d = data()
    return struct.unpack_from('<%dI' % n, d, va - BASE)


def dis(va, n=60, end=None):
    d = data()
    out = []
    for i, ins in enumerate(MD.disasm(d[va - BASE:va - BASE + n * 4], va)):
        out.append('%x: %-8s %s' % (ins.address, ins.mnemonic, ins.op_str))
    return '\n'.join(out)


def dis_between(lo, hi):
    d = data()
    return list(MD.disasm(d[lo - BASE:hi - BASE], lo))


def adrp_addrs(lo=0, hi=None):
    """scan text for adrp+add/ldr sequences; yield (ins_va, target, kind)."""
    d = data()
    buf = d[0x14000:0x14000 + 0x3daaa80]
    hi = hi or 0xFFFFFFFFFFFFFFFF
    n = len(buf) // 4
    adrp = {}
    res = []
    for i in range(n):
        ins = struct.unpack_from('<I', buf, i * 4)[0]
        va = 0x100014000 + i * 4
        if (ins & 0x9F000000) == 0x90000000:
            immlo = (ins >> 29) & 3
            immhi = (ins >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= (1 << 21)
            page = (va & ~0xFFF) + (imm << 12)
            adrp[ins & 0x1F] = (va, page)
            continue
        op = ins & 0xFF800000
        rd = ins & 0x1F
        rn = (ins >> 5) & 0x1F
        if rn in adrp:
            av, page = adrp[rn]
            # add immediate (64) / ldr unsigned / ldr literal-ish
            if op in (0x91000000, 0xF9400000, 0xB9400000, 0x91000000 | 0):
                imm12 = (ins >> 10) & 0xFFF
                if op == 0x91000000 and (ins >> 22) & 1:
                    imm12 <<= 12
                addr = page + imm12
                if lo <= addr < hi:
                    kind = {0x91000000: 'add', 0xF9400000: 'ldr', 0xB9400000: 'ldr32'}[op]
                    res.append((va, addr, kind, av))
        # clobber tracking: conservative
        if op not in (0x91000000, 0xF9400000, 0xB9400000):
            if rd != 31 and rd in adrp and op not in (0x90000000,):
                adrp.pop(rd, None)
    return res


def xref_va(target):
    """all adrp+add/ldr sequences landing exactly on target."""
    out = []
    for va, addr, kind, av in adrp_addrs(target, target + 1):
        if addr == target:
            out.append((va, kind, av))
    return out


def xref_range(lo, hi):
    return adrp_addrs(lo, hi)
