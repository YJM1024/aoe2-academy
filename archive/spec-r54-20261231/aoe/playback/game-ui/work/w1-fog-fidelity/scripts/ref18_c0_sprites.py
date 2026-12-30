#!/usr/bin/env python3
"""Inside ref18's unexplored (P1 c0) ROI region: what stays bright? compare with the no-fog candidate."""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'playback/scene/scripts')); from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
cam=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))
rc=cam['references']; g=cam['groups'][rc[17]['camera']]; u,v,s=g['u'],g['v'],g['s']; frame=rc[17]['frame']
x0,y0,x1,y1=340,100,1530,940
yy,xx=np.mgrid[y0:y1,x0:x1]
U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
vv=np.asarray(scene.visibility_at(frame),dtype=np.uint32).reshape(120,120); hi=(vv>>16)&0x7fff; lo=vv&0x7fff
p1e=(hi&2)!=0; p1v=(lo&2)!=0
p1c0=ing & ~p1e[ty2,tx2]; p1c1=ing & p1e[ty2,tx2] & ~p1v[ty2,tx2]; p1c2=ing & p1v[ty2,tx2]
ld=lambda p: np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)
R=ld(ROOT/'playback/reference'/rc[17]['path'])[y0:y1,x0:x1]; F=ld(ROOT/'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-18.png')[y0:y1,x0:x1]
lw=np.array([0.299,0.587,0.114],dtype=np.float32)
r=R@lw; f=F@lw; ratio=r/np.maximum(f,1); valid=f>25
for nm,m in [('p1c0',p1c0),('p1c1',p1c1),('p1c2',p1c2)]:
    v=m&valid; q=np.percentile(ratio[v],[1,5,10,25,50,75,90,95,99])
    print(nm,'n',int(v.sum()),'ratio pct 1/5/10/25/50/75/90/95/99:',np.round(q,3), ' >0.5: %.1f%% >0.85: %.1f%% <0.15: %.1f%%'%(100*(ratio[v]>0.5).mean(),100*(ratio[v]>0.85).mean(),100*(ratio[v]<0.15).mean()))
# bright inside p1c0: where?
v=p1c0&valid; b=v&(ratio>0.5)
ys,xs=np.where(b); print('bright(>0.5) inside p1c0:',int(b.sum()),'bbox screen x',x0+xs.min(),x0+xs.max(),'y',y0+ys.min(),y0+ys.max())
# connected clusters (coarse): list bounding boxes via 100px grid bins
H,Wd=v.shape
for gy in range(0,H,120):
    print(' '.join('%5d'%int(b[gy:gy+120,gx:gx+100].sum()) for gx in range(0,Wd,100)))
# also: among these bright px, mean ref rgb / fogoff rgb
if b.sum():
    print('bright ref mean rgb',R[b].mean(axis=0).round(1),'fogoff mean rgb',F[b].mean(axis=0).round(1),'ratio mean',ratio[b].mean().round(3))
# compare to c1 & c2 bright fractions
for nm,m in [('p1c1',p1c1),('p1c2',p1c2)]:
    v=m&valid; print(nm,'bright>0.85 %.1f%%'%(100*(ratio[v]>0.85).mean()))
