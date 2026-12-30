import json, sys, numpy as np
from pathlib import Path
from PIL import Image
W=Path(__file__).resolve().parents[1]; ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
CAM=json.load(open(ROOT/'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
def ld(p): return ms.load_rgb_1920x1080(str(p))
def refp(i): return ROOT/'playback/reference'/CAM[i-1]['path']
if __name__=='__main__':
    shotdir=Path(sys.argv[1]) if len(sys.argv)>1 else W/'shots'
    pat=sys.argv[2] if len(sys.argv)>2 else 'default-hd-{n}.png'
    rows=[]
    for i in range(1,19):
        n=f'{i:02d}'
        R=ms.rgb_to_luma(ld(refp(i))); C=ms.rgb_to_luma(ld(shotdir/pat.format(n=n)))
        w=ms.mean_ssim_luma(R[y0:y1,x0:x1],C[y0:y1,x0:x1]); f=ms.mean_ssim_luma(R,C)
        rows.append((i,w,f))
    print('world mean %.6f full mean %.6f'%(np.mean([r[1] for r in rows]),np.mean([r[2] for r in rows])))
    for i,w,f in rows: print(f'{i:02d} world {w:.6f} full {f:.6f}')
    json.dump(rows,open(W/'results'/('score-'+sys.argv[3]+'.json'),'w'))
