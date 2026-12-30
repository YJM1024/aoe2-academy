# R33-COL: probe the merge block with random corner inputs; dump normalized corners and the output vector.
import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct, random, math
from unicorn import *
from unicorn.arm64_const import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
BASE=0x30000000; STACK=BASE+0x80000; X19=BASE+0x1000; K=0.8426971
def run(w, a):
    mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    o=TEXT_OFF+(0x102960000-TEXT_VA); mu.mem_map(0x102960000,0x10000); mu.mem_write(0x102960000, data[o:o+0x10000])
    mu.mem_map(0x104610000,0x20000); mu.mem_write(0x104610000, data[0x4610000:0x4610000+0x20000])
    mu.mem_map(0x1028d0000,0x1000); mu.mem_write(0x1028d0698, struct.pack('<I',0xd65f03c0))
    def hook(uc, addr, size, ud):
        p0=uc.reg_read(UC_ARM64_REG_X0); v=struct.unpack('<3f', uc.mem_read(p0,12)); l=math.sqrt(v[0]**2+v[1]**2+v[2]**2)
        if l>0: uc.mem_write(p0, struct.pack('<3f', v[0]/l, v[1]/l, v[2]/l))
    mu.hook_add(UC_HOOK_CODE, hook, begin=0x1028d0698, end=0x1028d0698)
    mu.mem_map(BASE,0x200000); mu.reg_write(UC_ARM64_REG_SP,STACK); mu.reg_write(UC_ARM64_REG_X29,STACK+0x1c0)
    mu.reg_write(UC_ARM64_REG_X19,X19); mu.mem_write(X19+0x374, struct.pack('<f',K)); mu.mem_write(STACK+0xd8, b'\0'*16)
    mu.reg_write(UC_ARM64_REG_Q3, int.from_bytes(struct.pack('<4f',*[K*x for x in w]),'little'))
    mu.reg_write(UC_ARM64_REG_Q1, int.from_bytes(struct.pack('<4f',a,0,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q0, int.from_bytes(struct.pack('<4f',K,0,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q14, int.from_bytes(struct.pack('<4f',-1/3,-1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q15, int.from_bytes(struct.pack('<4f', 1/3,-1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q13, int.from_bytes(struct.pack('<4f',-1/3, 1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q8,  int.from_bytes(struct.pack('<4f', 1/3, 1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_X24, STACK+0xe0)
    mu.emu_start(0x1029609a8, 0x102960b0c)
    cs=[struct.unpack('<3f', mu.mem_read(STACK+0x1c0+off,12)) for off in (-0xa8,-0xb8,-0xc8,-0xd8)]
    return cs, struct.unpack('<3f', mu.mem_read(STACK+0xd8,12))
def cross(u,v): return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
if __name__=='__main__':
    random.seed(7)
    for t in range(8):
        w=[random.uniform(0.2,1.2) for _ in range(4)]; a=random.uniform(0.2,0.8)
        cs,out=run(w,a); A,B,C,D=cs
        c1=[2*(v-u) for u,v in zip(cross(A,B),cross(C,D))]
        c2=[2*(v-u) for u,v in zip(cross(A,C),cross(B,D))]
        print('out',[round(x,5) for x in out],' 2*(AxB-CxD)',[round(x,5) for x in c1],' 2*(AxC-BxD)',[round(x,5) for x in c2])
