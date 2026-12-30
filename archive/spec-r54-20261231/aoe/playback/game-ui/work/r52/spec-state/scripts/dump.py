#!/usr/bin/env python3
"""dump.py VA LEN [outfile] -- disassemble; optional callers via --callers."""
import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-state/scripts')
from lib import dis
if __name__=='__main__':
    va=int(sys.argv[1],0); n=int(sys.argv[2],0)
    print(dis(va,n))
