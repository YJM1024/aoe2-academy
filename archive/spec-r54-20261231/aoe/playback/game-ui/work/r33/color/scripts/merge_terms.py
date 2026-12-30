# R33-COL: dump the four vector terms of the SIMD merge (v0..v3 just before the add chain at 0x102960af8).
import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct, math, random
from unicorn import *
from unicorn.arm64_const import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
BASE=0x30000000; STACK=BASE+0x80000; X19=BASE+0x1000; K=0.8426971
def dump(q): return [round(x,5) for x in struct.unpack('<4f', q.to_bytes(16,'little'))]
def run(w,a,verbose=False):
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
    seen={}
    def h2(uc, addr, size, ud):
        if addr in (0x102960af8,0x102960afc,0x102960b00):
            vals={n:dump(uc.reg_read(r)) for n,r in [('v0',UC_ARM64_REG_Q0),('v1',UC_ARM64_REG_Q1),('v2',UC_ARM64_REG_Q2),('v3',UC_ARM64_REG_Q3)]}
            seen[hex(addr)]=vals
    mu.hook_add(UC_HOOK_CODE, h2)
    mu.emu_start(0x1029609a8, 0x102960b0c)
    cs=[struct.unpack('<3f', mu.mem_read(STACK+0x1c0+off,12)) for off in (-0xa8,-0xb8,-0xc8,-0xd8)]
    out=struct.unpack('<3f', mu.mem_read(STACK+0xd8,12))
    return cs,out,seen
cs,out,seen=run([0.3,0.6,0.2,0.9],0.4)
print('corners A B C D',[[round(x,5) for x in c] for c in cs])
for k,v in seen.items(): print(k, v)
def cross(u,v): return (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
A,B,C,D=cs
for n,(u,v) in {'AB':(A,B),'AC':(A,C),'AD':(A,D),'BA':(B,A),'BC':(B,C),'BD':(B,D),'CA':(C,A),'CB':(C,B),'CD':(C,D),'DA':(D,A),'DB':(D,B),'DC':(D,C)}.items():
    print(n,[round(x,5) for x in cross(u,v)])
