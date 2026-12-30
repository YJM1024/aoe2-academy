import json, sys
from pathlib import Path
import numpy as np
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
# dark tile sets from previous analysis: ref18: tiles in x95..119 y40..59 where ref dark; approximated by all P1 c0 tiles? compute from probe data saved? recompute quickly from ref image
from PIL import Image
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
def dark_tiles(rid, luma_thr=20, frac_thr=0.6):
    r=rc[int(rid)-1]; f=r['frame']; g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)
    x0,y0,x1,y1=340,100,1530,940
    L=ref[y0:y1,x0:x1]@np.array([0.299,0.587,0.114],dtype=np.float32)
    yy,xx=np.mgrid[y0:y1,x0:x1]
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    dark=(L<luma_thr)&ing
    tiles=np.bincount((ty[dark]*120+tx[dark]).astype(int),minlength=14400)
    tot=np.bincount((ty[ing]*120+tx[ing]).astype(int),minlength=14400)
    sel=(tiles>=np.maximum(1,frac_thr*tot))&(tot>50)
    return np.where(sel.reshape(120,120))
for rid,flo,fhi in [('09',6240,6310),('10',6250,6325),('18',7300,7415)]:
    ys,xs=dark_tiles(rid)
    print('== ref',rid,'dark tiles',len(ys))
    rows=[]
    for f in range(flo,fhi+1):
        v=np.asarray(scene.visibility_at(f),dtype=np.uint32).reshape(120,120); lo=v&0x7fff; hi=(v>>16)&0x7fff
        u0=((hi&0x1fe)==0); p0=((hi&2)==0)
        # IoU with dark tile set
        dk=np.zeros((120,120),bool); dk[ys,xs]=True
        iou_u=(u0&dk).sum()/max(1,(u0|dk).sum()); iou_p=(p0&dk).sum()/max(1,(p0|dk).sum())
        cov_u=(~u0[dk]).sum(); cov_p=(~p0[dk]).sum()
        rows.append((f,int(dk.sum()),int(cov_u),round(float(iou_u),3),int(cov_p),round(float(iou_p),3),int((~u0).sum()),int((~p0).sum())))
    # print change points
    prev=None
    for row in rows:
        key=row[2:4]+row[4:6]
        if key!=prev:
            print(row); prev=key
