#!/usr/bin/env python3
# R47-world-next: 每帧参考比候选显著更暗(ratio<0.75)的像素占 world ROI 比例，并按 p1/union 可见度类别分层，
# 检验「暗区=已探索未可见」在 1-8 与 9-17 是否都成立。
import json, zlib, base64, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
import os
refdir=G+'playback/reference/game/'
refs=sorted([x for x in os.listdir(refdir) if x.startswith(tuple('%02d'%i for i in range(1,19))) and x.endswith('.png')])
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
X0,Y0,X1,Y1=340,100,1530,940
for i in range(18):
    R=luma(np.asarray(Image.open(refdir+refs[i]).convert('RGB'),dtype=np.float64))
    C=luma(np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64))
    ratio=R/C
    roi=(slice(Y0,Y1),slice(X0,X1))
    dark=ratio[roi]<0.75
    c1=cmap('p1',i)[roi]
    row=['f%02d dark=%.1f%%'%(i+1,100*dark.mean())]
    for k in (0,1,2):
        m=c1==k
        row.append('c%d:share %.1f%% dark %.0f%%'%(k,100*m.mean(),100*(dark&m).sum()/max(m.sum(),1)))
    print(' | '.join(row))
