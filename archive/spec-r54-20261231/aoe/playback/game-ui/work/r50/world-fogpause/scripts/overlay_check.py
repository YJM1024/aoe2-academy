#!/usr/bin/env python3
"""R50: overlay ref-dark pixels(red) + union/p1 class1(green) on reference frames to see whether 'not dimmed' is due to union visibility."""
import json, zlib, base64, numpy as np, os, sys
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
for i in [int(x)-1 for x in sys.argv[1:]]:
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    H,W=R.shape[:2]
    yy,xx=np.mgrid[0:H,0:W]
    uu=u+(xx-960)/(48*s); vv=v+(yy-540)/(48*s)
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    lr=(0.2126*R[...,0]+0.7152*R[...,1]+0.0722*R[...,2]); lc=(0.2126*C[...,0]+0.7152*C[...,1]+0.0722*C[...,2])
    dark=(lr/np.maximum(lc,1)<0.75)&valid
    ov=R.copy()
    gr=grid('union',i); cls=np.full((H,W),-1,dtype=np.int8); cls[valid]=gr[iy[valid],ix[valid]]
    ov[cls==1]=0.5*ov[cls==1]+np.array([0,255,0])*0.5
    ov[dark]=0.5*ov[dark]+np.array([255,0,0])*0.5
    Image.fromarray(ov.astype(np.uint8)).resize((960,540)).save(G+'playback/game-ui/work/r50/world-fogpause/results/mask_union_dark_%02d.png'%(i+1))
    ov2=R.copy(); gr=grid('p1',i); cls2=np.full((H,W),-1,dtype=np.int8); cls2[valid]=gr[iy[valid],ix[valid]]
    ov2[cls2==1]=0.5*ov2[cls2==1]+np.array([0,255,0])*0.5
    ov2[dark]=0.5*ov2[dark]+np.array([255,0,0])*0.5
    Image.fromarray(ov2.astype(np.uint8)).resize((960,540)).save(G+'playback/game-ui/work/r50/world-fogpause/results/mask_p1_dark_%02d.png'%(i+1))
    print('done',i+1)
