import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
x0,y0,x1,y1=340,100,1530,940
yy,xx=np.mgrid[y0:y1,x0:x1]; W=np.array([0.299,0.587,0.114],dtype=np.float32)
def masks(f):
    vv=np.asarray(scene.visibility_at(f),dtype=np.uint32).reshape(120,120); lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    uc=np.zeros((120,120),np.int8); uc[(hi&0x1fe)!=0]=1; uc[(lo&0x1fe)!=0]=2
    pc=np.zeros((120,120),np.int8); pc[(hi&2)!=0]=1; pc[(lo&2)!=0]=2
    return uc,pc
for rid in [1,4,9,10,11,14,17,18]:
    i=rid-1; r=rc[i]; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    Lr=ref@W; Lb=base@W
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    valid=ing&(Lb>25); ratio=np.where(valid, Lr/np.maximum(Lb,1), np.nan)
    idx=(ty*120+tx)[ing]; rr=ratio[ing]
    order=np.argsort(idx,kind='stable'); ti=idx[order]; rr_s=rr[order]; bounds=np.searchsorted(ti,np.arange(14401))
    med=np.full(14400,np.nan)
    for t in range(14400):
        a=bounds[t]; b=bounds[t+1]
        if b-a>=80:
            v2=rr_s[a:b]; v2=v2[~np.isnan(v2)]
            if len(v2)>=60: med[t]=np.median(v2)
    med=med.reshape(120,120); roi=~np.isnan(med)
    uc,pc=masks(r['frame'])
    dark=(med<0.25)&roi; dim=(med>=0.25)&(med<0.85)&roi
    print('=== ref',rid,'dark',int(dark.sum()),'dim',int(dim.sum()))
    best=[]
    for pol,mask in [('union',uc),('p1',pc)]:
        c0=(mask==0); c1=(mask==1)
        for dy in range(-2,3):
            row=[]
            for dx in range(-2,3):
                sh=np.zeros_like(c0)
                # reference tile (x,y) sees data tile (x+dx,y+dy)
                sx0=max(0,dx); sx1=min(120,120+dx); sy0=max(0,dy); sy1=min(120,120+dy)
                sh[0:sy1-sy0,0:sx1-sx0]=c0[sy0:sy1,sx0:sx1]; sh&=roi
                sh1=np.zeros_like(c1); sh1[0:sy1-sy0,0:sx1-sx0]=c1[sy0:sy1,sx0:sx1]; sh1&=roi
                tp=int((sh&dark).sum()); iou=tp/max(1,int((sh|dark).sum()))
                tp1=int((sh1&dim).sum()); iou1=tp1/max(1,int((sh1|dim).sum()))
                row.append(f"{iou:.2f}/{iou1:.2f}")
            print(' ',pol,'dy',f'{dy:+d}:',' '.join(row))
