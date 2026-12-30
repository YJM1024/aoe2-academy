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
        if ins.mnemonic in ('add','sub') and len(ops)==3 and ops[2].type==ARM64_OP_IMM and 0x228<=ops[2].imm<0x7b0:
            outs.append((ins.address, hex(ops[2].imm), ins.mnemonic, ins.op_str))
    return outs
for f in [0x102912148,0x10331925c,0x1030cae38,0x103312f0c,0x10291422c,0x10295699c,0x10290c5c0,0x10331a010]:
    o=scan(f); print(hex(f), len(o))
    for x in o[:15]: print('   ',hex(x[0]),x[1],x[2],x[3])
