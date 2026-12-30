import sys
sys.path.insert(0,'scripts')
from lib import *
import capstone
def fn(va,maxbytes=0x260):
    md=capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    b=read(va,maxbytes)
    out=[]
    for ci in md.disasm(b,va):
        out.append("%x: %-8s %s"%(ci.address,ci.mnemonic,ci.op_str))
    return '\n'.join(out)
if __name__=='__main__':
    for a in sys.argv[1:]:
        print('==== func',a)
        print(fn(int(a,16)))
