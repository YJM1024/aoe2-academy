# R33-COL: Unicorn run of the ORIGINAL bytes for the two open SIMD blocks of the light-map
# generator 0x102960114 (0x1029609a8-0x102960b04 normalise+combine).  Only to read out the
# instruction semantics; no game process is started.
import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct, numpy as np
from unicorn import *
from unicorn.arm64_const import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
BASE=0x30000000; STACK=BASE+0x80000; X19=BASE+0x1000
def run(corners):
    mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(0x102960000,0x10000); o=TEXT_OFF+(0x102960000-TEXT_VA); mu.mem_write(0x102960000, data[o:o+0x10000])
    mu.mem_map(0x104610000,0x20000); mu.mem_write(0x104610000, data[0x4610000:0x4610000+0x20000])
    mu.mem_map(BASE,0x200000)
    mu.mem_map(0x1028d0000,0x1000); mu.mem_write(0x1028d0698, struct.pack('<I',0xd65f03c0))
    def hook(uc, addr, size, ud):
        p0=uc.reg_read(UC_ARM64_REG_X0)
        v=struct.unpack('<3f', uc.mem_read(p0,12))
        l=(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])**0.5
        if l>0 and l==l: uc.mem_write(p0, struct.pack('<3f', v[0]/l, v[1]/l, v[2]/l))
    mu.hook_add(UC_HOOK_CODE, hook, begin=0x1028d0698, end=0x1028d0698)
    mu.reg_write(UC_ARM64_REG_SP,STACK); mu.reg_write(UC_ARM64_REG_X29,STACK+0x1c0)
    mu.reg_write(UC_ARM64_REG_X19,X19)
    mu.mem_write(STACK+0xd8, b'\0'*16)
    mu.mem_write(X19+0x374, struct.pack('<f', 0.8426971))
    # v3 = K*w, s1 = alpha, s0 = K
    for i in range(4): mu.reg_write(UC_ARM64_REG_Q3 if False else UC_ARM64_REG_V3, 0)
    # write vector regs via full 16-byte using Qn
    mu.reg_write(UC_ARM64_REG_X0, 0)
    # set v3.s[i] = K*w[i]; v1.s[0] = alpha ; s0 = K
    K=0.8426971; w=corners['w']; alpha=corners['a']
    v3=struct.pack('<4f', *[K*x for x in w])
    mu.mem_write(STACK+0x5000, v3)
    # load via ldr q3, [literal]? simply emu a tiny stub not possible; use reg_write Q3
    mu.reg_write(UC_ARM64_REG_Q3, int.from_bytes(v3,'little'))
    mu.reg_write(UC_ARM64_REG_Q1, int.from_bytes(struct.pack('<4f',alpha,0,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q0, int.from_bytes(struct.pack('<4f',K,0,0,0),'little'))
    # d14,d15,d13,d8 corner vectors
    mu.reg_write(UC_ARM64_REG_Q14, int.from_bytes(struct.pack('<4f',-1/3,-1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q15, int.from_bytes(struct.pack('<4f',1/3,-1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q13, int.from_bytes(struct.pack('<4f',-1/3,1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q8,  int.from_bytes(struct.pack('<4f',1/3,1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_X24, STACK+0xd8+8)
    mu.emu_start(0x1029609a8, 0x102960b08)
    out=mu.mem_read(STACK+0xd8,16)
    return struct.unpack('<4f',out)
if __name__=='__main__':
    # sanity: four equal weights with alpha makes (w-alpha)=0 corners -> pure corner geometry
    for c in [dict(w=[1,1,1,1],a=1), dict(w=[1.2,0.8,0.9,1.1],a=1.0), dict(w=[0.5,0.5,0.5,0.5],a=0.2), dict(w=[1,0,0,1],a=0.5)]:
        print(c, '->', [round(x,6) for x in run(c)])
