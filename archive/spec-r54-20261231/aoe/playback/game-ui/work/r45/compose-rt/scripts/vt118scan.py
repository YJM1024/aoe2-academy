#!/usr/bin/env python3
"""Find sequences: ldr x?, [x?, #0x118] ... blr within a window, indicating direct OMSetBlendState calls."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
md.detail=False
# fast prefilter: 64-bit unsigned load with imm12<<3 == 0x118 => imm12=0x23, size=3 (ldr x)
# encoding: bits 31..30 = 11 (64-bit), 29..27=111 (unsigned imm), 26=0 (load), 25..24=01, imm12=0x23
# also allow ldr w (size=2, imm12=0x46)
import collections
hits=[]; payload=0x23
for i in range(len(buf)//4):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    if (ins & 0xFFFFFC00)==(0xF9400000|0x23<<10):  # LDR (immediate) unsigned offset, 64-bit
        hits.append(TEXT_VA+i*4)
print('ldr x,#0x118 sites:',len(hits))
# confirm with capstone and find nearby blr
out=[]
for h in hits:
    off=h-TEXT_VA
    code=buf[off:off+64]
    insts=list(md.disasm(code,h))
    seq=[]
    for k,ins in enumerate(insts[:16]):
        seq.append(f'{ins.address:#x}: {ins.mnemonic} {ins.op_str}')
        if ins.mnemonic=='blr' and k<=10:
            out.append((h,seq)); break
print('with nearby blr:',len(out))
for h,seq in out:
    print('---',hex(h))
    print('\n'.join(seq))
