#!/usr/bin/env python3
"""Read-only: dump format->bpp table (0x1046177e8) and constants used by
visibility-texture creation (0x10295f6a0) / upload (0x103441268)."""
import struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
def va2off(va):
    ncmds=struct.unpack_from('<I',data,16)[0]; off=32
    for _ in range(ncmds):
        cmd,size=struct.unpack_from('<II',data,off)
        if cmd==0x19:
            vmaddr,vmsize,fileoff,filesize=struct.unpack_from('<QQQQ',data,off+24)
            if vmaddr<=va<vmaddr+vmsize: return fileoff+(va-vmaddr)
        off+=size
o=va2off(0x1046177e8)
vals=struct.unpack_from('<23I',data,o)
print("bpp table @0x1046177e8 (index = format-1):")
for i,v in enumerate(vals): print("  format %2d: %3d bpp" % (i+1, v))
print("format 7 ->", vals[6], "bpp  => pitch = %d * width bytes" % (vals[6]//8))
