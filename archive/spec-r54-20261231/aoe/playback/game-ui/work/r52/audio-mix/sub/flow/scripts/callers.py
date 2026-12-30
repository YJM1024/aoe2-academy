import sys
sys.path.insert(0,'scripts')
from lib import *
import struct
def callers_of(targets):
    """scan all exec segments once for BL/B targeting any target"""
    tset=set(targets); res={t:[] for t in targets}
    for name,vmaddr,vmsize,fileoff,filesize,prot in SEGS:
        if not (prot & 4): continue
        for o in range(fileoff, fileoff+filesize-4, 4):
            w,=struct.unpack_from('<I',data,o)
            if (w & 0xfc000000)==0x94000000:
                imm=w & 0x3ffffff
                if imm & (1<<25): imm-=1<<26
                pc=BASE+o
                t=pc+imm*4
                if t in tset: res[t].append(pc)
    return res
if __name__=='__main__':
    ts=[int(x,16) for x in sys.argv[1:]]
    res=callers_of(ts)
    for t in ts:
        print("target",hex(t))
        for pc in res[t]: print("   called from",hex(pc),"func",hex(func_start_for(pc)) if func_start_for(pc) else None)
