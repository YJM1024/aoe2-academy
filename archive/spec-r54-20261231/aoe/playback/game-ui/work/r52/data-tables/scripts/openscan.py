#!/usr/bin/env python3
"""For each BL to a target, print caller fn and any string literals referenced in the
preceding 30 instructions (ADRP+ADD pattern). Read-only."""
import sys, bisect, re
sys.path.insert(0, '../spec-flow/scripts')
import lib, macho
FS = macho.load_func_starts()
def scan(tgt):
    cs = lib.find_bl_callers(tgt)
    out = []
    for c in cs:
        j = bisect.bisect_right(FS, c) - 1
        fn = FS[j]
        # disassemble the 28 instrs before call
        start = max(fn, c - 28 * 4)
        txt = lib.dis(start, c - start + 4)
        addrs = []
        lines = txt.split('\n')
        for k, l in enumerate(lines):
            m = re.search(r'adrp\s+x\d+, #0x([0-9a-f]+)', l)
            if m:
                page = int(m.group(1), 16)
                m2 = re.search(r'add\s+x\d+, x\d+, #0x([0-9a-f]+)', lines[k + 1] if k + 1 < len(lines) else '')
                if m2:
                    va = page + int(m2.group(1), 16)
                    try:
                        s = lib.cstr(va, 80)
                        if s and all(31 < ord(ch) < 127 for ch in s[:20]):
                            addrs.append((va, s))
                    except Exception:
                        pass
        out.append((c, fn, addrs))
    return out
if __name__ == '__main__':
    tgt = int(sys.argv[1], 16)
    r = scan(tgt)
    print('callers', len(r))
    for c, fn, a in r:
        print(hex(c), 'in fn', hex(fn), [ (hex(x), s) for x, s in a ])
