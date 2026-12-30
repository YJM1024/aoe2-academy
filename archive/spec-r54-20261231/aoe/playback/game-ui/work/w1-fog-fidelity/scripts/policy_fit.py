import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
rc=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
base_shots=ROOT/'playback/game-ui/work/w5-r16-ooggate/shots/live18-base'
def luma(arr): return arr[...,0]*0.299+arr[...,1]*0.587+arr[...,2]*0.114
def tile_map(r):
    s=r['group_scale'] if 'group_scale' in r else None
    # find u,v,s from groups (references carry camera only). use groups by camera
    g=rc_groups[r['camera']]
    u,v,s=g['u'],g['v'],g['s']
    yy,xx=np.mgrid[y0:y1,x0:x1]
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    return tx,ty
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))
rc_groups=d['groups']
rows=[]
for r,imgname in zip(rc, [None]*18):
    rid=r['id']; f=r['frame']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)
    base=np.asarray(Image.open(base_shots/f'base-hd-{rid}.png').convert('RGB'),dtype=np.float32)
    L=luma(ref)[y0:y1,x0:x1]; Lb=luma(base)[y0:y1,x0:x1]
    tx,ty=tile_map(r); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    g=np.asarray(scene.visibility_at(f),dtype=np.uint32).reshape(120,120)
    lo=g&0x7fff; hi=(g>>16)&0x7fff
    dark=(L<20)
    rec={'id':rid,'frame':f,'in_grid_roi':int(ing.sum()),'ref_dark_roi':int((dark&ing).sum()),'ref_dark_oog':int((dark&~ing).sum()),'base_luma_roi':float(Lb[ing].mean()),'ref_luma_roi':float(L[ing].mean())}
    for pol in ['union','p1','p2','p3','p4','p5','p6','p7','p8','p1or2','p1to4']:
        if pol=='union': m=0x1fe
        elif pol=='p1': m=2
        elif pol.startswith('p') and 'or' not in pol and 'to' not in pol: m=1<<int(pol[1:])
        elif pol=='p1or2': m=2|4
        elif pol=='p1to4': m=2|4|8|16
        vis=((lo&m)!=0)[ty[ing],tx[ing]]; exp=((hi&m)!=0)[ty[ing],tx[ing]]
        cls=np.where(vis,2,np.where(exp,1,0))
        rr=rec.setdefault('policies',{}).setdefault(pol,{})
        dk=dark[ing]
        rr['n0']=int((cls==0).sum()); rr['n1']=int((cls==1).sum()); rr['n2']=int((cls==2).sum())
        rr['dark_in_c0']=float(dk[cls==0].mean()) if (cls==0).any() else None
        rr['dark_in_c1']=float(dk[cls==1].mean()) if (cls==1).any() else None
        rr['dark_in_c2']=float(dk[cls==2].mean()) if (cls==2).any() else None
        pred=cls==0
        rr['recall_dark']=float((pred&dk).sum()/max(1,dk.sum()))
        rr['precision_dark']=float((pred&dk).sum()/max(1,pred.sum()))
        rr['iou_dark']=float((pred&dk).sum()/max(1,(pred|dk).sum()))
    rows.append(rec)
    print(rid, 'inGrid',rec['in_grid_roi'],'refdark',rec['ref_dark_roi'],'oogdark',rec['ref_dark_oog'], ' '.join(f"{p}:R{rec['policies'][p]['recall_dark']:.2f}/P{rec['policies'][p]['precision_dark']:.2f}" for p in ['union','p1','p2','p3','p4']))
json.dump(rows,open(ROOT/'playback/game-ui/work/w1-fog-fidelity/analysis/policy_fit.json','w'),indent=1)
