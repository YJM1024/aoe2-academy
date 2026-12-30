#!/usr/bin/env python
"""Per-class / per-frame residual breakdown of baseline vs reference (world ROI).
Usage: python scripts/breakdown.py <patch-prefix> <shotdir-prefix>
Default: baseline shots from w5-r14-hudnext/live18 `default-hd-{n}.png`."""
import sys, json, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parents[1]; ROOT = W.parents[3]
sys.path.insert(0, str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
sys.path.insert(0, str(W/'scripts')); import fogmask as fm
CAM = json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
ROI = (340,100,1530,940); x0,y0,x1,y1 = ROI
shotdir = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'playback/game-ui/work/w5-r14-hudnext/shots/live18'
pat = sys.argv[2] if len(sys.argv)>2 else 'default-hd-{n}.png'
specs = json.load(open(W/'scripts/specs18.json'))
def ld(p): return ms.load_rgb_1920x1080(str(p))
rows = []
for i in range(1,19):
    n=f'{i:02d}'; sp=specs[i-1]
    R=ld(ROOT/'playback/reference'/CAM[i-1]['path']); C=ld(shotdir/pat.format(n=n))
    Rl=ms.rgb_to_luma(R); Cl=ms.rgb_to_luma(C)
    sm=ms.ssim_map_luma(Rl[y0:y1,x0:x1],Cl[y0:y1,x0:x1])
    cl=fm.masks(sp)[y0:y1,x0:x1]
    d=np.abs(Rl[y0:y1,x0:x1]-Cl[y0:y1,x0:x1])
    # loss / area contributions by class
    loss=1-sm
    row={'i':i,'world':float(sm.mean())}
    for k in (-1,0,1,2):
        m=cl==k; a=float(m.mean())
        row[f'area{k}']=a
        row[f'ssim{k}']=float(sm[m].mean()) if m.any() else None
        row[f'lossShare{k}']=float(loss[m].sum()/loss.sum()) if m.any() else 0
        row[f'mae{k}']=float(d[m].mean()) if m.any() else None
    # per channel bias over ROI
    for ch,name in enumerate('rgb'):
        row[name+'_bias']=float((C[y0:y1,x0:x1,ch].astype(float)-R[y0:y1,x0:x1,ch].astype(float)).mean())
    rows.append(row)
print('frame world  | area(-1/0/1/2) | ssim per class (-1,0,1,2) | lossShare per class | MAE per class')
for r in rows:
    print(f"{r['i']:02d} {r['world']:.4f} | "+' '.join(f"{r[f'area{k}']*100:4.1f}" for k in (-1,0,1,2))+' | '+' '.join((f"{r[f'ssim{k}']:.3f}" if r[f'ssim{k}'] is not None else '  -  ') for k in (-1,0,1,2))+' | '+' '.join(f"{r[f'lossShare{k}']*100:4.1f}" for k in (-1,0,1,2))+' | '+' '.join((f"{r[f'mae{k}']:.1f}" if r[f'mae{k}'] is not None else '  - ') for k in (-1,0,1,2)))
print('means: world %.4f'%np.mean([r['world'] for r in rows]))
for k in (-1,0,1,2):
    a=np.mean([r[f'area{k}'] for r in rows]); ls=np.mean([r[f'lossShare{k}'] for r in rows])
    ss=[r[f'ssim{k}'] for r in rows if r[f'ssim{k}'] is not None]
    print(f'class {k}: area {a*100:.1f}%  meanSSIM {np.mean(ss) if ss else float("nan"):.4f}  meanLossShare {ls*100:.1f}%  frames {len(ss)}')
json.dump(rows, open(W/'analysis'/('breakdown-'+pat.replace('{n}','NN').replace('.png','')+'.json'),'w'), indent=1)
