import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
import macho
def hits(off, want=None):
    out=[]
    for i in range(0,len(TEXTBUF)-4,4):
        w=struct.unpack_from('<I',TEXTBUF,i)[0]
        fam=(w & 0x3b000000)
        if fam not in (0x39000000,0x39000000): continue
        # handle unsigned imm 12 scaled: for ldrb/strb scale=1
        size=(w>>30)&3
        imm=((w>>10)&0xfff) << size
        if imm!=off: continue
        L=(w>>22)&1
        if want=='load' and not L: continue
        if want=='store' and L: continue
        out.append((TEXT_VA+i,w,L,size))
    return out
if __name__=='__main__':
    off=int(sys.argv[1],0); want=sys.argv[2] if len(sys.argv)>2 else None
    for va,w,L,size in hits(off,want):
        print("%#x %s fn=%#x sz=%d"%(va,'L' if L else 'S',macho.func_containing(va)[0],size))
