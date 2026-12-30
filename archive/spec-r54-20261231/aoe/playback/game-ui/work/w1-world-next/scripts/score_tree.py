import json, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parent.parent
ROOT = W.parents[3]
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline')); import measure_ssim as ms
CAM = json.load(open(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
BASE = W.parent / 'w1-fog-singlepass/shots'
ROI = (340, 100, 1530, 940); x0, y0, x1, y1 = ROI
def ld(p): return ms.load_rgb_1920x1080(str(p))
ids = sys.argv[1].split(',') if len(sys.argv) > 1 else ['01','09','11','18']
prefix = sys.argv[2] if len(sys.argv) > 2 else 'small'
rows=[]
for name in ids:
    i=int(name)
    A=ld(ROOT/'playback/reference'/CAM[i-1]['path']); B=ld(BASE/f'single-hd-{name}.png'); C=ld(W/'shots'/f'{prefix}-hd-{name}.png')
    yA=ms.rgb_to_luma(A); yB=ms.rgb_to_luma(B); yC=ms.rgb_to_luma(C)
    def w(y): return float(ms.mean_ssim_luma(yA[y0:y1,x0:x1], y[y0:y1,x0:x1]))
    bw=w(yB); cw=w(yC); bf=float(ms.mean_ssim_luma(yA,yB)); cf=float(ms.mean_ssim_luma(yA,yC))
    d=np.abs(C.astype(np.int16)-B.astype(np.int16)).max(axis=2)>0
    ys,xs=np.where(d)
    box=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None
    # changed-region SSIM delta (local windows touched)
    chg_s = float(ms.mean_ssim_luma(yA, yB) - ms.mean_ssim_luma(yA, yC))
    r=dict(name=name, base_world=bw, new_world=cw, d_world=cw-bw, base_full=bf, new_full=cf, d_full=cf-bf, changed_pct=float(d.mean()*100), changed_bbox=box)
    rows.append(r)
    print(f"{name} world {bw:.6f}->{cw:.6f} d={cw-bw:+.6f} | full {bf:.6f}->{cf:.6f} d={cf-bf:+.6f} | changed {r['changed_pct']:.2f}% bbox={box}")
if len(ids)==18:
    print('MEAN world base %.6f new %.6f delta %+.6f | full base %.6f new %.6f delta %+.6f' % (np.mean([r['base_world'] for r in rows]), np.mean([r['new_world'] for r in rows]), np.mean([r['new_world'] for r in rows])-np.mean([r['base_world'] for r in rows]), np.mean([r['base_full'] for r in rows]), np.mean([r['new_full'] for r in rows]), np.mean([r['new_full'] for r in rows])-np.mean([r['base_full'] for r in rows])))
json.dump(rows, open(W/'results'/f'score-{prefix}.json','w'), indent=1)
