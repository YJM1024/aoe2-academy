#!/usr/bin/env python3
"""Helpers: function starts (LC_FUNCTION_STARTS) + nearest fn start lookup."""
import struct, pickle, os, sys
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
BASE=0x100000000
_HERE=os.path.dirname(os.path.abspath(__file__))

def _fnstarts():
    p=os.path.join(_HERE,'fnstarts.pkl')
    if os.path.exists(p): return pickle.load(open(p,'rb'))
    import aoe
    # reuse macho parser
    D=aoe.data()
    magic,cputype,cpusub,filetype,ncmds,sizeofcmds,flags,res=struct.unpack_from('<IiiIIIII',D,0)
    off=32; fs=None
    for _ in range(ncmds):
        cmd,cmdsize=struct.unpack_from('<II',D,off)
        if cmd==0x26:
            dataoff,datasize=struct.unpack_from('<II',D,off+8); fs=(dataoff,datasize)
        off+=cmdsize
    dataoff,datasize=fs
    blob=D[dataoff:dataoff+datasize]
    out=[]; p2=0; addr=BASE
    while p2<len(blob):
        val=0; shift=0
        while True:
            b=blob[p2]; p2+=1
            val|=(b&0x7f)<<shift; shift+=7
            if not (b&0x80): break
        if val==0: break
        addr+=val; out.append(addr)
    pickle.dump(out,open(p,'wb'))
    return out
FS=_fnstarts()
import bisect
def fstart(va):
    i=bisect.bisect_right(FS,va)-1
    return FS[i] if i>=0 else None
def fsize(fs):
    i=bisect.bisect_right(FS,fs)-1
    if i+1<len(FS): return FS[i+1]-FS[i]
    return 0
def allfuncs(lo,hi):
    """function starts in [lo,hi)"""
    a=bisect.bisect_left(FS,lo); b=bisect.bisect_left(FS,hi)
    return FS[a:b]
