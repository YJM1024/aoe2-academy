#!/usr/bin/env python3
"""R50: under the 'union' policy, separate interior (eroded) class1 from boundary (anti-aliased) pixels and compare ref/cand ratio."""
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
    gr=grid('union',i)
    c1tile=(gr==1)
    # erode tile-level class1 (3x3) -> interior tiles
    er=c1tile.copy()
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            er &= np.roll(np.roll(c1tile,dy,0),dx,1)
    cls=np.full((H,W),-1,dtype=np.int8); cls[valid]=gr[iy[valid],ix[valid]]
    ints=np.zeros((H,W),bool); ints[valid]=er[iy[valid],ix[valid]]
    roi=(slice(100,940),slice(340,1530))
    lr=(0.2126*R[...,0]+0.7152*R[...,1]+0.0722*R[...,2])[roi]; lc=(0.2126*C[...,0]+0.7152*C[...,1]+0.0722*C[...,2])[roi]
    cc=cls[roi]; ii=ints[roi]
    c1=cc==1
    row={'c1_frac':round(float(c1.mean()),4),'interior_frac':round(float(ii.mean()),4)}
    if c1.sum()>200: row['c1_ratio']=round(float(lr[c1].mean()/lc[c1].mean()),3)
    if ii.sum()>200: row['interior_ratio']=round(float(lr[ii].mean()/lc[ii].mean()),3); row['interior_n']=int(ii.sum())
    bnd=c1&~ii
    if bnd.sum()>200: row['boundary_ratio']=round(float(lr[bnd].mean()/lc[bnd].mean()),3)
    out['%02d'%(i+1)]=row
    print('%02d'%(i+1), row)
json.dump(out,open(G+'playback/game-ui/work/r50/world-fogpause/results/union_interior.json','w'),indent=1)
