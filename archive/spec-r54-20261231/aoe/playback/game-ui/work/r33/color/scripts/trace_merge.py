# R33-COL: trace one original-byte run of 0x102960a08-0x102960b04 to read out what the SIMD merge computes.
import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct
from unicorn import *
from unicorn.arm64_const import *
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
BASE=0x30000000; STACK=BASE+0x80000; X19=BASE+0x1000; K=0.8426971
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
def vec(mu, reg):
    return struct.unpack('<4f', mu.reg_read(reg).to_bytes(16,'little'))
def run(w, a, trace=False):
    mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    o=TEXT_OFF+(0x102960000-TEXT_VA); mu.mem_map(0x102960000,0x10000); mu.mem_write(0x102960000, data[o:o+0x10000])
    mu.mem_map(0x104610000,0x20000); mu.mem_write(0x104610000, data[0x4610000:0x4610000+0x20000])
    mu.mem_map(0x1028d0000,0x1000); mu.mem_write(0x1028d0698, struct.pack('<I',0xd65f03c0))
    def hook(uc, addr, size, ud):
        p0=uc.reg_read(UC_ARM64_REG_X0)
        v=struct.unpack('<3f', uc.mem_read(p0,12)); l=(v[0]**2+v[1]**2+v[2]**2)**0.5
        if trace: print(' norm(%s) ->'%[round(x,4) for x in v], end='')
        uc.mem_write(p0, struct.pack('<3f', v[0]/l, v[1]/l, v[2]/l))
    mu.hook_add(UC_HOOK_CODE, hook, begin=0x1028d0698, end=0x1028d0698)
    mu.mem_map(BASE,0x200000); mu.reg_write(UC_ARM64_REG_SP,STACK); mu.reg_write(UC_ARM64_REG_X29,STACK+0x1c0)
    mu.reg_write(UC_ARM64_REG_X19,X19); mu.write(X19+0x374, struct.pack('<f',K).ljust(4,b'\0') if False else None) if False else None
    mu.mem_write(X19+0x374, struct.pack('<f',K)); mu.mem_write(STACK+0xd8, b'\0'*16)
    mu.reg_write(UC_ARM64_REG_Q3, int.from_bytes(struct.pack('<4f',*[K*x for x in w]),'little'))
    mu.reg_write(UC_ARM64_REG_Q1, int.from_bytes(struct.pack('<4f',a,0,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q0, int.from_bytes(struct.pack('<4f',K,0,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q14, int.from_bytes(struct.pack('<4f',-1/3,-1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q15, int.from_bytes(struct.pack('<4f', 1/3,-1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q13, int.from_bytes(struct.pack('<4f',-1/3, 1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_Q8,  int.from_bytes(struct.pack('<4f', 1/3, 1/3,0,0),'little'))
    mu.reg_write(UC_ARM64_REG_X24, STACK+0xd8+8)
    if trace:
        for ins in md.disasm(bytes(data[o+0xa08:o+0xb08]), 0x102960a08):
            print('%x %-8s %s'%(ins.address, ins.mnemonic, ins.op_str))
    mu.emu_start(0x1029609a8, 0x102960b08)
    return struct.unpack('<4f', mu.mem_read(STACK+0xd8,16))
if __name__=='__main__':
    for w,a in [([1,1,1,1],1.0),([1.2,0.8,0.9,1.1],1.0),([1,0,0,0],0.25),([0,1,0,0],0.25),([0,0,1,0],0.25),([0,0,0,1],0.25),([0.5,0.5,0.5,0.5],0.5),([0.3,0.6,0.2,0.9],0.4)]:
        r=run(w,a); print(w,a,'->',[round(x,5) for x in r])
