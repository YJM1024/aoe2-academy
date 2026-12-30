#!/usr/bin/env python3
"""Mach-O metadata: function starts (LC_FUNCTION_STARTS), symbols."""
import struct
DATA=open("/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II",'rb').read()
ncmds=struct.unpack_from('<I',DATA,16)[0]; off=32
func_starts=None; symtab=None; text_va=None
segs=[]
for _ in range(ncmds):
    cmd,cmdsize=struct.unpack_from('<II',DATA,off)
    if cmd==0x19: # LC_SEGMENT_64
        seg=DATA[off+8:off+24].split(b'\0')[0].decode()
        va,sz,fo,fs=struct.unpack_from('<QQQQ',DATA,off+24)
        segs.append((seg,va,sz,fo,fs))
    elif cmd==0x26: # LC_FUNCTION_STARTS
        dataoff,datasize=struct.unpack_from('<II',DATA,off+8)
        func_starts=(dataoff,datasize)
    elif cmd==0x2: # LC_SYMTAB
        symoff,nsyms,stroff,strsize=struct.unpack_from('<IIII',DATA,off+8)
        symtab=(symoff,nsyms,stroff,strsize)
    off+=cmdsize
TEXT=[s for s in segs if s[0]=='__TEXT'][0]
TEXT_VA=TEXT[1]
def _uleb(buf,i):
    r=0; s=0
    while True:
        b=buf[i]; i+=1
        r|=(b&0x7f)<<s
        if not b&0x80: return r,i
        s+=7
def load_func_starts():
    out=[TEXT_VA]; do,ds=func_starts
    i=do; end=do+ds; va=TEXT_VA
    while i<end:
        d,i=_uleb(DATA,i)
        if d==0: break
        va+=d; out.append(va)
    return out
FS=None
def func_containing(va):
    global FS
    if FS is None: FS=load_func_starts()
    import bisect
    i=bisect.bisect_right(FS,va)-1
    if i<0: return None
    return FS[i], (FS[i+1] if i+1<len(FS) else None)
def func_end(va):
    r=func_containing(va); return r[1] if r else None
if __name__=='__main__':
    print("nfuncs",len(load_func_starts()))
    for a in [0x10290c5c0,0x1034f0854,0x103519470]:
        print(hex(a), [hex(x) if x else None for x in func_containing(a)])
