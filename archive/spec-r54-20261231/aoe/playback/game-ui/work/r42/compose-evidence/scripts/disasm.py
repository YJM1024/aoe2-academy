#!/usr/bin/env python3
"""Disassemble a VA range of the installed arm64 AoE2DE executable (read-only).
Usage: disasm.py <hexVA> <nbytes>
Mapping: main binary is a Mach-O arm64 image based at 0x100000000; for the
__TEXT segment file offset == VA - 0x100000000 (verified in p1-engine evidence).
"""
import sys, struct
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3/site-packages')
import capstone
BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
def main():
    va = int(sys.argv[1], 16); n = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x80
    buf = open(BIN, 'rb').read()
    # parse Mach-O load commands to find the segment containing va
    magic, cputype, cpusub, filetype, ncmds, sizeofcmds, flags, reserved = struct.unpack_from('<IiiIIIII', buf, 0)
    off = 0x20
    fo = None
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from('<II', buf, off)
        if cmd == 0x19:  # LC_SEGMENT_64
            name = buf[off+8:off+24].split(b'\0')[0].decode()
            vmaddr, vmsize, fileoff, filesize = struct.unpack_from('<QQQQ', buf, off+24)
            if vmaddr <= va < vmaddr + vmsize:
                fo = fileoff + (va - vmaddr)
                print(f'# segment {name} vmaddr=0x{vmaddr:x} fileoff=0x{fileoff:x} -> file 0x{fo:x}')
        off += cmdsize
    if fo is None:
        print('VA not in any segment'); return
    code = buf[fo:fo+n]
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = False
    for i in md.disasm(code, va):
        print(f'{i.address:08x}: {i.bytes.hex():10s} {i.mnemonic:8s} {i.op_str}')
if __name__ == '__main__':
    main()
