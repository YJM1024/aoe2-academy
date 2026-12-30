#!/usr/bin/env python3
"""Reachability from sprite flush/submit over direct BL+B; intersect with real D3D vtable call sites at slots 0x118 (OMSetBlendState) / 0x120 / 0x108."""
import struct
from collections import deque
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def word(va): return struct.unpack_from('<I',buf,va-TEXT_VA)[0]
def direct_targets(va):
    ins=word(va)
    if (ins>>26)==0x25 or (ins>>26)==0x5:   # BL / B
        off=ins & 0x3FFFFFF
        if off & (1<<25): off -= (1<<26)
        t=va+(off<<2)
        return t & 0xffffffffffffffff
    return None

def extent_stats(start):
    # linear decode from entry; stop at first RET that is preceded by epilogue-ish (just first ret); collect BL/B targets
    va=start; targets=set(); n=0
    while n<4000:
        ins=word(va)
        t=direct_targets(va)
        if t: targets.add(t)
        if ins==0xD65F03C0: break
        va+=4; n+=1
    return va, targets

# 1) reachable using BL only
seen=set(); queue=deque([0x102957e94,0x102957bd0]); ranges={}
while queue:
    f=queue.popleft()
    if f in seen: continue
    seen.add(f)
    if not (TEXT_VA<=f<TEXT_VA+TEXT_SIZE): continue
    end, tg = extent_stats(f)
    ranges[f]=end
    for t in tg:
        if t not in seen: queue.append(t)
print('reachable funcs:', len(seen), 'max end', hex(max(ranges.values())))

# 2) real vt[0x118] calls in whole text (already have list logic)
def vtcall_sites(off):
    target_enc=0xF9400000 | ((off>>3)<<10)
    res=[]
    for i in range(len(buf)//4):
        ins=struct.unpack_from('<I',buf,i*4)[0]
        if (ins & 0xFFFFFC00)!=target_enc: continue
        h=TEXT_VA+i*4; off0=h-TEXT_VA
        if off0<64: continue
        insts=list(md.disasm(buf[off0-64:off0+48], h-64))
        idx=None
        for k,ci in enumerate(insts):
            if ci.address==h: idx=k; break
        if idx is None: continue
        hit=insts[idx]; parts=hit.op_str.split(', ')
        if len(parts)<2: continue
        treg=parts[0]; sreg=parts[1].strip('[]').split(',')[0]
        vt=False
        for k in range(max(0,idx-8), idx):
            if insts[k].mnemonic=='ldr' and insts[k].op_str.startswith(sreg+', [') and '#' not in insts[k].op_str.split(',')[-1]:
                vt=True
        if not vt: continue
        for k in range(idx+1, min(len(insts), idx+12)):
            if insts[k].mnemonic in ('blr','br') and insts[k].op_str==treg:
                res.append(h); break
    return res
for off in (0x118, 0x120, 0x108):
    sites=vtcall_sites(off)
    inside=[s for s in sites if any(f<=s<=ranges[f] for f in ranges)]
    print(hex(off),'total',len(sites),'inside reachable ranges:',[(hex(s)) for s in inside])
