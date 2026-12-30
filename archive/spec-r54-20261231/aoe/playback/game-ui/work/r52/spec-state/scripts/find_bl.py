#!/usr/bin/env python3
"""Find BL callers of target VA(s) in __TEXT (arm64)."""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-state/scripts')
from lib import TEXTBUF, TEXT_VA
def callers(tgt):
    out=[]
    n=len(TEXTBUF)
    for i in range(0,n-4,4):
        w=int.from_bytes(TEXTBUF[i:i+4],'little')
        if (w & 0xfc000000)==0x94000000:
            imm=w & 0x03ffffff
            if imm & 0x02000000: imm-=0x04000000
            t=TEXT_VA+i+imm*4
            if t==tgt: out.append(TEXT_VA+i)
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        tgt=int(a,0); c=callers(tgt)
        print("target %x callers=%d"%(tgt,len(c)))
        for x in c[:80]: print("   %x"%x)
