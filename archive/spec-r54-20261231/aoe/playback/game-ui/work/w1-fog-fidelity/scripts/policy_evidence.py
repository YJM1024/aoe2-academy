#!/usr/bin/env python3
"""Per-frame evidence: which fog field (union of 8 players vs P1) explains the reference dark/dim areas.
Reference darkness is measured as ref/no-fog luma (R15 fogoff shots of the same capture pipeline), inside world ROI."""
import json, numpy as np, sys
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'playback/scene/scripts')); from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
specs=json.load(open(W/'scripts/specs18.json')); cam=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); refs=cam['references'][:18]
x0,y0,x1,y1=340,100,1530,940; yy,xx=np.mgrid[y0:y1,x0:x1]; lw=np.array([0.299,0.587,0.114],dtype=np.float32)
L=lambda p: (np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]@lw)
rows=[]
for i,(sp,rc) in enumerate(zip(specs,refs)):
    u,v,s=sp['u'],sp['v'],sp['s']; fr=sp['frame']
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
    vv=np.asarray(scene.visibility_at(fr),dtype=np.uint32).reshape(120,120)
    hi=(vv>>16)&0x1ff; lo=vv&0x1ff
    ue=ing&((hi&0x1fe)!=0)[ty2,tx2]; uv=ing&((lo&0x1fe)!=0)[ty2,tx2]
    p1e=ing&((hi&2)!=0)[ty2,tx2]; p1v=ing&((lo&2)!=0)[ty2,tx2]
    Ucls=np.where(~ing,-1,np.where(uv,2,np.where(ue,1,0))); Pcls=np.where(~ing,-1,np.where(p1v,2,np.where(p1e,1,0)))
    r=L(ROOT/'playback/reference'/rc['path']); f=L(ROOT/'playback/game-ui/work/w1-r15-world-probe/shots/fogoff'/f'fogoff-hd-{i+1:02d}.png')
    valid=(~ing==False)&(f>25); ratio=r/np.maximum(f,1e-3)
    dark=valid&(ratio<0.20); dim=valid&(ratio>=0.20)&(ratio<0.85); bright=valid&(ratio>=0.85)
    rec={}
    for nm,cls in [('U',Ucls),('P1',Pcls)]:
        c0=(cls==0); 
        tp=int((c0&dark).sum()); rec[nm]={'darkshare':100*float(c0.mean()),'recall':tp/max(1,int(dark.sum())),'prec':tp/max(1,int(c0.sum())),'ratio_c0':float(np.median(ratio[c0&valid])) if (c0&valid).sum() else float('nan'),
            'c1share':100*float((cls==1).mean()),'ratio_c1':float(np.median(ratio[(cls==1)&valid])) if ((cls==1)&valid).sum() else float('nan'),
            'c2share':100*float((cls==2).mean()),'ratio_c2':float(np.median(ratio[(cls==2)&valid])) if ((cls==2)&valid).sum() else float('nan')}
    rows.append((i+1,fr,rec,dark,valid))
print('ref fr | obs dark/dim/bright %ROI | union c0% (recall,prec,medratio) c1% medratio c2% medratio | P1 c0% (recall,prec,medratio) c1% medratio c2% medratio')
for i,fr,rec,dark,valid in rows:
    n=int(valid.sum()); d=100*dark.sum()/n; dm=100*((~dark)&valid&(valid)).sum()/n
    print(f"{i:2d} {fr:5d} | dark {d:5.1f} | U c0 {rec['U']['darkshare']:5.1f}% R{rec['U']['recall']:.2f} P{rec['U']['prec']:.2f} r{rec['U']['ratio_c0']:.2f} | c1 {rec['U']['c1share']:4.1f}% r{rec['U']['ratio_c1']:.2f} | c2 r{rec['U']['ratio_c2']:.2f} || P1 c0 {rec['P1']['darkshare']:5.1f}% R{rec['P1']['recall']:.2f} P{rec['P1']['prec']:.2f} r{rec['P1']['ratio_c0']:.2f} | c1 {rec['P1']['c1share']:4.1f}% r{rec['P1']['ratio_c1']:.2f} | c2 r{rec['P1']['ratio_c2']:.2f}")
json.dump([{'ref':i,'frame':fr,'U':rec['U'],'P1':rec['P1']} for i,fr,rec,_,_ in rows], open(W/'analysis/policy_evidence.json','w'), indent=1)
