#!/usr/bin/env python3
"""R50-world-fogpause offline bound (NOT an implementation): apply the shader else-branch weight
   color = c * x * (w + y*(1-w)) with the union visibility policy (any low bit = visible, any high bit = explored)
   to the default candidate frames, and score with official measure_ssim.
   Purpose: test whether the p1-only grid (which drove R47's 0.698/0.986 split) or the multi-bit union grid
   is consistent with the reference across all 18 frames."""
import json, zlib, base64, sys, os
import numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
W=G+'playback/game-ui/work/r50/world-fogpause/'
sys.path.insert(0,G+'verification/pixel-baseline')
import measure_ssim as M
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=sorted([r for r in os.listdir(G+'playback/reference/game') if r[0].isdigit()])[:18]
def luma(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def grid(pol,i):
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol]['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    return a.reshape(120,120)
def cls_map(i,pol):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']; gr=grid(pol,i)
    yy,xx=np.mgrid[0:1080,0:1920]
    uu=u+(xx+0.5-960)/(48*s); vv=v+(yy+0.5-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    cls=np.full((1080,1920),0,dtype=np.uint8); cls[valid]=gr[iy[valid],ix[valid]]
    return cls
X0,Y0,X1,Y1=340,100,1530,940
L=R=None
res={}
for w in (0.5,):
    for pol in ('p1','union'):
        ww=[]; ff=[]
        for i in range(18):
            R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
            C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
            cls=cls_map(i,pol)
            x=np.where(cls>=1,1.0,0.0); y=np.where(cls==2,1.0,0.0)
            f=x*(w+y*(1-w))
            Cs=C*f[...,None]
            lr=luma(R); lc=luma(Cs)
            ws=M.mean_ssim_luma(lr[Y0:Y1,X0:X1],lc[Y0:Y1,X0:X1]); fs=M.mean_ssim_luma(lr,lc)
            ww.append(float(ws)); ff.append(float(fs))
        res[pol]={'w':w,'world_mean':round(float(np.mean(ww)),6),'full_mean':round(float(np.mean(ff)),6),'perframe_world':[round(v,6) for v in ww],'perframe_full':[round(v,6) for v in ff]}
        print('w=%.1f pol=%s world %.6f full %.6f'%(w,pol,res[pol]['world_mean'],res[pol]['full_mean']))
        print('  world perframe', [round(v,3) for v in ww])
json.dump(res,open(W+'results/sim_union_bound.json','w'),indent=1)
