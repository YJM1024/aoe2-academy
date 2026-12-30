import json, numpy as np, sys
from PIL import Image
sys.path.insert(0,'scripts')
from sim_fogp2 import load, cls_of, hasoog, grid, DIM, DARK, score, specs
lut=json.load(open('analysis/wtone_lut.json'))
LUT=np.stack([np.array(lut[k],dtype=np.uint8) for k in 'RGB'],axis=1)
def apply_lut(rgb):
    out=np.empty(rgb.shape,np.uint8)
    idx=rgb.astype(np.uint8)
    for c in range(3): out[...,c]=LUT[idx[...,c],c]
    guard=(rgb.max(axis=2)<=10); out[guard]=idx[guard]
    return out.astype(np.float64)
def applyfog(img,cls):
    out=img.copy(); out[cls==0]*=DARK; out[cls==1]*=DIM; return out
res={k:[] for k in ['base','wtone','team1','p1','wtone+team1','wtone+p1','team1_then_wtone','wtone+team1+blur03','wtone+team1+blur05','wtone+team1+contrast097']}
import cv2
for i,sp in enumerate(specs):
    ref,cand=load(i)
    sh=48*sp['s'] if hasoog(sp) else 0
    cu=cls_of(sp,'union',sh); c1=cls_of(sp,'team1',sh); cp=cls_of(sp,'p1',sh)
    wt=apply_lut(cand)
    res['base'].append(score(cand,ref))
    res['wtone'].append(score(wt,ref))
    f_team=applyfog(cand,c1); f_p1=applyfog(cand,cp)
    res['team1'].append(score(f_team,ref)); res['p1'].append(score(f_p1,ref))
    res['wtone+team1'].append(score(applyfog(wt,c1),ref))
    res['wtone+p1'].append(score(applyfog(wt,cp),ref))
    res['team1_then_wtone'].append(score(apply_lut(np.round(f_team).clip(0,255)),ref))
    for sig in (0.3,0.5):
        b=cv2.GaussianBlur(applyfog(wt,c1),(0,0),sig)
        res[f'wtone+team1+blur{sig*10:02.0f}'].append(score(b,ref))
    c=applyfog(wt,c1); m=c.mean(axis=(0,1),keepdims=True)
    res['wtone+team1+contrast097'].append(score(np.clip((c-m)*0.97+m,0,255),ref))
for k,v in res.items(): print(f'{k:32s}', round(float(np.mean(v)),6), ' hd18', round(v[-1],4))
json.dump({k:[round(float(x),6) for x in v] for k,v in res.items()},open('analysis/sim_combo2.json','w'),indent=1)
