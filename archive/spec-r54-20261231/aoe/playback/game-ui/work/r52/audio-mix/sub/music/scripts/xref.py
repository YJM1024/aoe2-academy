import sys, struct, bisect
sys.path.insert(0,'.');
from lib import *
# scan executable segment for adrp+add pairs producing target
def scan_adrp_add(targets, text_start=None, text_end=None):
    if text_start is None:
        for s in SEGS:
            if s[0]=='__TEXT': text_start,text_end=s[1],s[1]+s[2]
        # functions in __TEXT; but executable code is __TEXT? Actually __TEXT_EXEC maybe
    res={t:[] for t in targets}
    for s in SEGS:
        if s[0] not in ('__TEXT','__TEXT_EXEC'): continue
        base=s[1]; fo=s[3]; sz=s[2]
        for off in range(0, sz-8, 4):
            w=struct.unpack_from('<I',data,fo+off)[0]
            if (w & 0x9f000000)==0x90000000:  # adrp
                imm=((w>>5)&0x7ffff)<<2 | ((w>>29)&3)
                if imm & 0x80000: imm-=0x100000
                pc=base+off
                page=(pc & ~0xfff) + imm
                nxt=struct.unpack_from('<I',data,fo+off+4)[0]
                if (nxt & 0xff800000)==0x91000000:
                    imm12=(nxt>>10)&0xfff; sh=(nxt>>22)&1
                    if sh: imm12<<=12
                    tgt=page+imm12
                    if tgt in res: res[tgt].append(pc)
    return res
