import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
import macho
def hits(off, kind='any'):
    out=[]
    for i in range(0,len(TEXTBUF)-4,4):
        w=struct.unpack_from('<I',TEXTBUF,i)[0]
        if (w & 0x3b000000)!=0x39000000 and (w & 0x3b000000)!=0x39000000: continue
        imm=((w>>10)&0xfff)*8
        if imm!=off: continue
        base=(w>>5)&0x1f
        if kind=='str' and not (w & 0x00400000): continue  # L bit=0 means store? bit22 is L
        out.append((TEXT_VA+i, w, base))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        off=int(a,0)
        hs=hits(off)
        byfn={}
        for va,w,base in hs:
            f=macho.func_containing(va)[0]; byfn.setdefault(f,0); byfn[f]+=1
        print("off %#x: %d hits in %d funcs"%(off,len(hs),len(byfn)))
        # print functions in ranges of interest (renderer)
        for f,c in sorted(byfn.items()):
            if 0x102800000<=f<0x103500000:
                print("   fn %#x x%d"%(f,c))
