#!/usr/bin/env python
"""Official 18-frame world/full A/B: python ab.py <cand-dir> <cand-pattern> <ref-dir> <ref-pattern> <out.json>"""
import json, sys, numpy as np
from pathlib import Path
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
x0,y0,x1,y1=340,100,1530,940
cd=Path(sys.argv[1]); cp=sys.argv[2]; bd=Path(sys.argv[3]); bp=sys.argv[4]; outp=Path(sys.argv[5])
def ld(p): return ms.load_rgb_1920x1080(str(p))
rows=[]
for i in range(1,19):
    n=f'{i:02d}'
    R=ms.rgb_to_luma(ld(ROOT/'playback/reference'/CAM[i-1]['path']))
    B=ms.rgb_to_luma(ld(bd/bp.format(n=n,name=f'hd-{n}'))); C=ms.rgb_to_luma(ld(cd/cp.format(n=n,name=f'hd-{n}')))
    wb=ms.mean_ssim_luma(R[y0:y1,x0:x1],B[y0:y1,x0:x1]); wc=ms.mean_ssim_luma(R[y0:y1,x0:x1],C[y0:y1,x0:x1])
    fb=ms.mean_ssim_luma(R,B); fc=ms.mean_ssim_luma(R,C)
    rows.append(dict(i=i,wb=float(wb),wc=float(wc),dw=float(wc-wb),fb=float(fb),fc=float(fc),df=float(fc-fb))) 
mw=np.mean([r['wc'] for r in rows]); mwb=np.mean([r['wb'] for r in rows]); mf=np.mean([r['fc'] for r in rows]); mfb=np.mean([r['fb'] for r in rows])
dw=[r['dw'] for r in rows]; df=[r['df'] for r in rows]
print(f'base world {mwb:.6f} full {mfb:.6f} | cand world {mw:.6f} full {mf:.6f} | dWorld {mw-mwb:+.6f} dFull {mf-mfb:+.6f}')
print(f'world pos {sum(1 for x in dw if x>0)}/18 min {min(dw):+.6f} max {max(dw):+.6f}; full pos {sum(1 for x in df if x>0)}/18 min {min(df):+.6f}')
for r in rows: print(f"{r['i']:02d} world {r['wb']:.6f}->{r['wc']:.6f} ({r['dw']:+.6f})  full {r['fb']:.6f}->{r['fc']:.6f} ({r['df']:+.6f})")
json.dump(dict(rows=rows,mean=dict(wb=float(mwb),wc=float(mw),fb=float(mfb),fc=float(mf),dw=float(mw-mwb),df=float(mf-mfb))),open(outp,'w'),indent=1)
