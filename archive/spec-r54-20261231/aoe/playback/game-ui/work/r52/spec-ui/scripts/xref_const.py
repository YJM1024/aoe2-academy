import sys, struct
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
def find(target, lo=0x102800000, hi=0x104000000):
    out=[]
    pg={}
    for ins in MD.disasm(d[lo-aoe.BASE:hi-aoe.BASE], lo):
        ops=ins.operands
        if ins.mnemonic=='adrp' and len(ops)==2 and ops[0].reg not in pg:
            pg[ops[0].reg]=ops[1].imm
        if ins.mnemonic=='add' and len(ops)==3 and ops[2].type==ARM64_OP_IMM and ops[1].type==ARM64_OP_REG:
            base=pg.get(ops[1].reg)
            if base is not None and base+ops[2].imm==target:
                out.append((ins.address, ui.fstart(ins.address)))
    return out
if __name__=='__main__':
    t=int(sys.argv[1],16)
    for a,f in find(t): print(hex(a),'fn',hex(f),'size',ui.fsize(f))
