#!/usr/bin/env python3
"""Decode the option-description static table read by builder 0x1028f0570 -> 0x1028f1ca8.
Entries are 0x14 bytes: [id u32][payload 16 bytes]. Payload interpreted per type byte written in builder."""
import struct, sys
from capstone import *
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
def rd(va,n):
    if 0x100000000<=va<0x1047d8000: off=va-0x100000000
    elif 0x1047d8000<=va<0x104afc000: off=0x47d8000+(va-0x1047d8000)
    else: raise Exception(hex(va))
    return d[off:off+n]
# horse: interpret builder instructions: q0 copied from data page, then byte = w9 (1 or 0) at offset+0x10 of the 20-byte record
start=0x1028f0570; end=0x1028f1578
ins=list(md.disasm(d[start-0x100000000:end-0x100000000], start))
# track: current record base offset (sp-relative) and current data source; simpler: parse lines textually
import re
lines=[l for l in open('/dev/stdin')] if False else None
