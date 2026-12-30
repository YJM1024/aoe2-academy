#!/usr/bin/env python3
"""Find all store instructions whose immediate-offset access covers byte +0x14c
(STR/STP/STUR, S/D/Q registers, and general W/X for completeness). Read-only."""
import sys, re
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
BIN = "/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
TEXT_OFF = 0x14000; TEXT_VA = 0x100014000; TEXT_SIZE = 0x3daaa80
data = open(BIN,'rb').read()
text = data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
md.detail = True
hits = []
# only decode bytes whose top bits look like load/store immediate group: bits 29-27=111? use permissive prefilter
for off in range(0, len(text)-4, 4):
    w = int.from_bytes(text[off:off+4],'little')
    # STUR unscaled: 0b10 111 0 00 0 xxx 00 imm9 Rn Rt ; STR imm: 0b10 111 0 01 0 0 imm12 Rn Rt (some fields vary)
    if not (0x38000000 <= (w & 0x3f000000) <= 0x3c000000):
        pass
    ins = list(md.disasm(text[off:off+4], TEXT_VA+off))
    if not ins: continue
    i = ins[0]
    if not i.mnemonic.startswith('st'): continue
    ops = i.op_str
    # parse memory operand [reg, #imm]
    m = re.search(r'\[(\w+)(?:,\s*#(-?0x[0-9a-f]+|-?\d+))?\]', ops)
    if not m: continue
    imm = 0
    if m.group(2):
        try: imm = int(m.group(2), 0)
        except: continue
    # determine width from register names
    regs = [r.strip() for r in ops.split(',')]
    width = 0
    first = regs[0] if regs else ''
    if first.startswith('q'): width = 16
    elif first.startswith('d'): width = 8
    elif first.startswith('s'): width = 4
    elif first.startswith('w'): width = 4
    elif first.startswith('x'): width = 8
    elif first.startswith('b') or first.startswith('h'): width = 2
    count = 2 if i.mnemonic in ('stp','stnp','ldp') else 1
    total = width*count
    if imm <= 0x14c < imm+total:
        hits.append((TEXT_VA+off, i.mnemonic, ops, imm, total))
for h in hits:
    print("%x  %s %s   ; imm=%#x width=%d" % h)
print("n=", len(hits))
