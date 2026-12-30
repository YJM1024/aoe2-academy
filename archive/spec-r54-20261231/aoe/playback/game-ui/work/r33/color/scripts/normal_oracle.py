# R33-COL: run the ORIGINAL normal loop (0x10295fe0c..0x1029600f4) of 0x10295fcfc on a tiny height array.
import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct, math
from unicorn import *
from unicorn.arm64_const import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
BASE=0x30000000
def run(H, W, Hh, scale=1.0):
    mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    o=TEXT_OFF+(0x102960000-TEXT_VA); mu.mem_map(0x102960000,0x0) if False else None
    mu.mem_map(0x102950000,0x20000); mu.mem_write(0x102950000, data[TEXT_OFF+(0x102950000-TEXT_VA):TEXT_OFF+(0x102950000-TEXT_VA)+0x20000])
    mu.mem_map(0x1028d0000,0x1000); mu.mem_write(0x1028d0698, struct.pack('<I',0xd65f03c0))
    def hook(uc, addr, size, ud):
        p0=uc.reg_read(UC_ARM64_REG_X0); v=struct.unpack('<3f', uc.mem_read(p0,12)); l=math.sqrt(v[0]**2+v[1]**2+v[2]**2)
        if l>0: uc.mem_write(p0, struct.pack('<3f', v[0]/l, v[1]/l, v[2]/l))
    mu.hook_add(UC_HOOK_CODE, hook, begin=0x1028d0698, end=0x1028d0698)
    for pg in (0x104455000,0x1042ab000,0x10431e000):
        mu.mem_map(pg,0x1000); mu.mem_write(pg, data[pg-0x100000000:pg-0x100000000+0x1000])
    mu.mem_map(BASE,0x1000000)
    SP=BASE+0x80000; OBJ=BASE+0x1000; HF=BASE+0x100000; NB=BASE+0x200000
    mu.reg_write(UC_ARM64_REG_SP, SP); mu.reg_write(UC_ARM64_REG_X29, SP+0xe0); mu.reg_write(UC_ARM64_REG_X19, OBJ)
    for off,val in [(0x380,W),(0x384,Hh),(0x4dc,0),(0x4e0,0),(0x4e4,W),(0x4e8,Hh),(0x370,struct.unpack('<f',struct.pack('<f',scale))[0] if False else 0)]:
        pass
    mu.mem_write(OBJ+0x380, struct.pack('<i',W)); mu.mem_write(OBJ+0x384, struct.pack('<i',Hh))
    mu.mem_write(OBJ+0x4dc, struct.pack('<i',0)); mu.mem_write(OBJ+0x4e0, struct.pack('<i',0))
    mu.mem_write(OBJ+0x4e4, struct.pack('<i',W)); mu.mem_write(OBJ+0x4e8, struct.pack('<i',Hh))
    mu.mem_write(OBJ+0x388, struct.pack('<Q',HF)); mu.mem_write(OBJ+0x3a8, struct.pack('<Q',NB))
    mu.mem_write(OBJ+0x3a0, struct.pack('<i',W)); mu.mem_write(OBJ+0x3a4, struct.pack('<i',Hh))
    mu.mem_write(HF, struct.pack('<%df'%len(H), *[x*scale for x in H]))
    mu.reg_write(UC_ARM64_REG_X20, 0); mu.reg_write(UC_ARM64_REG_X25, 0); mu.reg_write(UC_ARM64_REG_X22, 12)
    mu.emu_start(0x10295fe0c, 0x1029600f4)
    nb=mu.mem_read(NB, W*Hh*12); return [struct.unpack_from('<3f', nb, i*12) for i in range(W*Hh)]
if __name__=='__main__':
    W,Hh=5,4
    H=[0.1*x+0.03*y+0.01*x*y for y in range(Hh) for x in range(W)]
    out=run(H,W,Hh)
    print('H',[round(v,3) for v in H])
    for y in range(Hh):
        print('row',y,[tuple(round(c,4) for c in out[y*W+x]) for x in range(W)])
