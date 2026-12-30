#!/usr/bin/env python3
"""Generic scan: all LDR S (imm unscale) at a given byte offset with +-6 instr context."""
import sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
data=open(BIN,'rb').read(); text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
off=int(sys.argv[1],0); mode=sys.argv[2] if len(sys.argv)>2 else 'all'
hits=[]
for i in range(0,len(text)-4,4):
    w=int.from_bytes(text[i:i+4],'little')
    if (w & 0xbfc00000) not in (0xbd000000,0xbd400000): continue
    imm=(w>>10)&0xfff
    if imm*4!=off: continue
    mn = 'str' if (w & 0x00400000)==0 else 'ldr'
    if mode!='all' and mode!=mn: continue
    hits.append(TEXT_VA+i)
print("n=",len(hits))
for h in hits:
    o=h-TEXT_VA; lo=max(0,o-20); hi=min(len(text),o+24)
    print("=== %x ==="%h)
    for ins in md.disasm(text[lo:hi], TEXT_VA+lo):
        print("%x%s%s %s" % (ins.address," <==" if ins.address==h else "",ins.mnemonic,ins.op_str))
