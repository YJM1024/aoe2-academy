#!/usr/bin/env python3
"""Find indirect calls through a vtable slot: ldr x8, [xN] ; ... ldr x8, [x8, #OFF] ; ... blr x8.
Usage: vtcallscan.py <hex offset>"""
import struct, sys
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
off=int(sys.argv[1],16)
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
# prefilter ldr xT, [xS, #off] unsigned imm 64-bit
target_enc=0xF9400000 | ((off>>3)<<10)
hits=[]
for i in range(len(buf)//4):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    if (ins & 0xFFFFFC00)==target_enc:
        hits.append(TEXT_VA+i*4)
print('sites',len(hits))
res=[]
for h in hits:
    off0=h-TEXT_VA
    start=off0-64; end=off0+48
    if start<0: continue
    insts=list(md.disasm(buf[start:end], TEXT_VA+start))
    # locate index of hit
    idx=None
    for k,ins in enumerate(insts):
        if ins.address==h: idx=k; break
    if idx is None: continue
    hit=insts[idx]
    # parse dest reg
    parts=hit.op_str.split(', ')
    if len(parts)<2: continue
    treg=parts[0]; sreg=parts[1].strip('[]').split(',')[0]
    # look back up to 8 instr for ldr sreg, [xX] (vtable)
    vt=False
    for k in range(max(0,idx-8), idx):
        o=insts[k].op_str
        if insts[k].mnemonic=='ldr' and o.startswith(sreg+', [') and not '#' in o.split(',')[-1]:
            vt=True
    if not vt: continue
    # look forward for br/blr on treg
    called=False; callline=None
    for k in range(idx+1, min(len(insts), idx+12)):
        m=insts[k].mnemonic
        if m in ('blr','br') and insts[k].op_str==treg:
            called=True; callline=insts[k]; break
    if called:
        res.append((h,hit.op_str,callline.address,callline.mnemonic))
for r in res:
    print(f'{r[0]:#x} {r[1]} -> {r[3]} at {r[2]:#x}')
print('total',len(res))
