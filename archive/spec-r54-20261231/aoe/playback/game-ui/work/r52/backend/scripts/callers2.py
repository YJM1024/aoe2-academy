import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import TEXTBUF,TEXT_VA
def callers(tgt):
    out=[]
    tb=TEXTBUF
    for i in range(0,len(tb)-4,4):
        w=int.from_bytes(tb[i:i+4],'little')
        if (w & 0xfc000000)==0x94000000:
            imm=w & 0x03ffffff
            if imm & 0x02000000: imm-=0x04000000
            if TEXT_VA+i+imm*4==tgt: out.append(TEXT_VA+i)
    return out
for a in sys.argv[1:]:
    t=int(a,0); c=callers(t); print(hex(t), len(c), ' '.join(hex(x) for x in c))
