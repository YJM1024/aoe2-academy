import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'playback/scene/scripts'))
from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
d=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); rc=d['references'][:18]; groups=d['groups']
x0,y0,x1,y1=340,100,1530,940
yy,xx=np.mgrid[y0:y1,x0:x1]
W=np.array([0.299,0.587,0.114],dtype=np.float32)
out={}
for i,r in enumerate(rc):
    g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    base=np.asarray(Image.open(ROOT/f'playback/game-ui/work/w1-r15-world-probe/shots/fogoff/fogoff-hd-{i+1:02d}.png').convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    Lr=ref@W; Lb=base@W
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    idx=ty*120+tx
    vv=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120)
    lo=vv&0x7fff; hi=(vv>>16)&0x7fff
    uc=np.zeros((120,120),np.int8); uc[(hi&0x1fe)!=0]=1; uc[(lo&0x1fe)!=0]=2
    pc=np.zeros((120,120),np.int8); pc[(hi&2)!=0]=1; pc[(lo&2)!=0]=2
    # per-tile median ratio (only pixels with base luma>25 to avoid dark textures)
    valid=ing&(Lb>25)
    badhud=np.zeros_like(valid)
    # exclude chat/minimap overlays not in ROI by construction
    ratio=np.where(valid, Lr/np.maximum(Lb,1), np.nan)
    ti=idx[ing]; rr=ratio[ing]; 
    n=len(ti); med=np.full(14400,np.nan); cnt=np.zeros(14400,int)
    order=np.argsort(ti,kind='stable'); ti_s=ti[order]; rr_s=rr[order]
    bounds=np.searchsorted(ti_s,np.arange(14401))
    for t in range(120):
        for x in range(120):
            a=bounds[t*120+x]; b=bounds[t*120+x+1]
            if b-a>=80:
                v2=rr_s[a:b]; v2=v2[~np.isnan(v2)]
                if len(v2)>=60: med[t*120+x]=np.median(v2); cnt[t*120+x]=len(v2)
    med=med.reshape(120,120)
    # restrict to ROI tiles (those with cnt>0) for stats
    roi=cnt.reshape(120,120)>0
    rec={}
    for pol,mask in [('union',uc),('p1',pc)]:
        for cl in [0,1,2]:
            m=(mask==cl)&roi&~np.isnan(med)
            vals=med[m]
            rec[f'{pol}_c{cl}']={'ntiles':int(m.sum()),'med':round(float(np.median(vals)),3) if len(vals) else None,
                'q25':round(float(np.percentile(vals,25)),3) if len(vals) else None,'q75':round(float(np.percentile(vals,75)),3) if len(vals) else None,
                'dimfrac':round(float((vals<0.85).mean()),3) if len(vals) else None}
    # how many tiles are dim (<.85) by union class
    dim=(med<0.85)&roi
    rec['dimtiles']=int(dim.sum()); rec['roi_tiles']=int((roi&~np.isnan(med)).sum())
    out[r['id']]=rec
    print(r['id'],'dimtiles',rec['dimtiles'],'/',rec['roi_tiles'], '| union c1:',rec['union_c1'], '| union c2:',rec['union_c2'], '| p1 c1:', rec['p1_c1'])
json.dump(out,open('analysis/dimmask.json','w'),indent=1)
