#!/usr/bin/env python
"""Scan class2 (visible) region for 64x48 patches: SSIM, HF deficit (ref sharper), MAE."""
import sys, json, numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
sys.path.insert(0,str(W/'scripts')); import fogmask as fm
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
specs=json.load(open(W/'scripts/specs18.json'))
S=ROOT/'playback/game-ui/work/w5-r14-hudnext/shots/live18'
x0,y0,x1,y1=340,100,1530,940
def hf(a):
    return float(np.abs(a[1:-1,1:-1]*4-a[:-2,1:-1]-a[2:,1:-1]-a[1:-1,:-2]-a[1:-1,2:]).mean())
rows=[]
for i in range(18):
    R=ms.rgb_to_luma(ms.load_rgb_1920x1080(str(ROOT/'playback/reference'/CAM[i]['path'])))
    C=ms.rgb_to_luma(ms.load_rgb_1920x1080(str(S/f'default-hd-{i+1:02d}.png')))
    sm=ms.ssim_map_luma(R[y0:y1,x0:x1],C[y0:y1,x0:x1]); cl=fm.masks(specs[i])[y0:y1,x0:x1]
    for py in range(0,y1-y0-48,32):
        for px in range(0,x1-x0-64,32):
            m=cl[py:py+48,px:px+64]==2
            vis=float(m.mean())
            if vis<0.92: continue
            r=R[y0+py:y0+py+48,x0+px:x0+px+64]; c=C[y0+py:y0+py+48,x0+px:x0+px+64]
            rows.append(dict(i=i+1,x=x0+px+32,y=y0+py+24,ssim=float(sm[py:py+48,px:px+64].mean()),mae=float(np.abs(r-c).mean()),rmean=float(r.mean()),cmean=float(c.mean()),rhf=hf(r),chf=hf(c),dhf=hf(r)-hf(c)))
rows.sort(key=lambda r:r['ssim'])
print('== worst SSIM patches (class2) ==')
for r in rows[:25]: print(f"f{r['i']:02d} ({r['x']},{r['y']}) ssim {r['ssim']:.3f} mae {r['mae']:.1f} refmean {r['rmean']:.0f} ours {r['cmean']:.0f} refHF {r['rhf']:.1f} oursHF {r['chf']:.1f}")
rows.sort(key=lambda r:-r['dhf'])
print('== ref much sharper than ours (missing detail) ==')
for r in rows[:20]: print(f"f{r['i']:02d} ({r['x']},{r['y']}) dHF {r['dhf']:+.1f} refHF {r['rhf']:.1f} oursHF {r['chf']:.1f} ssim {r['ssim']:.3f} mae {r['mae']:.1f}")
rows.sort(key=lambda r:r['dhf'])
print('== ours sharper than ref ==')
for r in rows[:10]: print(f"f{r['i']:02d} ({r['x']},{r['y']}) dHF {r['dhf']:+.1f} ssim {r['ssim']:.3f}")
import statistics as st
print('n',len(rows),'mean SSIM %.4f'%np.mean([r['ssim'] for r in rows]),'mean dHF %.2f'%np.mean([r['dhf'] for r in rows]),'mean MAE %.1f'%np.mean([r['mae'] for r in rows]),'ref mean %.1f ours %.1f'%(np.mean([r['rmean'] for r in rows]),np.mean([r['cmean'] for r in rows])))
json.dump(rows,open(W/'analysis/patches.json','w'))
