#!/usr/bin/env python3
# R47-world-next: 对比 union / p1 两套可见度网格在 9-17 帧是否与参考更暗区域一致。
import json, zlib, base64, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def cmap(pol,i):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol]['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    gr=a.reshape(120,120)
    yy,xx=np.mgrid[0:1080,0:1920]
    uu=u+(xx+0.5-960)/(48*s); vv=v+(yy+0.5-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    v=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    c=np.zeros((1080,1920),dtype=np.uint8); c[v]=gr[iy[v],ix[v]]
    return c
for i in (10,11,13,16):
    R=luma(np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64))
    C=luma(np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64))
    for pol in ('p1','union'):
        c=cmap(pol,i)[100:940,340:1530]; rr=R[100:940,340:1530]; cc=C[100:940,340:1530]
        row=[]
        for k in (0,1,2):
            m=c==k
            row.append('c%d n=%d ratio=%.3f'%(k,m.sum(),rr[m].mean()/cc[m].mean()) if m.sum()>500 else 'c%d -'%k)
        print(i+1,pol,' | '.join(row))
