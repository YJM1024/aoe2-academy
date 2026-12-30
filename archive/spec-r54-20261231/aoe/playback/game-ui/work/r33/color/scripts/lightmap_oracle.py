# R33-COL: run the ORIGINAL bytes of the light-map generator 0x102960114 as an oracle.
# Emulates the whole function for a tiny WxH map with the terrain-type callback hooked at 0x1028fb1590.
# Only for deriving/validating the faithful JS port; no game process.
import sys; sys.path.insert(0,'/private/tmp/pycam')
import struct
from unicorn import *
from unicorn.arm64_const import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000
def start():
    mu=Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(0x102960000,0x20000)
    o=TEXT_OFF+(0x102960000-TEXT_VA); mu.mem_write(0x102960000, data[o:o+0x20000])
    mu.mem_map(0x104610000,0x20000); mu.mem_write(0x104610000, data[0x4610000:0x4610000+0x20000])
    # stub helpers
    mu.mem_map(0x1028d0000,0x1000); mu.mem_write(0x1028d0698, struct.pack('<I',0xd65f03c0))
    mu.mem_map(0x102fb0000,0x1000)
    mu.mem_write(0x102fb1590, struct.pack('<I',0xd65f03c0))  # terrain-type: return w0 set by hook
    mu.mem_map(0x102f80000,0x1000); mu.mem_write(0x102f8de48, struct.pack('<I',0xd65f03c0))  # trace string: no-op
    mu.mem_map(0x30000000,0x400000)
    return mu
