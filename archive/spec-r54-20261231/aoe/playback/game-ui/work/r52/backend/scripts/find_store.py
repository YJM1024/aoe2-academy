import sys,struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
import macho
def refs_to(addr, want_store=False):
    tb=TEXTBUF; out=[]
    for i in range(0,len(tb)-4,4):
        w=struct.unpack_from('<I',tb,i)[0]
        if (w & 0x9f000000)!=0x90000000: continue
        immlo=(w>>29)&3; immhi=(w>>5)&0x7ffff
        imm=(immhi<<2)|immlo
        if imm & (1<<20): imm-=(1<<21)
        page=((TEXT_VA+i)&~0xfff)+(imm<<12)
        if not (page <= addr < page+0x1000): continue
        rd=w&0x1f
        for j in range(1,10):
            v=struct.unpack_from('<I',tb,i+4*j)[0]
            rn=(v>>5)&0x1f
            if rn!=rd: continue
            if (v & 0xffc00000)==0x91000000:
                target=page+((v>>10)&0xfff)
                if target==addr:
                    out.append(TEXT_VA+i+4*j)
            elif (v & 0xffc00000)==0xf9000000 and want_store:
                # str x?, [rd, #imm]
                imm=((v>>10)&0xfff)*8
                if page+imm==addr or imm==0:
                    out.append(TEXT_VA+i+4*j)
    return out
if __name__=='__main__':
    a=int(sys.argv[1],0)
    r=refs_to(a)
    fns=sorted(set(macho.func_containing(x)[0] for x in r))
    print("%#x refs=%d funcs=%d"%(a,len(r),len(fns)))
    for f in fns: print("  %#x"%f)
