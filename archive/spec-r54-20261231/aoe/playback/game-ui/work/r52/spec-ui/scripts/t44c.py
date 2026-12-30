import sys, pickle
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
hits={}
for lo,hi in [(0x1028f0000,0x102b10000),(0x103400000,0x103e00000)]:
    for ins in MD.disasm(d[lo-aoe.BASE:hi-aoe.BASE], lo):
        if not ins.mnemonic.startswith(('str','stp','stur','stxr','ldadd','stadd')): continue
        ops=ins.operands
        offs=[]
        for o in ops:
            if o.type==ARM64_OP_MEM and o.mem.base!=ARM64_REG_SP and 0x228<=o.mem.disp<=0x7a0:
                offs.append(o.mem.disp)
            if o.type==ARM64_OP_REG and o.reg==ARM64_REG_SP and ins.mnemonic in('str','stp'):
                offs=[]
        if offs:
            f=ui.fstart(ins.address); hits.setdefault(f,[]).append((ins.address,[hex(x) for x in offs],ins.mnemonic,ins.op_str))
for f in sorted(hits,key=lambda x:-len(hits[x]))[:30]:
    print(hex(f), ui.fsize(f), len(hits[f]), hits[f][:4])
pickle.dump(hits,open('t44c.pkl','wb'))
