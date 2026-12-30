#!/usr/bin/env python3
"""R27 world ROI error decomposition (offline; official measure_ssim SSIM terms)."""
import json, sys, os
import numpy as np
from PIL import Image
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, os.path.join(ROOT, 'verification/pixel-baseline'))
import measure_ssim as M
WORK = os.path.join(ROOT, 'playback/game-ui/work/w1-r27-world')
GUI = os.path.join(ROOT, 'playback/game-ui')
cams = json.load(open(os.path.join(ROOT, 'playback/engine-spec/camera/reference-cameras.json')))['references'][:18]
SHOT = {'base': os.path.join(GUI, 'work/w5-r26-promotion-gate/shots/new/new-hd-{i:02d}.png')}
X0, X1, Y0, Y1 = 340, 1530, 100, 940

def load(p):
    return np.array(Image.open(p).convert('RGB'), dtype=np.float64)

def terms(rgb_ref, rgb_c):
    yr = M.rgb_to_luma(rgb_ref); yc = M.rgb_to_luma(rgb_c)
    mx = M.gaussian_filter(yr); my = M.gaussian_filter(yc)
    sx = np.maximum(M.gaussian_filter(yr*yr) - mx*mx, 0)
    sy = np.maximum(M.gaussian_filter(yc*yc) - my*my, 0)
    sxy = M.gaussian_filter(yr*yc) - mx*my
    C1, C2 = M.SSIM_C1, M.SSIM_C2
    L = (2*mx*my + C1)/(mx*mx + my*my + C1)
    CS = (2*sxy + C2)/(sx + sy + C2)          # official contrast-structure term
    C = (2*np.sqrt(sx*sy) + C2)/(sx + sy + C2) # descriptive split (C*S = CS)
    S = (sxy + C2)/(np.sqrt(sx*sy) + C2)
    return dict(yr=yr, yc=yc, mx=mx, my=my, sx=sx, sy=sy, sxy=sxy, L=L, CS=CS, C=C, S=S, ssim=L*CS)

def main():
    out = {}
    per = []
    for i, cam in enumerate(cams, 1):
        rp = os.path.join(ROOT, 'playback/reference', cam['path'])
        cp = SHOT['base'].format(i=i)
        R = load(rp)[Y0:Y1, X0:X1]; C = load(cp)[Y0:Y1, X0:X1]
        T = terms(R, C)
        ss = T['ssim'].mean(); l = T['L'].mean(); c = T['C'].mean(); s = T['S'].mean(); cs = T['CS'].mean()
        loss = 1 - ss
        ll = (1 - T['L']).mean(); cl = (T['L']*(1-T['CS'])).mean()
        # luma bias stats
        d = T['yc'] - T['yr']
        row = dict(i=i, ss=float(ss), L=float(l), C=float(c), S=float(s), CS=float(cs),
                   loss_luma=float(ll), loss_cs=float(cl),
                   loss_luma_share=float(ll/loss), loss_cs_share=float(cl/loss),
                   luma_bias=float(d.mean()), luma_mae=float(np.abs(d).mean()),
                   ref_mean=float(T['yr'].mean()), cand_mean=float(T['yc'].mean()),
                   ref_std=float(T['yr'].std()), cand_std=float(T['yc'].std()),
                   mae_rgb=float(np.abs(R-C).mean()))
        per.append(row)
    out['per_frame'] = per
    keys = ['ss','L','CS','C','S','loss_luma','loss_cs','loss_luma_share','loss_cs_share','luma_bias','luma_mae','ref_mean','cand_mean','ref_std','cand_std','mae_rgb']
    out['mean'] = {k: float(np.mean([r[k] for r in per])) for k in keys}
    json.dump(out, open(os.path.join(WORK, 'analysis/decomp_base.json'), 'w'), indent=1)
    print(json.dumps(out['mean'], indent=1))
    for r in per:
        print(f"hd-{r['i']:02d} ss={r['ss']:.4f} L={r['L']:.4f} CS={r['CS']:.4f}  loss: luma {r['loss_luma_share']*100:.1f}% contrast-struct {r['loss_cs_share']*100:.1f}%  bias {r['luma_bias']:+.1f} refstd {r['ref_std']:.1f} candstd {r['cand_std']:.1f}")

if __name__ == '__main__':
    main()
