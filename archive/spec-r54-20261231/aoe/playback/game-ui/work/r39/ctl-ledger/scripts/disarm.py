#!/usr/bin/env python3
import sys
sys.path.insert(0,'work/p1-spec/p1-engine/scripts')
import macho_xref as mx
from capstone import *
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
d=open(BIN,'rb').read()
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
def dis(va,n):
    off=va-mx.TEXT_VA+mx.TEXT_OFF
    for i in md.disasm(d[off:off+n],va): print("%x %s %s"%(i.address,i.mnemonic,i.op_str))
if __name__=='__main__':
    va=int(sys.argv[1],0); n=int(sys.argv[2],0) if len(sys.argv)>2 else 0x80
    dis(va,n)
