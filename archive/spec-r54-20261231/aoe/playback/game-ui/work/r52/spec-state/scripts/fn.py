#!/usr/bin/env python3
"""fn.py ADDR [ADDR...] : locate enclosing function start (Arm64, conservative)."""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-state/scripts')
from lib import DATA, TEXT_VA, TEXT_OFF, TEXT_SIZE, dis, read

def insn(va):
    o=va-TEXT_VA
    return struct.unpack_from('<I',DATA,TEXT_OFF+o)[0]

def is_prologue(va):
    w=insn(va)
    # sub sp, sp, #imm  (0xd1/0xd2? ARM64 SUB immediate 64: 0xd10xxxxx with Rd=31,Rn=31) 
    if (w & 0xff8003ff)==0xd10003ff: return True
    # stp x29,x30,[sp,#imm]! / stp x29,x30,[sp,#imm]
    if (w & 0xffc07fff) in (0xa9800000,0x29000000,0xa9be0000): return True
    return False

def find_start(addr, limit=0x3000):
    a=addr
    while a> addr-limit and a>=TEXT_VA:
        if is_prologue(a):
            # verify the instruction right after prologue continues (mov x29,sp or stp)
            return a
        a-=4
    return None

if __name__=='__main__':
    for x in sys.argv[1:]:
        a=int(x,0)
        s=find_start(a)
        print(hex(a),'->',hex(s) if s else None)
