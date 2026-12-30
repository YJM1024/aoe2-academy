import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF, TEXT_VA
import macho
# STP/LDP (immediate) 64-bit: opc=10, 101, V=0 ; mask
def hits(off):
    out=[]
    for i in range(0,len(TEXTBUF)-4,4):
        w=struct.unpack_from('<I',TEXTBUF,i)[0]
        if (w & 0xffc00000)==0xa9000000: # STP 64-bit
            imm7=(w>>15)&0x7f
            if imm7 & 0x40: imm7-=0x80
            if imm7*8==off:
                out.append((TEXT_VA+i,'STP',w))
        if (w & 0xffc00000)==0xa9400000: # LDP 64-bit
            imm7=(w>>15)&0x7f
            if imm7 & 0x40: imm7-=0x80
            if imm7*8==off:
                out.append((TEXT_VA+i,'LDP',w))
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        o=int(a,0); h=hits(o)
        print("== %#x %d hits"%(o,len(h)))
        for va,k,w in h:
            f=macho.func_containing(va)[0]
            if 0x102800000<=f<0x103500000: print("  %#x %s fn=%#x"%(va,k,f))
