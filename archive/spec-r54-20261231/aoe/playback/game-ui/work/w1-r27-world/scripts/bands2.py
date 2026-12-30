#!/usr/bin/env python3
"""R27: brightness band stats + local contrast + selection-blue probe (base vs R26 css vs ref)."""
import json, sys, os
import numpy as np
from PIL import Image
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, ROOT+'/verification/pixel-baseline')
import measure_ssim as M
cams=json.load(open(ROOT+'/playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
X0,Y0,X1,Y1=340,100,1530,940
def load(p): return np.array(Image.open(p).convert('RGB'), dtype=np.float64)[Y0:Y1,X0:X1]
def stats(R,C):
    yr=M.rgb_to_luma(R); yc=M.rgb_to_luma(C)
    out={}
    for name,sel in [('all',np.ones(yr.shape,bool)),('bright140-200',(yr>=140)&(yr<200)),('mid80-140',(yr>=80)&(yr<140)),('dim30-80',(yr>=30)&(yr<80)),('dark<30',yr<30)]:
        a=yr[sel]; b=yc[sel]
        if a.size<50: out[name]=None; continue
        # local std via 5x5-ish highpass: std of (y - box mean)
        out[name]=dict(n=int(a.size), ref_mean=float(a.mean()), cand_mean=float(b.mean()), bias=float((b-a).mean()),
                       ref_std=float(a.std()), cand_std=float(b.std()), std_ratio=float(b.std()/a.std()),
                       mae=float(np.abs(b-a).mean()))
    # colour: saturation (max-min)/max
    def sat(X):
        mx=X.max(-1); mn=X.min(-1); return np.where(mx>0,(mx-mn)/np.maximum(mx,1),0)
    sr=sat(R); sc=sat(C)
    out['sat']=dict(ref=float(sr.mean()),cand=float(sc.mean()))
    out['rgb_mean_ref']=[float(v) for v in R.reshape(-1,3).mean(0)]
    out['rgb_mean_cand']=[float(v) for v in C.reshape(-1,3).mean(0)]
    # selection-blue: pixels where B is much bigger than R (and B>90) — typical AoE selection blue
    def blue(X):
        return ((X[...,2]>110)&(X[...,2]-X[...,0]>50)&(X[...,2]-X[...,1]>30))
    br=blue(R); bc=blue(C)
    out['blue']=dict(ref_px=int(br.sum()), cand_px=int(bc.sum()), both=int((br&bc).sum()))
    return out
res={}
for i,c in enumerate(cams,1):
    R=load(ROOT+'/playback/reference/'+c['path'])
    Cb=load(ROOT+'/playback/game-ui/work/w5-r26-promotion-gate/shots/new/new-hd-%02d.png'%i)
    Cc=load(ROOT+'/playback/game-ui/work/w1-r26-world-tone/shots/css/css-hd-%02d.png'%i)
    res[i]=dict(base=stats(R,Cb), css=stats(R,Cc))
def avg(k):
    d=res[1]['base'][k]
    return {kk: float(np.mean([res[i]['base'][k][kk] for i in range(1,19)])) for kk in d}
for k in ['all','bright140-200','mid80-140','dim30-80','dark<30']:
    print(k, json.dumps(avg(k)))
print('sat base', np.mean([res[i]['base']['sat']['cand'] for i in res]), 'ref', np.mean([res[i]['base']['sat']['ref'] for i in res]), 'css', np.mean([res[i]['css']['sat']['cand'] for i in res]))
print('blue ref', sum(res[i]['base']['blue']['ref_px'] for i in res), 'base cand', sum(res[i]['base']['blue']['cand_px'] for i in res), 'both', sum(res[i]['base']['blue']['both'] for i in res), 'css cand', sum(res[i]['css']['blue']['cand_px'] for i in res))
for i in range(1,19):
    b=res[i]['base']; print(f"hd-{i:02d} refblue {b['blue']['ref_px']:6d} candblue {b['blue']['cand_px']:6d} both {b['blue']['both']:6d} | bright bias {b['bright140-200']['bias']:+.1f} stdratio {b['bright140-200']['std_ratio']:.3f} | all stdratio {b['all']['std_ratio']:.3f}")
json.dump(res, open(ROOT+'/playback/game-ui/work/w1-r27-world/analysis/bands2.json','w'), indent=1)
