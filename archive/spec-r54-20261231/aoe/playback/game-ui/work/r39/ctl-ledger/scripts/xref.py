#!/usr/bin/env python3
"""Helpers: find BL callers; ADRP+ADD string xrefs; dump using capstone."""
import sys, struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
def dis(va,n):
    off=va-TEXT_VA+TEXT_OFF
    return list(md.disasm(data[off:off+n],va))
def callers(target):
    out=[]
    for off in range(0,len(text)-4,4):
        w=struct.unpack_from('<I',text,off)[0]
        if (w & 0xfc000000)==0x94000000:
            imm=w & 0x03ffffff
            if imm & 0x02000000: imm-=0x04000000
            t=TEXT_VA+off+imm*4
            if t==target: out.append(TEXT_VA+off)
    return out
def scan_adrp():
    for off in range(0,len(text)-8,4):
        w=struct.unpack_from('<I',text,off)[0]
        if (w & 0x9f000000)==0x90000000: yield off,w
