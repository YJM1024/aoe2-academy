import sys
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS
def va_of(off):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if fo<=off<fo+fs: return va0+(off-fo), seg
    return None,None
for s in sys.argv[1:]:
    b=s.encode(); i=0; n=0
    while True:
        j=DATA.find(b,i)
        if j<0: break
        va,seg=va_of(j)
        print("%#x %s %s  ctx=%r"%(va, seg, s, DATA[max(0,j-24):j+len(b)+24]))
        i=j+1; n+=1
        if n>10: break
