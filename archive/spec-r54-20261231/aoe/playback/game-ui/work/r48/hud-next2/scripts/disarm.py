#!/usr/bin/env python3
"""Disassemble a VA range of the installed arm64 AoE2DE executable (read-only).
Usage: dis.py <hexVA> <hexEnd>
"""
import sys, struct
sys.path.insert(0, '/Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/lib/python3/site-packages')
import capstone
BIN = '/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
buf = open(BIN, 'rb').read()
magic, cputype, cpusub, filetype, ncmds, sizeofcmds, flags, reserved = struct.unpack_from('<IiiIIIII', buf, 0)
seg = []
off = 0x20
for _ in range(ncmds):
    cmd, cmdsize = struct.unpack_from('<II', buf, off)
    if cmd == 0x19:
        name = buf[off+8:off+24].split(b'\0')[0].decode()
        vmaddr, vmsize, fileoff, filesize = struct.unpack_from('<QQQQ', buf, off+24)
        seg.append((vmaddr, vmsize, fileoff, name))
    off += cmdsize

def fo(va):
    for vmaddr, vmsize, fileoff, name in seg:
        if vmaddr <= va < vmaddr + vmsize:
            return fileoff + (va - vmaddr)
    return None

def s_at(va):
    f = fo(va)
    if f is None: return None
    m = buf[f:f+120]
    i = 0
    while i < len(m) and (32 <= m[i] < 127 or m[i] >= 0x80):
        i += 1
    if i >= 3:
        try: return m[:i].decode('utf-8', 'replace')
        except Exception: return None
    return None

va = int(sys.argv[1], 16); end = int(sys.argv[2], 16)
f = fo(va)
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
md.detail = True
for i in md.disasm(buf[f:f + (end - va)], va):
    ann = ''
    # annotate adrp pages: operands imm
    try:
        if i.mnemonic == 'adrp':
            p = i.operands[1].imm
            ann = '; page=%x' % p
        else:
            for op in i.operands:
                if op.type == capstone.arm64.ARM64_OP_MEM and op.mem.base == 0:
                    pass
    except Exception:
        pass
    line = '%x: %s %s' % (i.address, i.mnemonic, i.op_str)
    for tok in i.op_str.replace(',', ' ').split():
        tok = tok.strip('[]')
        if tok.startswith('#0x') and tok.endswith() if False else tok.startswith('#0x'):
            try:
                v = int(tok[1:], 16)
            except ValueError:
                continue
            if v > 0x100000000:
                s = s_at(v)
                if s: line += '   ; "%s"' % s[:60]
    print(line + ann)
