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
out={}
def policy_masks(v,pol):
    lo=v&0x7fff; hi=(v>>16)&0x7fff
    if pol=='union': cvis=(lo&0x1fe)!=0; cexp=(hi&0x1fe)!=0
    else:
        k=int(pol[1:]); cvis=(lo&(1<<k))!=0; cexp=(hi&(1<<k))!=0
    cls=np.zeros((120,120),np.int8); cls[cexp]=1; cls[cvis]=2
    return cls
for i,r in enumerate(rc):
    g=groups[r['camera']]; u,v,s=g['u'],g['v'],g['s']
    ref=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]
    L=ref@np.array([0.299,0.587,0.114],dtype=np.float32)
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int)
    ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120)
    cls=policy_masks(np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120),'union')
    cm=np.full(tx.shape,-1,np.int8); cm[ing]=cls[ty[ing],tx[ing]]
    rec={}
    for name,m in [('union',cm>=0),('p1',None),('c0',cm==0),('c1',cm==1),('c2',cm==2),('oog',cm==-1)]:
        if m is None: continue
        if m.sum()==0: rec[name]={'n':0}; continue
        v_=L[m]; rec[name]={'n':int(m.sum()),'mean':round(float(v_.mean()),1),'med':round(float(np.median(v_)),1),'p10':round(float(np.percentile(v_,10)),1),'p90':round(float(np.percentile(v_,90)),1),'dark20':round(float((v_<20).mean()),3),'dark35':round(float((v_<35).mean()),3)}
    v1=np.asarray(scene.visibility_at(r['frame']),dtype=np.uint32).reshape(120,120)
    c1m=policy_masks(v1,'p1'); c1p=np.full(tx.shape,-1,np.int8); c1p[ing]=c1m[ty[ing],tx[ing]]
    for nm,mm in [('p1_c0',c1p==0),('p1_c1',c1p==1),('p1_c2',c1p==2)]:
        if mm.sum()>0:
            v_=L[mm]; rec[nm]={'n':int(mm.sum()),'mean':round(float(v_.mean()),1),'med':round(float(np.median(v_)),1),'dark20':round(float((v_<20).mean()),3)}
        else: rec[nm]={'n':0}
    out[r['id']]=rec
    print(r['id'], ' '.join(f"{k}:n={rec[k]['n']},med={rec[k].get('med','-')},mean={rec[k].get('mean','-')},d20={rec[k].get('dark20','-')}" for k in ['union','c0','c1','c2','oog','p1_c0','p1_c1','p1_c2']))
json.dump(out,open('analysis/class_luma.json','w'),indent=1)
