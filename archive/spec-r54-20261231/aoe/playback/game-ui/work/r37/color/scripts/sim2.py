# Diagnostic: invert the current grade on captured shots, then apply candidate chain variants.
import json, numpy as np
from PIL import Image
from pathlib import Path
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); SHOTS=ROOT/'playback/game-ui/work/r37/merge2/shots/cand'
S=ROOT/'verification/pixel-baseline'; import sys; sys.path.insert(0,str(S)); import measure_ssim as ms
refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
def L(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def clip(x): return np.clip(x,0,1)
def forward(c, perstep):
    luma=L(c)[...,None]
    x=0.99*(c-luma)+luma
    if perstep: x=clip(x)
    x=1.01*(x-0.5)+0.5
    if perstep: x=clip(x)
    x=x*0.95
    if perstep: x=clip(x)
    return clip(x)
def inverse(y):
    c3=y.copy()
    # pixels clipped at 1 or 0 with x=0.95 at c3: skip by approximating
    c2=c3/0.95
    x=(c2-0.5)/1.01+0.5
    lx=L(x)[...,None]
    c=(x-0.01*lx)/0.99
    return c
def fog(c, at_top, amt=0.0625):
    h=c.shape[0]; v=(np.arange(h)+0.5)/h
    f=(1-v) if at_top else v
    return c+f[:,None,None]*amt
def run(name, perstep=False, fogmode=None):
    SS=[];BB=[]
    for i,r in enumerate(refs):
        hid=f'hd-{i+1:02d}'
        A=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float64)/255
        Bm=np.asarray(Image.open(SHOTS/f'cand-{hid}.png').convert('RGB'),dtype=np.float64)/255
        ROI=Bm[100:940,340:1530]; a=A[100:940,340:1530]
        c=inverse(ROI)
        c=clip(c)
        if fogmode: c=clip(fog(c, fogmode=='top'))
        out=np.round(forward(c, perstep)*255)/255
        SS.append(float(ms.mean_ssim_luma(L(a)*255,L(out)*255))); BB.append(float((L(out)-L(a)).mean()*255))
    print(f'{name}: worldSSIM={np.mean(SS):.4f} bias={np.mean(BB):+.2f}  frames', ' '.join(f'{x:.3f}' for x in SS[:4]))
run('invert->forward (sanity, no perstep)', False, None)
run('perstep', True, None)
run('fog top', False, 'top')
run('fog bottom', False, 'bottom')
run('perstep+fog top', True, 'top')
run('perstep+fog bottom', True, 'bottom')
