#!/usr/bin/env python3
"""Read bytes at a VM address from the Mac AoE2DE Mach-O via LC_SEGMENT_64 mapping (read-only)."""
import sys, struct
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data = open(BIN,'rb').read()
def va_to_off(va):
    # parse mach_header_64: magic(4) cputype(4) cpusubtype(4) filetype(4) ncmds(4) sizeofcmds(4) flags(4) reserved(4)
    magic = struct.unpack_from('<I', data, 0)[0]
    assert magic == 0xfeedfacf, hex(magic)
    ncmds = struct.unpack_from('<I', data, 16)[0]
    off = 32
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', data, off)
        if cmd == 0x19:  # LC_SEGMENT_64
            segname = data[off+8:off+24].split(b'\0')[0].decode()
            vmaddr, vmsize, fileoff, filesize = struct.unpack_from('<QQQQ', data, off+24)
            if vmaddr <= va < vmaddr+vmsize:
                return fileoff + (va-vmaddr), segname
        off += cmdsize
    raise SystemExit("va not mapped: %x" % va)
if __name__ == '__main__':
    va = int(sys.argv[1], 0); n = int(sys.argv[2], 0) if len(sys.argv)>2 else 32
    off, seg = va_to_off(va)
    b = data[off:off+n]
    print("seg", seg, "off %#x" % off, "bytes", b.hex())
    for i in range(0, len(b)//4*4, 4):
        f = struct.unpack_from('<f', b, i)[0]
        u = struct.unpack_from('<I', b, i)[0]
        print("  +%#x  %#010x  float=%r" % (i, u, f))
