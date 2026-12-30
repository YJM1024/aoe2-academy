#!/usr/bin/env python3
"""Read-only helpers for Mac AoE2DE arm64 binary (self-contained; same approach as other lines)."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
DATA=open(BIN,'rb').read()
def _segs():
    assert struct.unpack_from('<I',DATA,0)[0]==0xfeedfacf
    ncmds=struct.unpack_from('<I',DATA,16)[0]; off=32; out=[]
    for _ in range(ncmds):
        cmd,cmdsize=struct.unpack_from('<II',DATA,off)
        if cmd==0x19:
            seg=DATA[off+8:off+24].split(b'\0')[0].decode()
            vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',DATA,off+24)
            out.append((seg,vmaddr,vmsize,fileoff,filesize))
        off+=cmdsize
    return out
SEGS=_segs()
TEXT=[s for s in SEGS if s[0]=='__TEXT'][0]
TEXT_VA=TEXT[1]; TEXT_OFF=TEXT[3]; TEXT_SIZE=TEXT[2]
TEXTBUF=DATA[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
def vaoff(va):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if va0<=va<va0+sz:
            if va-va0<fs: return fo+(va-va0)
    return None
def read(va,n):
    o=vaoff(va)
    if o is None: return b''
    return DATA[o:o+n]
def dis(va,n,count=0):
    md=Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN); md.detail=False
    out=[]
    for ci in md.disasm(read(va,n), va):
        out.append("%x: %-8s %s"%(ci.address,ci.mnemonic,ci.op_str))
        if count and len(out)>=count: break
    return '\n'.join(out)
def func_by_prologue(addr):
    """walk backwards to find prologue-like boundary? no: use call target list"""
    raise NotImplementedError
def cstr(va, maxlen=200):
    b=read(va,maxlen); z=b.find(b'\0')
    if z>=0: b=b[:z]
    try: return b.decode('utf-8')
    except Exception: return b.decode('latin1')
def find_bl_callers(tgt, textbuf=None):
    tb=TEXTBUF if textbuf is None else textbuf
    out=[]; n=len(tb)
    for i in range(0,n-4,4):
        w=int.from_bytes(tb[i:i+4],'little')
        if (w & 0xfc000000)==0x94000000:
            imm=w & 0x03ffffff
            if imm & 0x02000000: imm-=0x04000000
            t=TEXT_VA+i+imm*4
            if t==tgt: out.append(TEXT_VA+i)
    return out
