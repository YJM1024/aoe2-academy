#!/usr/bin/env python3
import re,sys,struct
sys.path.insert(0,'scripts')
from read_va import data, va_to_off
asm=open('logs/f_10290c5c0.txt').read().splitlines()
# find adrp x, #0x10417c000 followed by add x, x, #imm
cur=None
names={}
for i,l in enumerate(asm):
    m=re.match(r'([0-9a-f]+):.*adrp x\d+, #(0x[0-9a-f]+)',l)
    if m:
        cur=int(m.group(2),16)
    m=re.match(r'([0-9a-f]+):.*add x\d+, x\d+, #(0x[0-9a-f]+)',l)
    if m and cur:
        va=cur+int(m.group(2),16)
        try:
            off,seg=va_to_off(va)
            s=data[off:off+80].split(b'\0')[0]
            if len(s)>1 and all(32<=c<127 for c in s):
                names[m.group(1)]=(va,s.decode())
        except Exception as e:
            pass
for a,(va,s) in names.items():
    print(a,hex(va),s)
