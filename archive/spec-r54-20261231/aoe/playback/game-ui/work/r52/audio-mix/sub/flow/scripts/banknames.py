import sys,struct
sys.path.insert(0,'scripts')
from lib import *
from cfix import ptr
# WwiseManager instance around 0x10569cd38; bank tables at ? 0x10569cd40 per summary
# dump 0x10569cd40 .. and +0xe60
for base in (0x10569cd40, 0x10569cd40+0xe60):
    print("== table",hex(base))
    for i in range(0,0x60,0x18):
        va=base+i
        b,e,cap=struct.unpack('<QQQ',read(va,24))
        print(hex(va), "begin",hex(b),"end",hex(e), "n", (e-b)//8 if e>=b else '?')
        if e>b and e-b<0x2000:
            for p in range(b,e,8):
                pv=struct.unpack('<Q',read(p,8))[0]
                s=cstr(pv,120) if pv else ''
                print("   ",hex(pv),repr(s))
