#!/usr/bin/env python3
"""R37-WORLD2 pairwise scorer (adapted from r36 pairscore): world ROI + full-frame luma SSIM / MAE / bias
for r36 r37 shots. Usage: pairscore.py --b <prefix> [--a base|ref] [--json out.json]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe'); WORK = Path(__file__).resolve().parent.parent
R36 = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r36/world')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms
ROI = (340, 100, 1530, 940)
def load(p): return np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
def L(a): return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
def ssim(a,b): return float(ms.mean_ssim_luma(L(a),L(b)))
def rgbssim(a,b): return float(np.mean([ms.mean_ssim_luma(a[...,c],b[...,c]) for c in range(3)]))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--a',default='ref'); ap.add_argument('--b',default='base'); ap.add_argument('--prefix-a',default=''); ap.add_argument('--prefix-b',default=''); ap.add_argument('--dir-a',default=''); ap.add_argument('--dir-b',default=''); ap.add_argument('--json',default=''); a=ap.parse_args()
    refs=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    A_dir = Path(a.dir_a) if a.dir_a else (R36/'shots/base')
    B_dir = Path(a.dir_b) if a.dir_b else (R36/'shots/base')
    rows={}
    for i,r in enumerate(refs):
        hid=f'hd-{i+1:02d}'
        A = ROOT/'playback/reference'/r['path'] if a.a=='ref' else A_dir/f'{a.prefix_a}{a.a}-{hid}.png'
        B = ROOT/'playback/reference'/r['path'] if a.b=='ref' else B_dir/f'{a.prefix_b}{a.b}-{hid}.png'
        if not A.exists() or not B.exists(): print('missing',hid,A,B); continue
        Aimg=load(A); Bimg=load(B)
        x0,y0,x1,y1=ROI
        wA=Aimg[y0:y1,x0:x1]; wB=Bimg[y0:y1,x0:x1]
        d=Bimg-Aimg
        rows[hid]=dict(world_ssim=ssim(wA,wB), world_rgb_ssim=rgbssim(wA,wB), world_mae=float(np.abs(L(wB)-L(wA)).mean()), world_mae_rgb=float(np.abs(wB-wA).mean()),
                       world_bias=float((L(wB)-L(wA)).mean()), full_ssim=ssim(Aimg,Bimg), full_rgb_ssim=rgbssim(Aimg,Bimg), full_mae=float(np.abs(L(Bimg)-L(Aimg)).mean()), full_mae_rgb=float(np.abs(d).mean()))
    ks=['world_ssim','world_rgb_ssim','world_mae','world_mae_rgb','world_bias','full_ssim','full_rgb_ssim','full_mae','full_mae_rgb']
    agg={k: float(np.mean([rows[h][k] for h in rows])) for k in ks}
    out=dict(a=a.a,b=a.b,prefix_a=a.prefix_a,prefix_b=a.prefix_b,aggregate=agg,frames=rows)
    if a.json: (WORK/a.json).write_text(json.dumps(out,indent=1))
    print(f"{a.a}{'/'+a.prefix_a if a.prefix_a else ''} vs {a.b}{'/'+a.prefix_b if a.prefix_b else ''}: n={len(rows)} world lumaSSIM={agg['world_ssim']:.4f} rgbSSIM={agg['world_rgb_ssim']:.4f} MAE={agg['world_mae']:.2f} bias(B-A)={agg['world_bias']:+.2f} | full lumaSSIM={agg['full_ssim']:.4f} MAE={agg['full_mae']:.2f}")
    print('  per-frame world:', ' '.join(f"{h}:{rows[h]['world_ssim']:.3f}" for h in rows))
if __name__=='__main__': main()
