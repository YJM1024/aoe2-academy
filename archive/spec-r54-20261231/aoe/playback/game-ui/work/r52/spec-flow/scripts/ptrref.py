#!/usr/bin/env python3
"""Find 8-byte occurrences of a VA in the binary file (vtable / function-pointer tables / literals)."""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS
def fileoff_to_va(off):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if fo<=off<fo+fs:
            return va0+(off-fo)
    return None
def find(v):
    pat=struct.pack('<Q', v)
    out=[]; i=0
    while True:
        j=DATA.find(pat,i)
        if j<0: break
        out.append((fileoff_to_va(j), j)); i=j+1
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        v=int(a,0); r=find(v)
        print("value %x hits=%d"%(v,len(r)))
        for va,off in r[:20]:
            print("   fileoff %#x va %s"%(off, hex(va) if va else None))
            # context: print neighboring words
            if va:
                o=None
                for seg,va0,sz,fo,fs in SEGS:
                    if va0<=va<va0+fs and fo<=off<fo+fs: o=off; break
                if o:
                    ctx=[struct.unpack_from('<Q',DATA,o+k*8)[0] for k in range(-3,4)]
                    print("      ctx:", [hex(c) for c in ctx])
