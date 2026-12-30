#!/usr/bin/env python
"""Offline luma-space simulation of global transforms on baseline screenshots (no live).
Prints world-ROI SSIM delta vs baseline for blur / unsharp / contrast / gamma variants.
Simulation only: a real implementation also touches RGB channels and overlay order."""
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
    C8=np.asarray(Image.open(S/f'default-hd-{n}.png').convert('RGB'), dtype=np.float64)
    C=ms.rgb_to_luma(C8)
    frames.append((C,R,C8))
base=np.array([ms.mean_ssim_luma(R[y0:y1,x0:x1], C[y0:y1,x0:x1]) for C,R,_ in frames])
print('base %.6f'%base.mean(), flush=True)
def ev(name, fn):
    vals=[]
    for i,(C,R,C8) in enumerate(frames):
        C2=fn(C,i,C8)
        vals.append(ms.mean_ssim_luma(R[y0:y1,x0:x1], np.clip(C2,0,255)[y0:y1,x0:x1]))
    vals=np.array(vals); d=vals-base
    print(f'{name:24s} mean {vals.mean():.6f} delta {d.mean():+.6f}  pos {int((d>0).sum())}/18 min {d.min():+.6f}  f18 {d[17]:+.6f} f09 {d[8]:+.6f}', flush=True)
def pblur(C, r):
    im=Image.fromarray(np.clip(C,0,255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius=r)), dtype=np.float64)
for r in (0.3,0.5,0.7,1.0,1.3):
    ev(f'blur r={r}', lambda C,i,C8,r=r: pblur(C,r))
for amt in (0.15,0.3,0.5,0.8):
    ev(f'unsharp a={amt}', lambda C,i,C8,amt=amt: C + amt*(C-pblur(C,1.0)))
for k in (0.97,0.985,1.015,1.03):
    ev(f'contrast k={k}', lambda C,i,C8,k=k: (C-128)*k+128)
for g in (0.97,0.985,1.015,1.03):
    ev(f'gamma g={g}', lambda C,i,C8,g=g: np.power(np.clip(C,0,255)/255.0,g)*255)
