#!/usr/bin/env python3
"""Read-only scans of the installed arm64 AoE2DE Mach-O for r44-sprites evidence."""
import struct, sys
BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
BASE = 0x100000000

def segs(buf):
    ncmds = struct.unpack_from('<I', buf, 16)[0]
    off = 0x20; out = []
    for _ in range(ncmds):
        cmd, size = struct.unpack_from('<II', buf, off)
        if cmd == 0x19:
            name = buf[off+8:off+24].split(b'\0')[0].decode()
            vm, vs, fo, fs = struct.unpack_from('<QQQQ', buf, off+24)
            out.append((name, vm, vs, fo, fs))
        off += size
    return out

def find_string(buf, s):
    b = s.encode(); res = []; i = 0
    while True:
        i = buf.find(b, i)
        if i < 0: break
        res.append(i); i += 1
    return res

def main():
    buf = open(BIN, 'rb').read()
    sg = segs(buf)
    print('segments:', [(n, hex(vm), hex(vs), hex(fo), hex(fs)) for n, vm, vs, fo, fs in sg])
    # section of 0x104d2fab8
    for name, vm, vs, fo, fs in sg:
        if vm <= 0x104d2fab8 < vm + vs:
            print('tint table in segment', name, 'fileoff', hex(fo + 0x104d2fab8 - vm))
    # mach-o sections
    ncmds = struct.unpack_from('<I', buf, 16)[0]; off = 0x20
    for _ in range(ncmds):
        cmd, size = struct.unpack_from('<II', buf, off)
        if cmd == 0x19:
            sect = off + 72
            nsect = struct.unpack_from('<I', buf, off + 64)[0]
            for k in range(nsect):
                so = sect + k * 80
                sname = buf[so:so+16].split(b'\0')[0].decode()
                addr, sz, foff = struct.unpack_from('<QQI', buf, so+32)
                if addr and addr <= 0x104d2fab8 < addr + sz:
                    print('section:', sname, hex(addr), hex(sz), 'fileoff', hex(foff))
        off += size
    # references to 0x104d2fab8 (adrp+add, or adrp+ldr) via adrp scan on page 0x104d20000
    refs = []
    for i in range(0, len(buf) - 8, 4):
        w = struct.unpack_from('<I', buf, i)[0]
        if (w & 0x9f00001f) == 0x90000000:  # ADRP
            imm = ((w >> 5) & 0x7ffff) << 2 | ((w >> 29) & 3)
            if imm & (1 << 20): imm -= 1 << 21
            pc = BASE + i
            page = (pc & ~0xfff) + (imm << 12)
            if page == 0x104d2f000:
                w2 = struct.unpack_from('<I', buf, i+4)[0]
                # ADD imm: 0x91000000 mask
                if (w2 & 0xff800000) == 0x91000000:
                    imm12 = (w2 >> 10) & 0xfff
                    sh = (w2 >> 22) & 1
                    if (((w2 >> 5) & 31)) == (w & 31):
                        tgt = page + (imm12 << (12*sh))
                        if abs(tgt - 0x104d2fab8) < 0x200:
                            refs.append((hex(pc), 'add', hex(tgt)))
                elif (w2 & 0xffc00000) in (0xf9400000, 0xf9800000, 0x39400000, 0xb9400000):
                    pass
    print('adrp+add refs near tint table:', refs[:40])

if __name__ == '__main__':
    main()
