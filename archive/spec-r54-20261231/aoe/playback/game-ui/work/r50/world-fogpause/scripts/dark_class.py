#!/usr/bin/env python3
"""R50: for reference frames, which visibility class do the reference-dark pixels belong to (p1 vs union)?"""
import json, zlib, base64, numpy as np, os
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=sorted([r for r in os.listdir(G+'playback/reference/game') if r[0].isdigit()])[:18]
def grid(pol,i):
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol]['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    return a.reshape(120,120)
out={}
for i in range(18):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    H,W=R.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]
    uu=u+(xx-960)/(48*s); vv=v+(yy-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    roi=(slice(100,940),slice(340,1530))
    lr=(0.2126*R[...,0]+0.7152*R[...,1]+0.0722*R[...,2]); lc=(0.2126*C[...,0]+0.7152*C[...,1]+0.0722*C[...,2])
    dark=(lr/np.maximum(lc,1)<0.8)&valid
    d=roi
    row={'dark_frac':round(float(dark[d].mean()),3)}
    for pol in ('p1','union'):
        gr=grid(pol,i)
        cls=np.full((H,W),-1,dtype=np.int8); cls[valid]=gr[iy[valid],ix[valid]]
        cc=cls[d]; dk=dark[d]
        tot1=int((cc==1).sum()); tot_d=int(dk.sum())
        row[pol]={'c1_frac':round(float((cc==1).mean()),3),'dark_in_c1':round(float(dk[cc==1].mean()),3) if tot1 else None,
                  'c1_share_of_dark':round(float((dk&(cc==1)).sum()/max(tot_d,1)),3),'dark_in_c2':round(float(dk[cc==2].mean()),3) if (cc==2).sum() else None}
    out['%02d'%(i+1)]=row
    print(i+1, row)
json.dump(out,open(G+'playback/game-ui/work/r50/world-fogpause/results/dark_class.json','w'),indent=1)
