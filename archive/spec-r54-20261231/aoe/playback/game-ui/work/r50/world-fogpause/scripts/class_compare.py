#!/usr/bin/env python3
"""R50-world-fogpause: compare ref/cand luma ratio by visibility class under policy p1 vs union."""
import json, zlib, base64, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
import os
refs=sorted(os.listdir(G+'playback/reference/game'))
refs=[r for r in refs if r[0].isdigit()][:18]
def grid(pol,i):
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol]['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    return a.reshape(120,120)
def stats(i,pol):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']
    gr=grid(pol,i)
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    H,W=R.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]
    uu=u+(xx-960)/(48*s); vv=v+(yy-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    cls=np.full((H,W),-1,dtype=np.int8); cls[valid]=gr[iy[valid],ix[valid]]
    roi=(slice(100,940),slice(340,1530))
    lr=(0.2126*R[...,0]+0.7152*R[...,1]+0.0722*R[...,2])[roi]; lc=(0.2126*C[...,0]+0.7152*C[...,1]+0.0722*C[...,2])[roi]
    cc=cls[roi]; out={}
    for k in (0,1,2):
        m=cc==k
        if m.sum()>200: out[str(k)]={'n':int(m.sum()),'frac':round(float(m.mean()),3),'ref':round(float(lr[m].mean()),1),'cand':round(float(lc[m].mean()),1),'ratio':round(float(lr[m].mean()/lc[m].mean()),3)}
    return out
res={}
for pol in ('p1','union'):
    res[pol]={}
    for i in range(18):
        res[pol]['%02d'%(i+1)]=stats(i,pol)
json.dump(res,open(G+'playback/game-ui/work/r50/world-fogpause/results/class_compare.json','w'),indent=1)
for pol in ('p1','union'):
    print('==',pol)
    for i in range(18):
        r=res[pol]['%02d'%(i+1)]
        print(i+1, ' '.join(f"c{k}:frac={v['frac']:.3f} ratio={v['ratio']:.3f}" for k,v in r.items()))
