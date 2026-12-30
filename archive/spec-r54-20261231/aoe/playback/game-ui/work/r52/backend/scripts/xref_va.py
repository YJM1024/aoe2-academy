import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS, vaoff
from lib import TEXTBUF, TEXT_VA
def refs(va, n=50):
    out=[]
    # pointer literal
    b=struct.pack('<Q',va); i=0
    while True:
        j=DATA.find(b,i)
        if j<0: break
        out.append(('ptr', vaoff_rev(j))); i=j+1
    return out
def vaoff_rev(off):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if fo<=off<fo+fs: return va0+(off-fo)
    return None
if __name__=='__main__':
    for a in sys.argv[1:]:
        va=int(a,0)
        r=refs(va)
        print(hex(va), [(k, hex(x)) for k,x in r][:30])
