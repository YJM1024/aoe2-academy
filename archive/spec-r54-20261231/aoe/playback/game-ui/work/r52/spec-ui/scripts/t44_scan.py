import sys, pickle
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
def scan(lo,hi):
    hits={}
    for ins in MD.disasm(d[lo-aoe.BASE:hi-aoe.BASE], lo):
        ops=ins.operands
        off=None
        if ops and ops[0].type==ARM64_OP_MEM and ops[0].mem.disp>=0x220 and ops[0].mem.disp<=0x650:
            off=ops[0].mem.disp
        if off is not None:
            f=ui.fstart(ins.address)
            hits.setdefault(f,set()).add(off)
    return hits
H={}
for lo,hi in [(0x102a60000,0x102b10000),(0x1034e0000,0x103e00000),(0x1028f0000,0x102a60000)]:
    for f,s in scan(lo,hi).items():
        H.setdefault(f,set()).update(s)
for f in sorted(H,key=lambda x:-len(H[x]))[:25]:
    print(hex(f), ui.fsize(f), sorted(hex(x) for x in H[f]))
pickle.dump(H,open('t44_scan.pkl','wb'))
