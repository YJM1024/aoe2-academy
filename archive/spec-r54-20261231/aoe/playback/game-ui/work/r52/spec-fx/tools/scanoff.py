#!/usr/bin/env python3
"""Scan __text for unsigned-offset load/store instructions with a given immediate (byte offset).
Usage: scanoff.py 0x1c10 [0x1bf8 ...]"""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
def scan(off):
    hits=[]
    for i in range(0,len(TEXTBUF)-4,4):
        w=struct.unpack_from('<I',TEXTBUF,i)[0]
        # 64-bit unsigned imm load/store: size bits 31:30 = 11, opc 29:27, fixed bits...
        op=(w>>21)&0xf
        if (w & 0x3b000000)==0x39000000:  # LDR/STR/PRFM imm family (U bit 24=1 for unsigned off)
            imm12=((w>>10)&0xfff)*8
            if imm12==off:
                hits.append((TEXT_VA+i,w))
    return hits
if __name__=='__main__':
    for a in sys.argv[1:]:
        off=int(a,0); h=scan(off)
        print("offset %#x hits=%d"%(off,len(h)))
        for va,w in h[:40]:
            print("   %x  %08x"%(va,w))
