#!/usr/bin/env python3
"""Find BL callers of a target (file offset) in the macOS arm64 binary, and map to unwind function ranges."""
import sys, json, struct
B = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d = open(B, 'rb').read()
lo, hi = 0x14000, 0x3daaa80 + 0x14000
targets = {int(x, 16): 'T' for x in sys.argv[1:]}
hits = []
# scan 4-byte aligned words in __text for BL imm26
for off in range(lo, hi, 4):
    w = struct.unpack_from('<I', d, off)[0]
    if (w & 0xfc000000) == 0x94000000:
        imm = w & 0x03ffffff
        if imm & 0x02000000: imm -= 0x04000000
        tgt = off + imm * 4
        if tgt in targets:
            hits.append(off)
funcs = json.load(open('/Users/yangjunmin/dsh-workspaces/aoe/work/p1-spec/p1-fx/evidence/mac_unwind_funcs.json'))
import bisect
fs = sorted(funcs, key=lambda a: a[0])
starts = [a[0] for a in fs]
for h in hits:
    i = bisect.bisect_right(starts, h) - 1
    print(hex(h), 'func', hex(fs[i][0]), '-', hex(fs[i][1]))
print('total', len(hits))
