#!/usr/bin/env python3
import struct, sys
BIN='/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II'
TOFF=0x14000; TVA=0x100014000; TS=0x3daaa80
D=open(BIN,'rb').read()
def callers(target):
    out=[]
    buf=D[TOFF:TOFF+TS]
    for i in range(0,len(buf)-4,4):
        ins=struct.unpack_from('<I',buf,i)[0]
        if (ins & 0xFC000000)==0x94000000:
            imm=ins & 0x3FFFFFF
            if imm & 0x2000000: imm-=0x4000000
            va=TVA+i
            if va+imm*4==target: out.append(va)
        elif (ins & 0xFC000000)==0x14000000:
            imm=ins & 0x3FFFFFF
            if imm & 0x2000000: imm-=0x4000000
            va=TVA+i
            if va+imm*4==target: out.append(va)
    return out
if __name__=='__main__':
    for t in sys.argv[1:]:
        t=int(t,16)
        print(hex(t), ['%x'%c for c in callers(t)])
