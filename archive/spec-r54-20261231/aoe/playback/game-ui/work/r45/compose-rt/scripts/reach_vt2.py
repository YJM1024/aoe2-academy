#!/usr/bin/env python3
"""Attribute real vtable call sites (slots 0x118/0x120/0x108) to owning functions via BL-target set, then intersect with reachability from sprite flush/submit."""
import struct
from collections import deque
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
d=open(BIN,'rb').read(); buf=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def word(va): return struct.unpack_from('<I',buf,va-TEXT_VA)[0]
def tgt(va):
    ins=word(va)
    if (ins>>26) in (0x25,0x5):
        off=ins & 0x3FFFFFF
        if off & (1<<25): off-=1<<26
        return (va+(off<<2)) & 0xffffffffffffffff
    return None
# all BL/B targets in text = candidate function starts (coarse)
starts=set()
for i in range(len(buf)//4):
    ins=struct.unpack_from('<I',buf,i*4)[0]
    if (ins>>26) in (0x25,0x5) and ((ins>>26)==0x25 or True):
        va=TEXT_VA+i*4
        t=tgt(va)
        if t and TEXT_VA<=t<TEXT_VA+TEXT_SIZE: starts.add(t)
starts.add(0x102957e94); starts.add(0x102957bd0)
starts=sorted(starts)
import bisect
def owner(addr):
    i=bisect.bisect_right(starts,addr)-1
    if i<0: return None
    return starts[i]
# BFS reach from submit + flush using direct calls
seen=set(); q=deque([0x102957e94,0x102957bd0])
while q:
    f=q.popleft()
    if f in seen or not (TEXT_VA<=f<TEXT_VA+TEXT_SIZE): continue
    seen.add(f)
    # decode up to 2000 instructions from f, collecting targets (including through early rets: continue past ret for 16 instr to catch local tails? simpler: linear 2000)
    va=f; n=0
    while n<2500 and va<TEXT_VA+TEXT_SIZE:
        ins=word(va); t=tgt(va)
        if t and t not in seen and TEXT_VA<=t<TEXT_VA+TEXT_SIZE:
            q.append(t)
        if ins==0xD65F03C0 and n>0: pass
        # don't stop at ret (functions may have multiple epilogue returns)
        va+=4; n+=1
print('seen rough', len(seen))
# vtcall sites
def vtcall_sites(off):
    target_enc=0xF9400000 | ((off>>3)<<10); res=[]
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
for off in (0x118,0x120,0x108):
    sites=vtcall_sites(off)
    hit=[(hex(s),hex(owner(s))) for s in sites if owner(s) in seen]
    print(hex(off), 'sites',len(sites),'reachable sites:',hit)
