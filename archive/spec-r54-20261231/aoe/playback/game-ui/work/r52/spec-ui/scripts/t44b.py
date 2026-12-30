import sys, pickle
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
hits={}
for lo,hi in [(0x1028f0000,0x102b10000),(0x103400000,0x103e00000)]:
    for ins in MD.disasm(d[lo-aoe.BASE:hi-aoe.BASE], lo):
        ops=ins.operands
        hit=False; why=''
        if ops and ops[0].type==ARM64_OP_REG and ops[0].reg==ARM64_REG_SP: continue
        if ins.mnemonic in ('add','sub','adds') and len(ops)==3 and ops[2].type==ARM64_OP_IMM:
            imm=ops[2].imm
            if ins.mnemonic=='add' and 0x228<=imm<=0x7a8: hit=True; why='add %#x'%imm
        if ops and ops[0].type==ARM64_OP_MEM and 0<=ops[0].mem.disp<=0x7a8 and ins.mnemonic.startswith(('ldr','str','ldp','stp','ldur','stur','ldaxr','stlxr')):
            pass
        if hit:
            f=ui.fstart(ins.address); hits.setdefault(f,[]).append((ins.address,why,ins.mnemonic,ins.op_str))
for f in sorted(hits,key=lambda x:-len(hits[x]))[:30]:
    print(hex(f), ui.fsize(f), len(hits[f]), hits[f][:3])
pickle.dump(hits,open('t44b.pkl','wb'))
