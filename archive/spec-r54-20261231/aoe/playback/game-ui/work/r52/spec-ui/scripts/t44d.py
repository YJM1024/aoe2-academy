import sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from capstone.arm64 import *
import aoe, ui
d=aoe.data(); MD=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); MD.detail=True
for lo,hi in [(0x1028f0000,0x102b10000),(0x103400000,0x103e00000)]:
    for ins in MD.disasm(d[lo-aoe.BASE:hi-aoe.BASE], lo):
        ops=ins.operands
        for o in ops:
            if o.type==ARM64_OP_MEM and o.mem.base!=ARM64_REG_SP and o.mem.disp in (0x210,0x218,0xa10):
                if ins.mnemonic.startswith(('str','ldr','bl')):
                    print(hex(ins.address), ins.mnemonic, ins.op_str, 'fn', hex(ui.fstart(ins.address)))
                    break
