#!/usr/bin/env python3
"""Write disassembly excerpts for cited functions to evidence/."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import dis
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'evidence')
REGIONS = {
 'view-ctor-102f9f5c4.txt': [(0x102f9f5c4, 0x3a0), (0x102f9f860, 0x80)],
 'project-core-102fb16a4.txt': [(0x102fb16a4, 0x50), (0x102fb16f0, 0x300)],
 'scale-k-init-setter.txt': [(0x102cb40d8, 0x90), (0x102cb4154, 0x90)],
 'cam-position-immediate-103401918.txt': [(0x103401918, 0x170), (0x103401a7c, 0x10)],
 'cam-position-smooth-103412814.txt': [(0x103412814, 0xd0)],
 'cam-position-tick-103407534.txt': [(0x103407534, 0xc0)],
 'cam-zoom-102ca9818.txt': [(0x102ca9818, 0x70), (0x102ca9870, 0x3b0)],
 'script-xsSetViewPosition-1034d1610.txt': [(0x1034d1610, 0x160)],
 'script-xsSetZoom-1034d1830.txt': [(0x1034d1830, 0xd0)],
 'option-e-consumers-10378a858.txt': [(0x10378a858, 0xb0), (0x102ca2680, 0x50)],
 'cam-zoom-ticks-1034f16d0.txt': [(0x1034f16d0, 0x50), (0x1034f2570, 0x50)],
}
os.makedirs(OUT, exist_ok=True)
for fn, regs in REGIONS.items():
    with open(os.path.join(OUT, fn), 'w') as f:
        for va, n in regs:
            f.write('; ---- %#x (%#x bytes) ----\n' % (va, n))
            f.write(dis(va, n) + '\n')
    print(fn, os.path.getsize(os.path.join(OUT, fn)))
