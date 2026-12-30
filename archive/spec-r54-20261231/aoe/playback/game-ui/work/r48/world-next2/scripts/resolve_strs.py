#!/usr/bin/env python3
"""Resolve ADRP+ADD/LDR (literal) string refs inside a VA range via capstone (read-only)."""
import sys
from capstone import *
from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_REG
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000
data=open(BIN,'rb').read()
lo=int(sys.argv[1],0); size=int(sys.argv[2],0)
off=TEXT_OFF+(lo-TEXT_VA)
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM); md.detail=True
regs={}
def emit(ins, va):
    fo=va-0x100000000
    if 0<=fo<len(data):
        s=data[fo:fo+100].split(b'\0')[0]
        try: ss=s.decode('utf-8')
        except: ss=''
        if ss and sum(1 for c in ss[:10] if 32<=ord(c)<127 or ord(c)>127)>3:
            print("%x: %s -> %x %r"%(ins.address, ins.mnemonic, va, ss[:90]))
for ins in md.disasm(data[off:off+size], lo):
    m=ins.mnemonic; ops=ins.operands
    if m=='adrp':
        regs[ins.reg_name(ops[0].reg)]=ops[1].imm; continue
    if m=='add' and len(ops)==3 and ops[1].type==ARM64_OP_REG and ops[2].type==ARM64_OP_IMM:
        rn=ins.reg_name(ops[1].reg)
        if rn in regs:
            regs[ins.reg_name(ops[0].reg)]=regs[rn]+ops[2].imm
        continue
    if m in ('ldr','ldrb','ldrh','ldrsw') and len(ops)==2 and ops[1].type==ARM64_OP_IMM:
        # literal load: addr = pc + imm
        va=ins.address+ops[1].imm
        emit(ins, va)
        continue
    # memory load/store with base in tracked reg (string object pointer) - skip
