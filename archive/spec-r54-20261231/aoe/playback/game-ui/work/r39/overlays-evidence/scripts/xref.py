#!/usr/bin/env python3
"""Find ADRP(+ADD) references to target VAs in Mac arm64 Mach-O __text. Read-only."""
import sys, struct
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-sprites/tools')
from macho import MachO
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"

def load():
    m = MachO(BIN)
    t = m.text
    raw = m.data[t['off']:t['off']+t['size']]
    words = struct.unpack_from('<%dI' % (len(raw)//4), raw, 0)
    return m, t, words

def xref_va(target):
    m, t, words = load()
    out = []
    page_target = target & ~0xfff
    for i, w in enumerate(words):
        if (w & 0x9F000000) != 0x90000000: continue
        imm = (((w >> 5) & 0x7ffff) << 2) | ((w >> 29) & 3)
        if imm & (1 << 20): imm -= (1 << 21)
        pc = t['addr'] + i*4
        if (pc & ~0xfff) + (imm << 12) != page_target: continue
        for j in range(1, 4):
            w2 = words[i+j]
            # ADD (imm) 64-bit: sf=1 op=0 S=0
            if (w2 & 0xFF800000) == 0x91000000:
                imm12 = (w2 >> 10) & 0xfff
                if w2 & (1 << 22): imm12 <<= 12
                if page_target + imm12 == target:
                    out.append((pc, t['addr'] + (i+j)*4))
                    break
    return out

if __name__ == '__main__':
    for x in sys.argv[1:]:
        for pc, at in xref_va(int(x, 16)):
            print(hex(pc), 'add@', hex(at))
