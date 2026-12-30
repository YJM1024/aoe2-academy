#!/usr/bin/env python3
"""offscan.py OFF1 [OFF2 ...] : scan __TEXT arm64 for ldr/str unsigned-offset instructions
with the given immediate offsets; then cluster addresses into functions (gaps > 0x800)."""
import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-state/scripts')
from lib import TEXTBUF, TEXT_VA
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
md=Cs(CS_ARCH_ARM64, CS_MODE_ARM)
def scan(offs):
    want=set(offs); out={o:[] for o in offs}
    for i in range(0,len(TEXTBUF)-4,4):
        w=int.from_bytes(TEXTBUF[i:i+4],'little')
        # load/store register unsigned immediate: 0x39000000 family
        if (w & 0x3b000000)==0x39000000:
            sz=(w>>30)&3
            imm=((w>>10)&0xfff)<<sz
            if imm in want:
                ins=md.disasm(TEXTBUF[i:i+4],TEXT_VA+i)
                ins=next(ins,None)
                if ins: out[imm].append((TEXT_VA+i,ins.mnemonic,ins.op_str))
    return out
def clusters(addrs, gap=0x1200):
    addrs=sorted(set(addrs)); out=[]; cur=[]
    for a in addrs:
        if cur and a-cur[-1]>gap: out.append(cur); cur=[]
        cur.append(a)
    if cur: out.append(cur)
    return out
if __name__=='__main__':
    offs=[int(a,0) for a in sys.argv[1:]]
    r=scan(offs)
    alladdr=[]
    for o in offs:
        print("== offset %#x: %d hits"%(o,len(r[o])))
        for a,m,s in r[o][:20]: print("  %x: %-8s %s"%(a,m,s))
        alladdr+= [a for a,_,_ in r[o]]
    print("== clusters of all hits:")
    for c in clusters(alladdr):
        print("  %x..%x (%d hits)"%(c[0],c[-1],len(c)))
