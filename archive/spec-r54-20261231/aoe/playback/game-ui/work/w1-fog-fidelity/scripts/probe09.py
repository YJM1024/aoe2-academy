import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
print('groups',groups.keys())
for g in groups: print(g, {k:groups[g][k] for k in ('u','v','s')})
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
x0,y0,x1,y1=340,100,1530,940
for rid in ['09','18']:
    r=rc[int(rid)-1]; f=r['frame']; g=groups[r['camera']]
    u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)
    L=ref[y0:y1,x0:x1,0]*0.299+ref[y0:y1,x0:x1,1]*0.587+ref[y0:y1,x0:x1,2]*0.114
    yy,xx=np.mgrid[y0:y1,x0:x1]
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    vis=np.asarray(scene.visibility_at(f),dtype=np.uint32).reshape(120,120); lo=vis&0x7fff; hi=(vis>>16)&0x7fff
    def cls(m):
        vv=((lo&m)!=0); ee=((hi&m)!=0); return np.where(vv,2,np.where(ee,1,0))
    dark=L<20
    print('== ref',rid,'frame',f,'camera',r['camera'],'u,v,s',u,v,s,'in-grid px',ing.sum())
    for name,m in [('union',0x1fe),('p1',2),('p2',4),('p3',8),('p4',16)]:
        c=cls(m)[np.clip(ty[ing],0,119),np.clip(tx[ing],0,119)]; dk=dark[ing]
        print(name,'px n0/n1/n2',[(c==k).sum() for k in (0,1,2)],'darkfrac c0/c1/c2',[round(float(dk[c==k].mean()),3) if (c==k).any() else None for k in (0,1,2)],'medL c0,c1,c2',[round(float(np.median(L[ing][c==k])),1) if (c==k).any() else None for k in (0,1,2)])
    # tile-level dark fraction & masks for tiles in ROI
    tiles=(ty[ing]*120+tx[ing]).astype(int)
    uni=cls(0x1fe); p1=cls(2)
    # bounding boxes of union class0 and p1 class0 tiles within ROI
    for name,c in [('union',uni),('p1',p1)]:
        sel=(c[np.clip(ty,0,119),np.clip(tx,0,119)]==0)&ing
        if sel.any():
            print(name,'c0 bbox x',tx[sel].min(),tx[sel].max(),'y',ty[sel].min(),ty[sel].max())
    # tiles where dark fraction>0.5 across ROI
    darktiles={}
    for t,lv in zip(tiles,dark[ing].astype(np.uint8)):
        a=darktiles.setdefault(int(t),[0,0]); a[0]+=int(lv); a[1]+=1
    bad=[(t,a[0]/a[1],a[1]) for t,a in darktiles.items() if a[0]/a[1]>0.6]
    print('dark tiles >0.6:',len(bad))
    for t,fr,n in sorted(bad)[:60]:
        y,x=divmod(t,120); print(f'  tile({x},{y}) darkfrac {fr:.2f} n={n} union={uni[y,x]} p1={p1[y,x]} p2={cls(4)[y,x]} p3={cls(8)[y,x]}')
    # all-player per-tile: which players have explored=0 for dark tiles
    for k in range(1,9):
        c=cls(1<<k); arr=np.array([c[divmod(t,120)] for t,_,_ in bad]) if bad else np.array([])
        print(' player',k,'class0 among dark tiles:',int((arr==0).sum()),'/',len(bad))
