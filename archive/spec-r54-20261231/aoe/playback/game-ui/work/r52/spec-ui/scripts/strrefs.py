#!/usr/bin/env python3
import sys,struct
sys.path.insert(0,'/private/tmp/pycam')
import aoe,ui
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
d=aoe.data()
def cstr(va):
    i=va-aoe.BASE
    e=d.find(b'\0',i)
    return d[i:e].decode('utf8','replace')
def refs(f):
    code=d[f-aoe.BASE:f-aoe.BASE+ui.fsize(f)]
    regs={}; out=[]
    for ins in md.disasm(code,f):
        if ins.mnemonic=='adrp':
            p=ins.op_str.split(','); regs[p[0]]=int(p[1].replace('#',''),0)
        elif ins.mnemonic in ('add','ldr') and '#' in ins.op_str:
            p=[x.strip() for x in ins.op_str.split(',')]
            a=p[1]; k=p[2]
            if a in regs and k.startswith('#0x'):
                va=regs[a]+int(k[1:],16)
                if 0x104000000<=va<0x106000000:
                    s=cstr(va)
                    if s and all(32<=ord(c)<127 for c in s[:40]) and len(s)<200:
                        out.append((ins.address,va,s))
            if ins.mnemonic=='ldr' and a in regs:
                del regs[a]
        elif ins.mnemonic=='bl':
            pass
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        f=int(a,16)
        print('====',hex(f),ui.fsize(f))
        for ad,va,s in refs(f):
            print(' ',hex(ad),hex(va),repr(s))
