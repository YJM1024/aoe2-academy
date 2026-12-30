# Diagnostic simulation only (prioritisation): evaluate spec-derived candidates on the 18 merge2 shots.
import json, numpy as np, sys
from PIL import Image
from pathlib import Path
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); SHOTS=ROOT/'playback/game-ui/work/r37/merge2/shots/cand'
sys.path.insert(0,str(ROOT/'verification/pixel-baseline'))
import measure_ssim as ms
refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
ROI=(340,100,1530,940)
def L(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def ssim(a,b): return float(ms.mean_ssim_luma(L(a),L(b)))
def sat(x): return np.clip(x,0,1)
def grade(c, perstep):
    luma=0.2126*c[...,0]+0.7152*c[...,1]+0.0722*c[...,2]
    x=0.99*(c-luma[...,None])+luma[...,None]
    if perstep: x=sat(x)
    x=1.01*(x-0.5)+0.5
    if perstep: x=sat(x)
    x=x*0.95
    if perstep: x=sat(x)
    if not perstep: x=sat(x)
    return x
def run(name, fn):
    S=[];M=[];BIAS=[]
    for i,r in enumerate(refs):
        hid=f'hd-{i+1:02d}'
        A=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float64)/255
        B=np.asarray(Image.open(SHOTS/f'cand-{hid}.png').convert('RGB'),dtype=np.float64)/255
        C=B.copy(); C[100:940,340:1530]=fn(B[100:940,340:1530])
        a=A[100:940,340:1530]; c=C[100:940,340:1530]
        S.append(ssim(a*255,c*255)); M.append(float(np.abs(L(c)-L(a)).mean()*255)); BIAS.append(float((L(c)-L(a)).mean()*255))
    print(f'{name}: wSSIM={np.mean(S):.4f} MAE={np.mean(M):.2f} bias(ours-ref)={np.mean(BIAS):+.2f} per-frame', ' '.join(f'{x:.3f}' for x in S[:6]))
    return float(np.mean(S))
base=run('baseline', lambda x:x)
run('perstep_sat', lambda x: grade(x,True))
run('perstep_sat_ROUND', lambda x: np.round(grade(x,True)*255)/255)
for vflip in (False,True):
    def df(x, vflip=vflip):
        h,w,_=x.shape
        v=(np.arange(h)/h)[:,None,None]  # top row v=0
        if vflip: v=1-v
        x2=x+(1-v)*0.0625
        return grade(np.clip(x2,0,1),True)
    run(('distfog_bottom' if vflip else 'distfog_top'), df)
