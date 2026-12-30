import sys, struct
sys.path.insert(0,'/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/spec-flow/scripts')
from lib import DATA, SEGS, read
def scan():
    out=[]
    for seg,va0,sz,fo,fs in SEGS:
        if seg in ('__PAGEZERO','__LINKEDIT'): continue
        buf=DATA[fo:fo+fs]
        i=0; n=len(buf)
        while i+8<=n:
            q=struct.unpack_from('<Q',buf,i)[0]
            if 0x100014000 <= q < 0x103dc4000:
                j=i
                while j+8<=n:
                    q2=struct.unpack_from('<Q',buf,j)[0]
                    if 0x100014000<=q2<0x103dc4000: j+=8
                    else: break
                cnt=(j-i)//8
                if cnt>=8:
                    out.append((va0+i,cnt,seg))
                i=j
            else: i+=8
    return out
if __name__=='__main__':
    ts=scan()
    print("tables>=8:",len(ts))
    for va,c,seg in sorted(ts,key=lambda t:-t[1])[:40]:
        print("%#x %d %s"%(va,c,seg))
