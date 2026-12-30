#!/usr/bin/env python3
"""Scan Windows exe .text for indirect call [reg+disp] via 8B/FF encodings and report sites for state-related vtables."""
import sys, struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
EXE="/tmp/p1fx/AoE2DE_s.exe"
d=open(EXE,'rb').read()
secs=[(".text",0x400,0x3195000,0x1000)]
md=Cs(CS_ARCH_X86, CS_MODE_64)
want=set(int(x,16) for x in sys.argv[1:]) or {0x118,0x120,0xa0,0xa8,0xb0,0xb8}
for name,off,size,va in secs:
    buf=d[off:off+size]
    # find FF /2 with modrm rm=... disp8/32 ; use capstone linear scan of hits: search for 0xFF 0x5? / 0xFF 0x9?
    i=0; n=len(buf)
    hits=[]
    while i<n-6:
        b=buf[i]
        if b==0xFF and (buf[i+1]&0x38)==0x10:
            modrm=buf[i+1]
            mod=modrm>>6; rm=modrm&7
            if mod in (1,2) and rm!=4:
                disp=struct.unpack_from('<b',buf,i+2)[0] if mod==1 else struct.unpack_from('<i',buf,i+2)[0]
                if disp in want:
                    hits.append((va+i,disp))
            # mod=1 disp8 only here; mod=2 handled above
        i+=1
    print(name,len(hits),"hits")
    from collections import Counter
    print(Counter(hex(x[1]) for x in hits))
    for addr,disp in hits:
        print(f"== {addr:x} call [{disp:#x}]")
