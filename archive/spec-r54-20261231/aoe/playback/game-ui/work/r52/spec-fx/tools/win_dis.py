#!/usr/bin/env python3
"""Disassemble Windows exe (RVA view; module base 0x140000000). Usage: win_dis.py start_rva end_rva"""
import sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
import pefile
EXE="/tmp/p1fx/AoE2DE_s.exe"
d=open(EXE,'rb').read()
md=Cs(CS_ARCH_X86, CS_MODE_64)
pe=pefile.PE(EXE, fast_load=True)
def off(va):
    rva=va-0x140000000 if va>=0x140000000 else va
    for se in pe.sections:
        if se.VirtualAddress<=rva<se.VirtualAddress+se.Misc_VirtualSize:
            return se.PointerToRawData+(rva-se.VirtualAddress)
    return None
s=int(sys.argv[1],16); e=int(sys.argv[2],16)
o=off(s)
if o is None: print("no section for",hex(s)); sys.exit(1)
buf=d[o:o+(e-s)]
base=s if s<0x140000000 else s
for ci in md.disasm(buf, base):
    print(f"{ci.address:x}: {ci.bytes.hex():24} {ci.mnemonic} {ci.op_str}")
