#!/usr/bin/env python
"""Supplementary multi-metric 18-frame world A/B: python multimetric.py <cand-dir> <cand-pattern> <base-dir> <base-pattern> <out.json>"""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
x0,y0,x1,y1=340,100,1530,940
cd=Path(sys.argv[1]); cp=sys.argv[2]; bd=Path(sys.argv[3]); bp=sys.argv[4]; outp=Path(sys.argv[5])
def ld(p): return ms.load_rgb_1920x1080(str(p))
def pool(a,k): h,w=a.shape; return a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k).mean((1,3))
def hf(a): return float(np.abs(a[1:-1,1:-1]*4-a[:-2,1:-1]-a[2:,1:-1]-a[1:-1,:-2]-a[1:-1,2:]).mean())
rows=[]
for i in range(1,19):
    n=f'{i:02d}'
    R=ms.rgb_to_luma(ld(ROOT/'playback/reference'/CAM[i-1]['path']))
    B=ms.rgb_to_luma(ld(bd/bp.format(n=n,name=f'hd-{n}'))); C=ms.rgb_to_luma(ld(cd/cp.format(n=n,name=f'hd-{n}')))
    r=R[y0:y1,x0:x1]; b=B[y0:y1,x0:x1]; c=C[y0:y1,x0:x1]
    row=dict(i=i, ssim_w=float(ms.mean_ssim_luma(r,c)), ssim_w_base=float(ms.mean_ssim_luma(r,b)),
      ssim_half=float(ms.mean_ssim_luma(pool(r,2),pool(c,2))), ssim_half_base=float(ms.mean_ssim_luma(pool(r,2),pool(b,2))),
      ssim_quarter=float(ms.mean_ssim_luma(pool(r,4),pool(c,4))), ssim_quarter_base=float(ms.mean_ssim_luma(pool(r,4),pool(b,4))),
      mae=float(np.abs(r-c).mean()), mae_base=float(np.abs(r-b).mean()),
      hf_ref=hf(r), hf_cand=hf(c), hf_base=hf(b),
      mean_ref=float(r.mean()), mean_cand=float(c.mean()), mean_base=float(b.mean()),
      changed=int((np.abs(b-c)>8).sum()))
    rows.append(row)
def mean(k): return float(np.mean([r[k] for r in rows]))
out=dict(rows=rows, means={k:mean(k) for k in rows[0] if k not in ('i','changed')})
print('== %s vs %s =='%(cp,bp))
print('world ssim1/2/1/4: base %.6f %.6f %.6f -> cand %.6f %.6f %.6f'%(mean('ssim_w_base'),mean('ssim_half_base'),mean('ssim_quarter_base'),mean('ssim_w'),mean('ssim_half'),mean('ssim_quarter')))
print('MAE base %.3f -> cand %.3f ; HF ref %.2f base %.2f cand %.2f'%(mean('mae_base'),mean('mae'),mean('hf_ref'),mean('hf_base'),mean('hf_cand')))
for r in rows:
    print('%02d ssim %.4f %+.4f | ssim/2 %.4f %+.4f | ssim/4 %.4f %+.4f | MAE %.2f->%.2f | HF ref %.1f base %.1f cand %.1f | changed %d'%(
      r['i'],r['ssim_w_base'],r['ssim_w']-r['ssim_w_base'],r['ssim_half_base'],r['ssim_half']-r['ssim_half_base'],r['ssim_quarter_base'],r['ssim_quarter']-r['ssim_quarter_base'],r['mae_base'],r['mae'],r['hf_ref'],r['hf_base'],r['hf_cand'],r['changed']))
json.dump(out,open(outp,'w'),indent=1)
