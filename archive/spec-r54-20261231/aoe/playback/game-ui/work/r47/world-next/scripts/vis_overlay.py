#!/usr/bin/env python3
# R47-world-next: 将可见度网格 (policy=p1, 默认) 投影到参考帧与候选帧上：验证「已探索/可见」区域与参考变暗是否对齐。
import json, zlib, base64, numpy as np
from PIL import Image
G='/Users/yangjunmin/dsh-workspaces/aoe/'
g=json.load(open(G+'playback/game-ui/work/w1-visibility/visibility_grids.json'))
specs=json.load(open(G+'playback/game-ui/work/r46/world-gap/scripts/specs18.json'))
refs=['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
OUT=G+'playback/game-ui/work/r47/world-next/'
def grid(pol,i):
    pk=np.frombuffer(zlib.decompress(base64.b64decode(g['policies'][pol]['%02d'%(i+1)])),dtype=np.uint8)
    a=np.zeros(14400,dtype=np.uint8)
    for j in range(14400): a[j]=(int(pk[j>>2])>>((j&3)*2))&3
    return a.reshape(120,120)
def overlay(i,pol='p1'):
    sp=specs[i]; u,v,s=sp['u'],sp['v'],sp['s']
    gr=grid(pol,i)
    R=np.asarray(Image.open(G+'playback/reference/game/'+refs[i]).convert('RGB'),dtype=np.float64)
    C=np.asarray(Image.open(G+'playback/game-ui/work/r45/ab/shots/cand/cand-hd-%02d.png'%(i+1)).convert('RGB'),dtype=np.float64)
    H,W=R.shape[:2]
    # inverse: screen -> world -> tile cell. screen x = 960+(uu-u)*48*s ; y=540+(vv-v)*48*s
    yy,xx=np.mgrid[0:H,0:W]
    uu=u+(xx-960)/(48*s); vv=v+(yy-540)/(48*s)
    # u=tx+ty ; v=(ty-tx)/2  => ty=(u+2v)/2, tx=(u-2v)/2
    ty=(uu+2*vv)/2; tx=(uu-2*vv)/2
    ix=np.floor(tx).astype(int); iy=np.floor(ty).astype(int)
    valid=(ix>=0)&(ix<120)&(iy>=0)&(iy<120)
    cls=np.full((H,W),-1,dtype=np.int8)
    cls[valid]=gr[iy[valid],ix[valid]]
    ov=R.copy()
    col={0:np.array([255,0,0]),1:np.array([0,255,0]),2:np.array([0,0,255])}
    for k in (0,1,2):
        m=(cls==k)
        ov[m]=0.55*ov[m]+0.45*col[k]
    Image.fromarray(ov.astype(np.uint8)).resize((960,540)).save(OUT+f'shots/vis_overlay_hd{i+1:02d}_{pol}.png')
    # stats inside world ROI
    roi=(slice(100,940),slice(340,1530))
    lr=(0.2126*R[...,0]+0.7152*R[...,1]+0.0722*R[...,2])[roi]; lc=(0.2126*C[...,0]+0.7152*C[...,1]+0.0722*C[...,2])[roi]
    cc=cls[roi]
    out={}
    for k in (0,1,2):
        m=cc==k
        if m.sum()>200: out[str(k)]={'n':int(m.sum()),'ref':round(float(lr[m].mean()),1),'cand':round(float(lc[m].mean()),1),'ratio':round(float(lr[m].mean()/lc[m].mean()),3)}
    return out
res={}
for i in range(18):
    res['%02d'%(i+1)]=overlay(i)
    print(i+1,res['%02d'%(i+1)])
json.dump(res,open(OUT+'results/vis_overlay_stats.json','w'),indent=1)
