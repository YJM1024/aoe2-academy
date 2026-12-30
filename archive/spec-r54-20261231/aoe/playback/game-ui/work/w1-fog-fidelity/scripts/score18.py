#!/usr/bin/env python3
"""Official measure_ssim.py fixed anchors: world ROI (340,100)-(1530,940) and full frame, 18 refs."""
import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=W.parents[3]
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
def ld(p): return ms.load_rgb_1920x1080(str(p))
def refp(i): return ROOT/'playback/reference'/CAM[i-1]['path']
if __name__=='__main__':
    label=sys.argv[1]; pat=sys.argv[2] if len(sys.argv)>2 else label+'-{name}.png'
    rows=[]
    for i in range(1,19):
        n=f'hd-{i:02d}'
        R=ms.rgb_to_luma(ld(refp(i))); C=ms.rgb_to_luma(ld(W/'shots'/label/pat.format(name=n)))
        w=ms.mean_ssim_luma(R[y0:y1,x0:x1],C[y0:y1,x0:x1]); f=ms.mean_ssim_luma(R,C)
        rows.append({'ref':i,'world':float(w),'full':float(f)})
    wm=float(np.mean([r['world'] for r in rows])); fm=float(np.mean([r['full'] for r in rows]))
    print(f'{label}: world mean {wm:.6f} full mean {fm:.6f}')
    print(' '.join(f"{int(r['ref']):02d}:{r['world']:.4f}" for r in rows))
    json.dump({'label':label,'world_mean':wm,'full_mean':fm,'rows':rows},open(W/'analysis'/f'score-{label}.json','w'),indent=1)
