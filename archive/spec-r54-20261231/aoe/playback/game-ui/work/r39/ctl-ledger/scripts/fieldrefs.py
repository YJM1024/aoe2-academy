#!/usr/bin/env python3
"""Scan .text for loads/stores with a given immediate offset, excluding sp-based (stack) accesses."""
import sys
sys.path.insert(0,'playback/game-ui/work/r39/ctl-ledger/scripts')
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
from capstone.arm64 import ARM64_OP_MEM, ARM64_OP_IMM, ARM64_OP_REG
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read()
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]

def scan(offsets):
    md=Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN); md.detail=True; md.skipdata=True
    res={o:[] for o in offsets}
    for ins in md.disasm(text, TEXT_VA):
        if ins.mnemonic not in ('ldr','str','ldrb','strb','ldrh','strh','ldur','stur','ldar','stlr','ldp','stp'): continue
        for op in ins.operands:
            if op.type==ARM64_OP_MEM:
                disp=op.mem.disp
                if disp in res and op.mem.base!=0:
                    bname=ins.reg_name(op.mem.base)
                    if bname in ('sp','wsp'): continue
                    res[disp].append((hex(ins.address),ins.mnemonic,ins.op_str,bname))
    return res

if __name__=='__main__':
    offs=[int(x,0) for x in sys.argv[1:]]
    r=scan(offs)
    for o in offs:
        print('==',hex(o),len(r[o]))
        for x in r[o]: print('  ',x[0],x[1],x[2])
