#!/usr/bin/env python3
"""All direct callers of target VA with state arg (mov w1,#imm right before) and nearby string refs."""
import sys,re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
target=int(sys.argv[1],0)
callers=[]
for off in range(0,TEXT_SIZE-4,4):
    w=int.from_bytes(data[TEXT_OFF+off:TEXT_OFF+off+4],'little')
    if (w & 0xfc000000)==0x94000000:
        imm=w & 0x03ffffff
        if imm & (1<<25): imm-=1<<26
        va=TEXT_VA+off
        if va + imm*4 == target: callers.append(va)
print('callers',len(callers))
def cstr(va):
    o=va-0x100000000
    if o<0 or o>=len(data): return None
    s=data[o:o+80].split(b'\0')[0]
    try: t=s.decode()
    except: return None
    if len(t)<4: return None
    return t
for c in callers:
    start=c-0x50
    off=TEXT_OFF+(start-TEXT_VA)
    ins=list(md.disasm(data[off:off+0x58],start))
    st=None; strref=None
    for i,x in enumerate(ins):
        if x.address>=c: break
        if x.mnemonic=='mov' and x.op_str.startswith('w1,'): st=x.op_str.split(',')[1].strip()
    print(hex(c),'w1=',st)
