import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS
def va_of(off):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if fo<=off<fo+fs: return va0+(off-fo)
    return None
def off_of(va):
    for seg,va0,sz,fo,fs in SEGS:
        if seg=='__PAGEZERO': continue
        if va0<=va<va0+fs: return fo+(va-va0)
    return None
nm=sys.argv[1].encode()+b'\0'
hits=[]; i=0
while True:
    j=DATA.find(b'\x00'+nm,i)
    if j<0: break
    hits.append(va_of(j+1)); i=j+1
print("name va:", [hex(x) for x in hits])
# typeinfo: vtable ptr (8) -> name ptr -> name
for nva in hits:
    nb=struct.pack('<Q',nva)
    k=0
    while True:
        j=DATA.find(nb,k)
        if j<0: break
        tva=va_of(j)
        # check that at j-8 .. j there is a pointer to __ZTI... or looks like typeinfo: [vtable ptr][name ptr]
        print("name ref at", hex(tva), "prev8=", hex(struct.unpack_from('<Q',DATA,j-8)[0]))
        k=j+1
