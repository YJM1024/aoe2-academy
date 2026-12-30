#!/usr/bin/env python3
"""Decode static option descriptor table at 0x1046132e0 (records of 0x14 bytes copied by builder 0x1028f0570).
Layout per record: [id u32][payload 16 bytes][flag u8]. Output all records + mapped option name."""
import struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
def rd(va,n):
    if 0x100000000<=va<0x1047d8000: off=va-0x100000000
    elif 0x1047d8000<=va<0x104afc000: off=0x47d8000+(va-0x1047d8000)
    else: raise Exception(hex(va))
    return d[off:off+n]
# option names table at 0x1049c7300 (16-byte rows) gives name->id; also build id->name
names={}
base=0x49c7300
for i in range(0,0x1158,16):
    ptr=struct.unpack_from('<Q',d,base+i)[0]; idv=struct.unpack_from('<I',d,base+i+8)[0]
    noff=ptr & 0xffffffff
    if noff==0: break
    e=d.find(b'\0',noff,noff+80); names[idv]=d[noff:e].decode('latin1')
recs=[]
tb=0x1046132e0
for i in range(222):
    r=rd(tb+i*20,20)
    idv=struct.unpack_from('<I',r,0)[0]
    pay=r[4:20]; flag=r[20-1]
    w=struct.unpack('<4I',pay); f=struct.unpack('<4f',pay)
    recs.append((idv,w,f,flag))
for idv,w,f,flag in recs:
    print("%3d %-32s w=%-40s f=%-48s flag=%d"%(idv,names.get(idv,'?'),str([hex(x) for x in w]),str(tuple(round(x,6) for x in f)),flag))
