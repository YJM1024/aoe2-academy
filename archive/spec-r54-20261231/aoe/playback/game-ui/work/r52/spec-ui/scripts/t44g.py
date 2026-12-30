import sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
f=0x102912148
ins=list(MD.disasm(d[f-aoe.BASE:f-aoe.BASE+ui.fsize(f)], f))
# find add xN, xM, #imm where imm in group range
for i,ins in enumerate(ins):
    ops=ins.operands
    if ins.mnemonic=='add' and len(ops)==3 and ops[2].type==ARM64_OP_IMM and 0x228<=ops[2].imm<0x648 and ((ops[2].imm-0x228)%0x18==0):
        gi=(ops[2].imm-0x228)//0x18
        print('idx %2d (0x%x) @ %x: %s %s'%(gi,ops[2].imm,ins.address,ins.mnemonic,ins.op_str))
