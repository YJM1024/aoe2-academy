# Diagnostic simulation: isolate distance fog from per-step saturate (prioritisation only).
import json, numpy as np, sys
from PIL import Image
from pathlib import Path
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); SHOTS=ROOT/'playback/game-ui/work/r37/merge2/shots/cand'
sys.path.insert(0,str(ROOT/'verification/pixel-baseline'))
import measure_ssim as ms
refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
def L(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def sat(x): return np.clip(x,0,1)
def grade(c, perstep):
    luma=0.2126*c[...,0]+0.7152*c[...,1]+0.0722*c[...,2]
    x=0.99*(c-luma[...,None])+luma[...,None]
    if perstep: x=sat(x)
    x=1.01*(x-0.5)+0.5
    if perstep: x=sat(x)
    x=x*0.95
    x=sat(x)
    return x
def run(name, fn, gradefirst=False):
    S=[];B=[]
    for i,r in enumerate(refs):
        hid=f'hd-{i+1:02d}'
        A=np.asarray(Image.open(ROOT/'playback/reference'/r['path']).convert('RGB'),dtype=np.float64)/255
        Bm=np.asarray(Image.open(SHOTS/f'cand-{hid}.png').convert('RGB'),dtype=np.float64)/255
        C=Bm.copy()
        if gradefirst:
            # candidate already has grade applied by app (grade chain already inside its pixels); simulate only fog
            C[100:940,340:1530]=fn(C[100:940,340:1530])
        else:
            C[100:940,340:1530]=fn(C[100:940,340:1530])
        a=A[100:940,340:1530]; c=C[100:940,340:1530]
        S.append(float(ms.mean_ssim_luma(L(a)*255,L(c)*255))); B.append(float((L(c)-L(a)).mean()*255))
    print(f'{name}: worldSSIM={np.mean(S):.4f} bias={np.mean(B):+.2f} lumaMAE? frames', ' '.join(f'{x:.3f}' for x in S[:4]))
# NOTE: shots are already graded by the app; the fog must be applied BEFORE the grade, so we cannot
# re-grade shots. We therefore only approximate: (base) unchanged; (fog+) add then end-clamp only.
def fogadd(x, at_top=True):
    h=x.shape[0]; v=(np.arange(h)+0.5)/h
    f=(1-v) if at_top else v
    return np.clip(x + f[:,None,None]*0.0625, 0, 1)
run('base', lambda x:x)
run('fog top + clamp only', fogadd)
run('fog bottom + clamp only', lambda x: fogadd(x, False))
