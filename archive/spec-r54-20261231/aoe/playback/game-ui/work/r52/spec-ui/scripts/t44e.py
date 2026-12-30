import sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
def scan(f):
    outs=[]
    for ins in MD.disasm(d[f-aoe.BASE:f-aoe.BASE+ui.fsize(f)], f):
        ops=ins.operands
        for o in ops:
            if o.type==ARM64_OP_MEM and o.mem.base!=ARM64_REG_SP and 0x228<=o.mem.disp<0x7b0 and ins.mnemonic.startswith(('str','stp','stur')):
                outs.append((ins.address, hex(o.mem.disp), ins.mnemonic, ins.op_str))
    return outs
for f in [0x102912148,0x10331925c,0x1030cae38,0x103312f0c,0x102f25d70,0x10331a010,0x10295699c]:
    o=scan(f)
    print(hex(f), len(o)); 
    for x in o[:12]: print('   ',hex(x[0]),x[1],x[2],x[3])
