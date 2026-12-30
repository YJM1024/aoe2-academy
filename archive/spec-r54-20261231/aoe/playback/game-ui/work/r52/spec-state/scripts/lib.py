#!/usr/bin/env python3
"""Shared read-only helpers for the Mac AoE2DE binary (arm64)."""
import struct
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
DATA=open(BIN,'rb').read()
# Mach-O segment map
def _segs():
    magic=struct.unpack_from('<I',DATA,0)[0]
    assert magic==0xfeedfacf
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
            raise SystemExit("bss %x"%va)
    raise SystemExit("unmapped %x"%va)
def read(va,n): o=vaoff(va); return DATA[o:o+n]
def dis(va,n,count=0):
    md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    out=[]; end=va+n
    for ci in md.disasm(read(va,n), va):
        out.append("%x: %-8s %s"%(ci.address,ci.mnemonic,ci.op_str))
        if count and len(out)>=count: break
    return '\n'.join(out)
if __name__=='__main__':
    import sys
    print('TEXT',hex(TEXT_VA),hex(TEXT_OFF),hex(TEXT_SIZE))
    for s in SEGS: print(s[0],hex(s[1]),hex(s[2]),hex(s[3]),hex(s[4]))
