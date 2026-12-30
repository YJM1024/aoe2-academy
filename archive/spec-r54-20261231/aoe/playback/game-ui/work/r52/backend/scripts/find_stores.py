import sys,struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
import macho
def stores_to(addr):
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
        for j in range(1,12):
            v=struct.unpack_from('<I',tb,i+4*j)[0]
            rn=(v>>5)&0x1f; rt=v&0x1f
            if rn!=rd: continue
            op=(v>>22)&0x3ff
            # 64-bit STR (immediate) encoding: size=11 (bits31:30), 111000 opc? Standard: 0xf9000000 mask 0xffc00000
            if (v & 0xffc00000)==0xf9000000:
                imm12=((v>>10)&0xfff)*8
                if page+imm12==addr:
                    out.append((TEXT_VA+i+4*j, rt, 'str64'))
            elif (v & 0xffc00000)==0xb9000000:
                imm12=((v>>10)&0xfff)*4
                if page+imm12==addr:
                    out.append((TEXT_VA+i+4*j, rt, 'str32'))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        va=int(a,0); r=stores_to(va)
        print("%#x stores:"%va)
        for s,rt,k in r: print("  %#x %s %s"%(s,k,macho.func_containing(s)))
