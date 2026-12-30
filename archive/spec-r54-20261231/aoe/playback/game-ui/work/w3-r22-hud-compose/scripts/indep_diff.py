#!/usr/bin/env python3
# W3-R22 independent pixel diff over R19's already-captured shots (offline; no new browser/capture).
# HUD mask = R19 hud_score.py HUD_ROIS union: topbar, topleft_idleicons, topleft_log, bottomleft_controls,
# bottomcenter_panel, bottom_bar, playerlist_right, minimap. (world_roi excluded)
import numpy as np, hashlib
from PIL import Image
W='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w3-r19-hud/shots'
def load(p): return np.asarray(Image.open(p).convert('RGB'),dtype=np.int16)
ROIS=[('topbar',0,0,1920,48),('topleft_idleicons',0,48,360,122),('topleft_log',0,150,336,560),('bottomleft_controls',0,884,256,1080),('bottomcenter_panel',256,884,900,1080),('bottom_bar',900,1034,1500,1080),('playerlist_right',1560,684,1916,892),('minimap',1500,894,1920,1080)]
mask=np.zeros((1080,1920),bool)
for n,x0,y0,x1,y1 in ROIS: mask[y0:y1,x0:x1]=True
def cmp(A,B,label):
    d=np.abs(A-B).max(axis=2); ys,xs=np.nonzero(d>0)
    out=int((~mask[ys,xs]).sum()) if len(xs) else 0
    wr=int(((xs>=340)&(xs<1530)&(ys>=100)&(ys<940)).sum()) if len(xs) else 0
    print(f'{label}: changed={len(xs)} bbox={None if not len(xs) else [int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]} outside_HUDmask={out} in_world_roi_box={wr}')
print('== base vs r19off (byte identity):', all(hashlib.sha256(open(f'{W}/base/base-hd-{i:02d}.png','rb').read()).hexdigest()==hashlib.sha256(open(f'{W}/r19off/r19off-hd-{i:02d}.png','rb').read()).hexdigest() for i in range(1,19)))
print('== r19c vs base (old-base; 16-18 world drifted, not comparable absolutely)')
for i in range(1,19):
    A=load(f'{W}/base/base-hd-{i:02d}.png'); B=load(f'{W}/r19c/r19c-hd-{i:02d}.png'); d=np.abs(A-B).max(axis=2); ys,xs=np.nonzero(d>0)
    top=int((ys<48).sum()); bl=int(((ys>=884)&(xs<256)).sum()); bc=int(((ys>=884)&(xs>=256)&(xs<900)).sum()); out=int((~mask[ys,xs]).sum())
    print(f'hd-{i:02d}: changed={len(xs)} bbox={[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]} outside_HUDmask={out} topbar={top} bottomleft={bl} bottomcenter={bc}')
print('== r19c vs same-environment pristine controls (15-18)')
for f,c in [('hd-15','p15'),('hd-16','p16'),('hd-17','pctrl'),('hd-18','pctrl')]:
    cmp(load(f'{W}/r19c/r19c-{f}.png'),load(f'{W}/{c}/{c}-{f}.png'),f'{f} r19c vs {c}')
print('== single-part shots vs base (r19b-era shots; frame01 and range over 18)')
for tag in ['r19idle','r19rt','r19btntop','r19btnbot','r19all']:
    cnts=[]; box=[10**9,10**9,0,0]
    for i in range(1,19):
        A=load(f'{W}/base/base-hd-{i:02d}.png'); B=load(f'{W}/{tag}/{tag}-hd-{i:02d}.png'); ys,xs=np.nonzero(np.abs(A-B).max(axis=2)>0)
        cnts.append(len(xs)); box=[min(box[0],int(xs.min())),min(box[1],int(ys.min())),max(box[2],int(xs.max())+1),max(box[3],int(ys.max())+1)]
    print(f'{tag}: changed {min(cnts)}..{max(cnts)} union_bbox={box}')
