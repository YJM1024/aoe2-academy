#!/usr/bin/env python3
"""Quantify the 3 asked items: visible/edge softness, explored-not-visible mask fit/tone, unexplored+OOG handling."""
import json, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
import sys; sys.path.insert(0,str(ROOT/'playback/scene/scripts')); from scene_reader import SceneLight
scene=SceneLight(str(ROOT/'playback/scene/samples/short-extra-fast'))
specs=json.load(open(W/'scripts/specs18.json')); cam=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json')); refs=cam['references'][:18]
x0,y0,x1,y1=340,100,1530,940; yy,xx=np.mgrid[y0:y1,x0:x1]; lw=np.array([0.299,0.587,0.114],dtype=np.float32)
L=lambda p: (np.asarray(Image.open(p).convert('RGB'),dtype=np.float32)[y0:y1,x0:x1]@lw)
print('ref fr | dark% dim% bright% | dim: Uc1 cover rec prec IoU | bright vs Uc2 rec/prec/IoU | OOG: n, ref/fogoff med | c1 medratio | c0 medratio(U)')
out=[]
for i,(sp,rc) in enumerate(zip(specs,refs)):
    u,v,s=sp['u'],sp['v'],sp['s']; fr=sp['frame']
    U=(xx+0.5-960)/(48*s)+u; V=(yy+0.5-540)/(48*s)+v
    tx=np.floor(U/2-V).astype(int); ty=np.floor(U/2+V).astype(int); ing=(tx>=0)&(tx<120)&(ty>=0)&(ty<120); tx2=np.clip(tx,0,119); ty2=np.clip(ty,0,119)
    vv=np.asarray(scene.visibility_at(fr),dtype=np.uint32).reshape(120,120); hi=(vv>>16)&0x1ff; lo=vv&0x1ff
    Ucls=np.where(~ing,-1,np.where((lo&0x1fe)[ty2,tx2]!=0,2,np.where((hi&0x1fe)[ty2,tx2]!=0,1,0)))
    r=L(ROOT/'playback/reference'/rc['path']); f=L(ROOT/'playback/game-ui/work/w1-r15-world-probe/shots/fogoff'/f'fogoff-hd-{i+1:02d}.png')
    valid=ing&(f>25); ratio=r/np.maximum(f,1e-3)
    dark=valid&(ratio<.20); dim=valid&(ratio>=.20)&(ratio<.85); bright=valid&(ratio>=.85)
    c1=(Ucls==1); c2=(Ucls==2); oog=(~ing)
    tp=int((c1&dim).sum()); rec=tp/max(1,int(dim.sum())); prec=tp/max(1,int(c1.sum())); iou=tp/max(1,int((c1|dim).sum()))
    tp2=int((c2&bright).sum()); rec2=tp2/max(1,int(bright.sum())); prec2=tp2/max(1,int(c2.sum())); iou2=tp2/max(1,int((c2|bright).sum()))
    on=int(oog.sum()); oogmed=float(np.median(ratio[oog])) if on else float('nan')
    c1m=float(np.median(ratio[c1&valid])) if (c1&valid).sum() else float('nan')
    c0=(Ucls==0); c0m=float(np.median(ratio[c0&valid])) if (c0&valid).sum() else float('nan')
    n=int(valid.sum())
    row=dict(ref=i+1,frame=fr,dark=100*dark.sum()/n,dim=100*dim.sum()/n,bright=100*bright.sum()/n,c1_rec=rec,c1_prec=prec,c1_iou=iou,c2_rec=rec2,c2_prec=prec2,c2_iou=iou2,oog_n=on,oog_ratio=oogmed,c1_ratio=c1m,c0_ratio=c0m)
    out.append(row)
    print(f"{i+1:2d} {fr:5d} | {row['dark']:5.1f} {row['dim']:5.1f} {row['bright']:5.1f} | {rec:.2f} {prec:.2f} {iou:.2f} | {rec2:.2f} {prec2:.2f} {iou2:.2f} | {on:6d} {oogmed:5.2f} | {c1m:.2f} | {c0m:.2f}")
json.dump(out,open(W/'analysis/region_fit.json','w'),indent=1)
