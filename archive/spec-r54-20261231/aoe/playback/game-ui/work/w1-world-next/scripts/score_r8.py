import json, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parent.parent; G = W.parent; ROOT = G.parents[2]
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline')); import measure_ssim as ms
CAM = json.load(open(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
def ld(p): return ms.load_rgb_1920x1080(str(p))
labels=sys.argv[1].split(',')
ids=sys.argv[2].split(',') if len(sys.argv)>2 else [f'{i:02d}' for i in range(1,19)]
base='r8base'
B={}; R={}
for n in ids:
    i=int(n); R[n]=ld(ROOT/'playback/reference'/CAM[i-1]['path']); B[n]=ld(W/'shots'/f'{base}-hd-{n}.png')
    yr=ms.rgb_to_luma(R[n]); yb=ms.rgb_to_luma(B[n])
    print(f'{n} base world {ms.mean_ssim_luma(yr[y0:y1,x0:x1],yb[y0:y1,x0:x1]):.6f} full {ms.mean_ssim_luma(yr,yb):.6f}')
bw=np.mean([ms.mean_ssim_luma(ms.rgb_to_luma(R[n])[y0:y1,x0:x1], ms.rgb_to_luma(B[n])[y0:y1,x0:x1]) for n in ids])
bf=np.mean([ms.mean_ssim_luma(ms.rgb_to_luma(R[n]), ms.rgb_to_luma(B[n])) for n in ids])
print(f'MEAN base419 world {bw:.6f} full {bf:.6f}')
out={}
for lab in labels:
    dw=[]; df=[]
    for n in ids:
        C=ld(W/'shots'/f'{lab}-hd-{n}.png'); yr=ms.rgb_to_luma(R[n]); yc=ms.rgb_to_luma(C); yb=ms.rgb_to_luma(B[n])
        w=ms.mean_ssim_luma(yr[y0:y1,x0:x1],yc[y0:y1,x0:x1]); f=ms.mean_ssim_luma(yr,yc)
        dw.append(w-ms.mean_ssim_luma(yr[y0:y1,x0:x1],yb[y0:y1,x0:x1])); df.append(f-ms.mean_ssim_luma(yr,yb))
        print(f'  {lab} {n} world {w:.6f} d={dw[-1]:+.6f} | full {f:.6f} d={df[-1]:+.6f}')
    out[lab]=dict(dw=dw,df=df)
    print(f'== {lab}: mean d_world {np.mean(dw):+.6f} (min {np.min(dw):+.6f}) | d_full {np.mean(df):+.6f} (min {np.min(df):+.6f})')
