import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct
from unicorn import *
from unicorn.arm64_const import *
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
BASE=0x30000000; STACK=BASE+0x80000; X19=BASE+0x1000; K=0.8426971
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
def setup(w,a):
    mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    o=TEXT_OFF+(0x102960000-TEXT_VA); mu.mem_map(0x102960000,0x10000); mu.mem_write(0x102960000, data[o:o+0x10000])
    mu.mem_map(0x104610000,0x20000); mu.mem_write(0x104610000, data[0x4610000:0x4610000+0x20000])
    mu.mem_map(0x1028d0000,0x1000); mu.mem_write(0x1028d0698, struct.pack('<I',0xd65f03c0))
    def hook(uc, addr, size, ud):
        p0=uc.reg_read(UC_ARM64_REG_X0); v=struct.unpack('<3f', uc.mem_read(p0,12)); l=(v[0]**2+v[1]**2+v[2]**2)**0.5
        uc.mem_write(p0, struct.pack('<3f', v[0]/l, v[1]/l, v[2]/l))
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
    return mu
if __name__=='__main__':
    mu=setup([0.3,0.6,0.2,0.9],0.4)
    seen=[]
    def h(uc, addr, size, ud):
        if addr>0x102960a08:
            ins=next(md.disasm(bytes(uc.mem_read(addr,size)),addr))
            seen.append((addr,ins.mnemonic,ins.op_str))
    mu.hook_add(UC_HOOK_CODE,h)
    mu.emu_start(0x102960a08,0x102960b08)
    for (addr,mn,op) in seen:
        regs=[(r,struct.unpack('<4f',mu.reg_read(getattr(sys.modules['unicorn.arm64_const'],'UC_ARM64_REG_'+r)).to_bytes(16,'little'))) for r in ('Q0','Q1','Q2','Q3','Q4','Q5','Q6','Q7','Q16','Q17')]
        print('%x %-7s %-32s'%(addr,mn,op), ' '.join('%s=%s'%(r,','.join('%.4f'%x for x in v[:3])) for r,v in regs if any(abs(x)>1e-6 for x in v)))
