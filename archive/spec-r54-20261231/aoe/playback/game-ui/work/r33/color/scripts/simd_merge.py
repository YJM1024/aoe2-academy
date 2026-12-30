# R33-COL: lane-level interpreter of the original instructions 0x102960a08-0x102960b04.
import struct, sys
sys.path.insert(0,'/private/tmp/pycam')
from capstone import *
from unicorn.arm64_const import *
from unicorn import *
from capstone.arm64 import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=True
def F(v): return list(struct.unpack('<4f', struct.pack('<4f',*v)))
def B(v): return struct.pack('<4f',*v)
def ext(a,b,imm):  # a,b 16 bytes; result = bytes concat(a||b)[imm:imm+16]
    return (a+b)[imm:imm+16]
def run(a,b,c,d, out_mem=True):
    base=STACK=0x30080000
    mem=bytearray(0x2000)
    def put(o, bs): mem[o:o+len(bs)]=bs
    def ld(o,n): return bytes(mem[o:o+n])
    put(0x1c0-0xa8, B([a[0],a[1],a[2],0])); put(0x1c0-0xb8, B([b[0],b[1],b[2],0]))
    put(0x1c0-0xc8, B([c[0],c[1],c[2],0])); put(0x1c0-0xd8, B([d[0],d[1],d[2],0]))
    put(0xd8, b'\0'*16)
    V={i:bytearray(16) for i in range(32)}
    def get(i, n=16): return bytes(V[i][:n])
    def setb(i, bs, off=0): V[i][off:off+len(bs)]=bs; return V[i]
    code=data[TEXT_OFF+(0x102960a08-TEXT_VA):TEXT_OFF+(0x102960b04-TEXT_VA)]
    for ins in md.disasm(code,0x102960a08):
        mn=ins.mnemonic; ops=ins.op_str.split(', ')
        def reg(x):
            x=x.strip(); import re; m=re.search(r'(?:v|d|s|q)(\d+)', x); return int(m.group(1))
        if mn=='ldur':
            sz=ops[0][0]; r=reg(ops[0]); off=int(ops[1].split('#')[1],16) if '#' in ops[1] else 0
            # ops[1] like '[x29, #-0xa8]'
            o=0x1c0+int(ops[1].split('#')[1],16) if '#' in ops[1] else 0x1c0
            n={'d':8,'s':4,'q':16}[sz]
            setb(r, ld(o,n), 0) if n==16 else setb(r, ld(o,n).ljust(16,b'\0'))
        elif mn=='ldr':
            sz=ops[0][0]; r=reg(ops[0]); o=int(ops[1].split('#')[1]) if '#' in ops[1] else 0
            n={'d':8,'s':4,'q':16}[sz]; setb(r, ld(o,n).ljust(16,b'\0'))
        elif mn=='mov':
            dst=ops[0]; src=ops[1]
            if '[' in dst:
                # mov v0.s[1], v3.s[0]  or mov v2.d[1], v3.d[0]
                r=reg(dst); lane=int(dst.split('[')[1].split(']')[0]); kind=dst.split('.')[1].split('[')[0]
                if src=='wzr':
                    w={'s':4,'d':8}[kind]; setb(r, b'\0'*w, lane*w); continue
                sr=reg(src); sl=int(src.split('[')[1].split(']')[0]); sk=src.split('.')[1].split('[')[0]
                w={'s':4,'d':8}[sk]
                setb(r, get(sr)[sl*w:(sl+1)*w], lane*w)
            elif src=='v0.d[0]' or '.' in src:
                # mov v0.d[1], v5.d[0] handled above; mov v0.d[1], v3.d[0] above
                pass
            else:
                # vN = ...
                dstn=dst.split('.')[0]; srcn=src.split('.')[0]
                if 'q' in dst or dstn.startswith('v'):
                    setb(reg(dstn), get(reg(srcn)))
        elif mn=='ext':
            dst=reg(ops[0].split('.')[0]); src1=reg(ops[1].split('.')[0]); src2=reg(ops[2].split('.')[0]); imm=int(ops[3].split('#')[1], 0)
            setb(dst, ext(get(src1), get(src2), imm))
        elif mn in ('zip1','zip2','uzp1','uzp2'):
            dst=reg(ops[0].split('.')[0]); s1=reg(ops[1].split('.')[0]); s2=reg(ops[2].split('.')[0])
            a4=list(struct.unpack('<4f',get(s1))); b4=list(struct.unpack('<4f',get(s2)))
            if mn=='zip1': r=[a4[0],b4[0],a4[1],b4[1]]
            elif mn=='zip2': r=[a4[2],b4[2],a4[3],b4[3]]
            elif mn=='uzp1': r=[a4[0],a4[2],b4[0],b4[2]]
            else: r=[a4[1],a4[3],b4[1],b4[3]]
            setb(dst, B(r))
        elif mn in ('fmul','fsub','fadd'):
            dst=reg(ops[0].split('.')[0]); s1=list(struct.unpack('<4f',get(reg(ops[1].split('.')[0])))); s2=list(struct.unpack('<4f',get(reg(ops[2].split('.')[0]))))
            r=[(x*y if mn=='fmul' else x-y if mn=='fsub' else x+y) for x,y in zip(s1,s2)]
            setb(dst, B(r))
        elif mn=='str':
            pass
        elif mn=='s' or mn=='':
            pass
        else:
            print('UNKNOWN',hex(ins.address),mn,ins.op_str); break
    return list(struct.unpack('<4f',get(0))), get(0)
if __name__=='__main__':
    import itertools, math
    K=0.8426971
    # example from trace: a..d normalized corner vectors
    a=[-0.52721,-0.52721,0.66641]; b=[0.66583,-0.66583,0.33666]; c=[-0.66583,0.66583,-0.33666]; d=[0.69607,0.69607,-0.17597]
    r,_=run(a,b,c,d); print('emu ->', [round(x,5) for x in r])
