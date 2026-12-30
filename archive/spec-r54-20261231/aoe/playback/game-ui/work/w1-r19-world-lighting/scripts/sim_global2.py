#!/usr/bin/env python
"""Offline luma-space simulation 2: screen/additive/gamma/blur combos on baseline screenshots."""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
W = Path(__file__).resolve().parents[1]; ROOT = W.parents[3]
sys.path.insert(0, str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM = json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
S = ROOT/'playback/game-ui/work/w5-r14-hudnext/shots/live18'
x0,y0,x1,y1 = 340,100,1530,940
frames=[]
for i in range(18):
    n=f'{i+1:02d}'
    R=ms.rgb_to_luma(ms.load_rgb_1920x1080(str(ROOT/'playback/reference'/CAM[i]['path'])))
    C=ms.rgb_to_luma(ms.load_rgb_1920x1080(str(S/f'default-hd-{n}.png')))
    frames.append((C,R))
base=np.array([ms.mean_ssim_luma(R[y0:y1,x0:x1], C[y0:y1,x0:x1]) for C,R in frames])
print('base %.6f'%base.mean(), flush=True)
def ev(name, fn):
    vals=np.array([ms.mean_ssim_luma(R[y0:y1,x0:x1], np.clip(fn(C),0,255)[y0:y1,x0:x1]) for C,R in frames])
    d=vals-base
    print(f'{name:28s} mean {vals.mean():.6f} delta {d.mean():+.6f}  pos {int((d>0).sum())}/18 min {d.min():+.6f}  f18 {d[17]:+.6f} f09 {d[8]:+.6f}', flush=True)
def pblur(C,r):
    return np.asarray(Image.fromarray(np.clip(C,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius=r)),dtype=np.float64)
for s in (.02,.03,.04,.05,.06,.08): ev(f'screen s={s}', lambda C,s=s: C+s*(255-C))
for a in (2,4,6,8): ev(f'add a={a}', lambda C,a=a: C+a)
for g in (.95,.96,.97,.98): ev(f'gamma g={g}', lambda C,g=g: np.power(np.clip(C,0,255)/255.0,g)*255)
ev('gamma .97 + blur .3', lambda C: 0.6*pblur(np.power(C/255.0,.97)*255,.3)+0.4*pblur(np.power(C/255.0,.97)*255,.3))
for r in (.25,.35,.45): ev(f'blur r={r}', lambda C,r=r: pblur(C,r))
for s in (.02,.03,.04): ev(f'screen {s} + blur .3', lambda C,s=s: pblur(C+s*(255-C),.3))
