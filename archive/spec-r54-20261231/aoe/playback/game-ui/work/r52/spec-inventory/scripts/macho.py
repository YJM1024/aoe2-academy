#!/usr/bin/env python3
"""Mach-O reader: segments/sections, function starts, symbol table, strings."""
import struct, sys

BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
D = open(BIN, 'rb').read()


def _segments():
    # assume single thin arm64 mach-o at offset 0
    magic, cputype, cpusub, filetype, ncmds, sizeofcmds, flags, res = struct.unpack_from('<IiiIIIII', D, 0)
    off = 32
    segs = []
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', D, off)
        if cmd == 0x19:  # LC_SEGMENT_64
            name = D[off+8:off+24].split(b'\0')[0].decode('latin1')
            vmaddr, vmsize, fileoff, filesize, maxprot, initprot, nsects, flags2 = struct.unpack_from('<QQQQiiII', D, off+24)
            soff = off + 72
            secs = []
            for _s in range(nsects):
                secname = D[soff:soff+16].split(b'\0')[0].decode('latin1')
                sgname = D[soff+16:soff+32].split(b'\0')[0].decode('latin1')
                addr, size, foff, align, reloff, nreloc, sflags = struct.unpack_from('<QQIIIII', D, soff+32)
                secs.append(dict(secname=secname, segname=sgname, addr=addr, size=size, offset=foff, flags=sflags))
                soff += 80
            segs.append(dict(name=name, vmaddr=vmaddr, vmsize=vmsize, fileoff=fileoff, filesize=filesize, secs=secs))
        elif cmd == 0x26:  # LC_FUNCTION_STARTS
            dataoff, datasize = struct.unpack_from('<II', D, off+8)
            segs_meta = ('fnstarts', dataoff, datasize)
        off += cmdsize


def load_commands():
    magic, cputype, cpusub, filetype, ncmds, sizeofcmds, flags, res = struct.unpack_from('<IiiIIIII', D, 0)
    off = 32
    out = dict(segs=[], fnstarts=None, symtab=None)
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', D, off)
        if cmd == 0x19:
            name = D[off+8:off+24].split(b'\0')[0].decode('latin1')
            vmaddr, vmsize, fileoff, filesize = struct.unpack_from('<QQQQ', D, off+24)
            nsects = struct.unpack_from('<I', D, off+64)[0]
            soff = off + 72
            secs = []
            for _s in range(nsects):
                secname = D[soff:soff+16].split(b'\0')[0].decode('latin1')
                addr, size, foff = struct.unpack_from('<QQI', D, soff+32)
                sflags = struct.unpack_from('<I', D, soff+64)[0]
                secs.append(dict(secname=secname, segname=name, addr=addr, size=size, offset=foff, flags=sflags))
                soff += 80
            out['segs'].append(dict(name=name, vmaddr=vmaddr, vmsize=vmsize, fileoff=fileoff, filesize=filesize, secs=secs))
        elif cmd == 0x26:
            dataoff, datasize = struct.unpack_from('<II', D, off+8)
            out['fnstarts'] = (dataoff, datasize)
        elif cmd == 0x02:
            symoff, nsyms, stroff, strsize = struct.unpack_from('<IIII', D, off+8)
            out['symtab'] = (symoff, nsyms, stroff, strsize)
        off += cmdsize
    return out


def fn_starts():
    lc = load_commands()
    dataoff, datasize = lc['fnstarts']
    blob = D[dataoff:dataoff+datasize]
    base = 0x100000000
    out = []
    p = 0
    addr = base
    while p < len(blob):
        val = 0
        shift = 0
        while True:
            b = blob[p]; p += 1
            val |= (b & 0x7f) << shift
            shift += 7
            if not (b & 0x80):
                break
        if val == 0:
            break
        addr += val
        out.append(addr)
    return out


def syms():
    lc = load_commands()
    so, ns, sto, ss = lc['symtab']
    out = []
    for i in range(ns):
        n_strx, n_type, n_sect, n_desc, n_value = struct.unpack_from('<IBBHQ', D, so + i*16)
        e = D.find(b'\0', sto + n_strx)
        name = D[sto + n_strx:e].decode('latin1')
        out.append(dict(name=name, addr=n_value, type=n_type, sect=n_sect))
    return out


if __name__ == '__main__':
    lc = load_commands()
    for s in lc['segs']:
        print(s['name'], hex(s['vmaddr']), hex(s['vmsize']), hex(s['fileoff']), hex(s['filesize']))
        for x in s['secs']:
            print('   ', x['secname'], hex(x['addr']), hex(x['size']), hex(x['offset']))
    fs = fn_starts()
    print('fn starts:', len(fs), hex(fs[0]), hex(fs[-1]))
    sy = syms()
    print('syms:', len(sy))
