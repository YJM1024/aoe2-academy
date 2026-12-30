#!/usr/bin/env python3
"""probe.py: locate string refs + owning functions.
usage: probe.py <strva_hex> [ctx=40]  -> print each ref va, owning fn (nearest fnstart), and optionally disasm lines around
       probe.py --list <file>  (list of 'va name' lines)
"""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-ui/scripts')
from q import refs
import ui
from dis2 import dis
def fn_of(va):
    return ui.fstart(va)
if __name__=='__main__':
    if sys.argv[1]=='--list':
        for line in open(sys.argv[2]):
            line=line.strip()
            if not line or line.startswith('#'): continue
            parts=line.split()
            a=int(parts[0],16); name=parts[1] if len(parts)>1 else ''
            r=refs(a)
            print('%x %-30s -> %s' % (a,name, ', '.join('%x(%s) fn=%x'%(va,k,fn_of(va) or 0) for va,k in r)))
    else:
        a=int(sys.argv[1],16)
        for va,k in refs(a):
            f=fn_of(va)
            print('ref %x (%s) fn=%x sz=%x'%(va,k,f or 0, ui.fsize(f) if f else 0))
            ctx=int(sys.argv[2]) if len(sys.argv)>2 else 40
            lo=va-ctx*4
            print(dis(lo, ctx*2))
