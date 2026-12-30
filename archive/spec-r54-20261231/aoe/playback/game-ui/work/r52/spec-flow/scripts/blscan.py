#!/usr/bin/env python3
"""Print control-flow listing of a function range: bl targets, b/cond branches, blr, ret. Usage: blscan.py START END [--full]"""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import *
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
s=int(sys.argv[1],0); e=int(sys.argv[2],0)
full='--full' in sys.argv
for ci in md.disasm(read(s,e-s), s):
    m=ci.mnemonic; op=ci.op_str
    if full or m in ('bl','b','br','blr','blraa','ret') or m.startswith('b.') or m in ('cbz','cbnz','tbz','tbnz'):
        print("%x: %-7s %s"%(ci.address,m,op))
