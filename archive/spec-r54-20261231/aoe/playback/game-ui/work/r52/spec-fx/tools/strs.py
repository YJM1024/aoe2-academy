#!/usr/bin/env python3
"""Find ascii strings in DATA and optionally xrefs (adrp/add) that point at them."""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS
def find_str(s, limit=20):
    b=s.encode() if isinstance(s,str) else s
    out=[]; i=0
    while True:
        j=DATA.find(b,i)
        if j<0: break
        outc=DATA.find(b'\0',j)
        out.append((j, DATA[j:outc+"0".encode().__len__()] if False else DATA[j:outc][:80]))
        i=j+1
        if len(out)>limit: break
    return out
def off_to_va(off):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if fo<=off<fo+fs: return va0+(off-fo)
    return None
if __name__=='__main__':
    for s in sys.argv[1:]:
        for off,b in find_str(s):
            print(hex(off), hex(off_to_va(off) or 0), b[:60])
