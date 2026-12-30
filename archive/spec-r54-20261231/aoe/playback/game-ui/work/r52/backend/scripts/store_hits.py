import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
import macho
def hits(off):
    out=[]
    for i in range(0,len(TEXTBUF)-4,4):
        w=struct.unpack_from('<I',TEXTBUF,i)[0]
        if (w & 0x3b000000)!=0x39000000: continue
        imm=((w>>10)&0xfff)*8
        if imm!=off: continue
        L=(w>>22)&1
        out.append((TEXT_VA+i,w,L))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        off=int(a,0); hs=hits(off)
        st=[h for h in hs if h[2]==0]
        print("off %#x: %d hits, %d stores"%(off,len(hs),len(st)))
        for va,w,_ in st:
            print("   STORE %#x fn %#x %s"%(va, macho.func_containing(va)[0], 'lsl' if (w>>26)==0 else ''))
