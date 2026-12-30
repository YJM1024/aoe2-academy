#!/usr/bin/env python3
"""Locate function containing address via linear disasm from candidate prologues; list strings referenced."""
import sys,re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000
md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
def cstr(va):
    o=va-0x100000000
    if o<0 or o>=len(data): return None
    s=data[o:o+80].split(b'\0')[0]
    try: t=s.decode()
    except: return None
    if len(t)<3: return None
    return t
def find_func(c):
    # search backwards for 'sub sp, sp, #' preceded by stp x29 prologue; verify linear.
    lo=c-0xc00
    off=TEXT_OFF+(lo-TEXT_VA)
    chunk=data[off:off+0xc10]
    cands=[]
    for i in range(0,len(chunk)-4,4):
        w=int.from_bytes(chunk[i:i+4],'little')
        if (w & 0xffc00000)==0xd1000000 or (w & 0xff800000)==0x91000000:
            va=lo+i
            # only accept if disasm from here reaches c exactly
            ins=list(md.disasm(chunk[i:len(chunk)],va))
            if any(x.address==c for x in ins[:400]):
                cands.append(va)
    if not cands: return None
    # choose earliest candidate after previous 'ret' boundary - take last candidate <= c where instruction before candidate is ret or b
    best=None
    for va in cands:
        prev_off=TEXT_OFF+(va-4-TEXT_VA)
        pw=int.from_bytes(data[prev_off:prev_off+4],'little')
        if (pw & 0xffc00000)==0xd65f0000 or (pw & 0xfc000000)==0x14000000:  # ret or b
            best=va
    return best or cands[0]
for cs_ in sys.argv[1:]:
    c=int(cs_,0)
    fs=find_func(c)
    print('=== caller',hex(c),'func',hex(fs) if fs else None)
    if not fs: continue
    off=TEXT_OFF+(fs-TEXT_VA)
    ins=list(md.disasm(data[off:off+0x1800],fs))
    strs=[]
    for i,x in enumerate(ins):
        if x.mnemonic=='adrp':
            m=re.match(r'(\w+), #(0x[0-9a-f]+)', x.op_str)
            if not m: continue
            reg,page=m.group(1),int(m.group(2),16)
            for k in range(i+1,min(i+8,len(ins))):
                if ins[k].mnemonic=='add' and ins[k].op_str.startswith(reg+', '+reg+', #'):
                    imm=int(ins[k].op_str.split('#')[1],16)
                    s=cstr(page+imm)
                    if s and (' ' in s or '/' in s or len(s)>=5): strs.append(s[:70])
                    break
    print('   strings:',sorted(set(strs))[:20])
