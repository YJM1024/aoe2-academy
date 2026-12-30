#!/usr/bin/env python3
"""For each direct BL callee of the sprite submit + flush, linearly decode to first RET and report
mentions of 0x118 (OMSetBlendState slot), 0x1a90 (renderer device ptr), 0x1c10/0x1c28 (blend state vector/cache)."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def word(va): return struct.unpack_from('<I',buf,va-TEXT_VA)[0]
def blt(va):
    ins=word(va)
    if (ins>>26)==0x25:
        off=ins&0x3FFFFFF
        if off&(1<<25): off-=1<<26
        return (va+(off<<2))&0xffffffffffffffff
    return None
def callees_of(f):
    cs=set(); va=f; n=0
    while n<1200 and va<TEXT_VA+TEXT_SIZE:
        ins=word(va)
        try: t=blt(va)
        except Exception: t=None
        if t: cs.add(t)
        if ins==0xD65F03C0: break
        va+=4; n+=1
    return cs, va
roots=[0x102957e94,0x102957bd0]
cs=set()
for r in roots: cs |= callees_of(r)[0]
print('direct callees:',len(cs))
susp=[]
for f in sorted(cs):
    if not(TEXT_VA<=f<TEXT_VA+TEXT_SIZE): continue
    code=buf[f-TEXT_VA:f-TEXT_VA+4*1200]
    for ci in md.disasm(code, f):
        if ci.mnemonic=='ldr' and ('#0x118]' in ci.op_str or '#0x1a90]' in ci.op_str or '#0x1c10]' in ci.op_str or '#0x1c28]' in ci.op_str):
            susp.append((hex(f),hex(ci.address),ci.mnemonic+' '+ci.op_str))
    if ci.address> f+4*900: pass
print('suspicious:',len(susp))
for s in susp: print(s)
