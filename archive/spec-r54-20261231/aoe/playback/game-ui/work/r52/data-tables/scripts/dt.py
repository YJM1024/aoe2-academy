#!/usr/bin/env python3
"""Read-only helper: disassemble a function (its own range only) or a VA range."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'spec-flow', 'scripts'))
import lib, macho
def fn(va, maxn=400):
    r = macho.func_containing(va)
    s, e = r[0], r[1]
    print('# fn %x..%x' % (s, e))
    n = int(e - s)
    out = lib.dis(s, n)
    lines = out.split('\n')
    for l in lines[:maxn]: print(l)
def rng(va, n):
    print(lib.dis(va, n))
if __name__ == '__main__':
    a = int(sys.argv[1], 16)
    if len(sys.argv) > 2 and sys.argv[2] == '-r':
        rng(a, int(sys.argv[3], 16))
    else:
        fn(a, int(sys.argv[2]) if len(sys.argv) > 2 else 400)
