#!/usr/bin/env python3
"""Read NUL-terminated strings at Mac VAs (read-only)."""
import sys, struct
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data = open(BIN,'rb').read()
def va_to_off(va):
    ncmds = struct.unpack_from('<I', data, 16)[0]
    off = 32
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', data, off)
        if cmd == 0x19:
            vmaddr, vmsize, fileoff, filesize = struct.unpack_from('<QQQQ', data, off+24)
            if vmaddr <= va < vmaddr+vmsize: return fileoff + (va-vmaddr)
        off += cmdsize
    raise SystemExit("va not mapped: %x" % va)
for a in sys.argv[1:]:
    va = int(a, 0); off = va_to_off(va)
    end = data.index(b'\0', off)
    print("%x: %r" % (va, data[off:end].decode('utf-8','replace')))
