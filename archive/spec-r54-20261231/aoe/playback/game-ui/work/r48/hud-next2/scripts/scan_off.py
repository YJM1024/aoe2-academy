#!/usr/bin/env python3
"""Scan arm64 Mach-O executable for loads/stores/adds touching [reg, #byteoffset].
Usage: scan_off.py <hexByteOffset> [--text-only]
Covers LDR/STR 64-bit (imm12*8), 32-bit (imm12*4), LDR/STRB, LDRH/STRH, ADD/SUB imm12.
"""
import struct, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BASE=0x100000000
d=open(BIN,'rb').read()
magic,cputype,cpusub,filetype,ncmds,sizeofcmds,flags,res=struct.unpack_from('<IiiIIIII',d,0)
off=0x20; segs=[]
for _ in range(ncmds):
    cmd,cmdsize=struct.unpack_from('<II',d,off)
    if cmd==0x19:
        name=d[off+8:off+24].split(b'\0')[0].decode()
        vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',d,off+24)
        segs.append((vmaddr,vmsize,fileoff,filesize,name))
    off+=cmdsize
# __TEXT maps fileoff 0 <-> vmaddr BASE
t=[s for s in segs if s[4]=='__TEXT'][0]
text=(t[0],t[3],t[2])
def scan(imm):
    hits=[]
    lo,hi=text[0],text[0]+text[1]
    for i in range(text[2], text[2]+text[1]-4, 4):
        w=struct.unpack_from('<I',d,i)[0]; va=BASE+i
        op=(w>>24)&0xff
        # unsigned-offset loads/stores
        if (w & 0xFF000000) in (0xF9000000,0xB9000000,0x39000000,0x79000000,0xF8000000,0xB8000000,0x38000000,0x78000000) and (w&0xC0000000)!=0x80000000:
            imm12=(w>>10)&0xfff
            sz={0xF9:8,0xB9:4,0x39:1,0x79:2,0xF8:8,0xB8:4,0x38:1,0x78:2}.get(op)
            if sz and imm12*sz==imm:
                hits.append((va,'ldst',w)); continue
        # add/sub imm 64-bit
        if (w & 0xFF800000) in (0x91000000,0xD1000000) and ((w>>10)&0xfff)==imm:
            hits.append((va,'addsub',w)); continue
        if (w & 0xFF400000) in (0x11400000,0x51400000) and ((w>>10)&0xfff)==imm*16:
            hits.append((va,'addsub32',w)); continue
    return hits
if __name__=='__main__':
    imm=int(sys.argv[1],0)
    for va,k,w in scan(imm):
        print('%x %s %08x'%(va,k,w))
