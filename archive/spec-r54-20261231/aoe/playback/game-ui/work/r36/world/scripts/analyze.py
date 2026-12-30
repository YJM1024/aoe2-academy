#!/usr/bin/env python3
"""R36-WORLD: quantitative decomposition of the world-region gap between the reference frames and a candidate.

Inputs: reference frames (playback/reference/game/*.png, hd-01..hd-18) and a capture directory
(shots/<tag>/<tag>-hd-NN.png). Outputs one JSON + printed summary.

Metrics (all on the world ROI = the official world_roi box 340,100..1530,940, pixels as uint8 sRGB):
  A. global per-channel mean signed diff (ref - ours), MAD, MAE, per-channel SSIM, luma SSIM (official measure)
  B. error by reference luminance decile: signed mean diff of ref-vs-ours luma per bin -> brightness/tone shape
  C. chromaticity: mean (r-g), (g-b), saturation, and their signed differences -> warm/cool cast
  D. frequency bands: 2D FFT of luma on the ROI, radial bands (low<1/32, mid, high) -> structural vs texture energy
  E. spatial blocks: 16x16 grid of the ROI, luma SSIM + signed mean -> where the error lives (fog regions, base, trees)
  F. pixel classes via reference colour: dark (luma<60, unexplored fog), warm sand (hue orange), green (vegetation),
     blue (player colour), grey/stone (buildings) -> per class signed diff and share of error energy
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

ROI = (340, 100, 1530, 940)  # x0,y0,x1,y1 official world_roi

def load(path):
    return np.asarray(Image.open(path).convert('RGB'), dtype=np.float64)

def luma(a):
    return 0.2126*a[..., 0] + 0.7152*a[..., 1] + 0.0722*a[..., 2]

def ssim_luma(a, b):
    return float(ms.mean_ssim_luma(luma(a), luma(b)))

def rgb_ssim(a, b):
    return float(np.mean([ms.mean_ssim_luma(a[..., c], b[..., c]) for c in range(3)]))

def radial_power(img):
    h, w = img.shape
    f = np.fft.fftshift(np.abs(np.fft.fft2(img - img.mean())) ** 2) / (h*w)
    yy, xx = np.mgrid[0:h, 0:w]
    cy, cx = h//2, w//2
    r = np.sqrt(((xx-cx)/w)**2 + ((yy-cy)/h)**2)
    bands = {'low<1/32': (0, 1/32), 'mid1/32-1/10': (1/32, 1/10), 'high>1/10': (1/10, 10)}
    return {k: float(f[(r >= lo) & (r < hi)].sum()) for k, (lo, hi) in bands.items()}

def analyze_frame(refp, candp):
    R = load(refp)[ROI[1]:ROI[3], ROI[0]:ROI[2]]
    C = load(candp)[ROI[1]:ROI[3], ROI[0]:ROI[2]]
    d = R - C
    out = {}
    out['mean_signed_rgb'] = [float(d[..., c].mean()) for c in range(3)]
    out['mae_rgb'] = float(np.abs(d).mean())
    out['mae_channels'] = [float(np.abs(d[..., c]).mean()) for c in range(3)]
    out['bias_signed_luma'] = float((luma(R) - luma(C)).mean())
    out['mae_luma'] = float(np.abs(luma(R) - luma(C)).mean())
    out['rmse_luma'] = float(np.sqrt(((luma(R) - luma(C))**2).mean()))
    out['ssim_luma'] = ssim_luma(R, C)
    out['ssim_rgb'] = rgb_ssim(R, C)
    out['ref_mean_rgb'] = [float(R[..., c].mean()) for c in range(3)]
    out['cand_mean_rgb'] = [float(C[..., c].mean()) for c in range(3)]
    # luminance deciles of the reference
    YR, YC = luma(R), luma(C)
    qs = np.percentile(YR, [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100])
    bins = []
    for i in range(10):
        lo, hi = qs[i], qs[i+1]
        m = (YR >= lo) & (YR <= hi if i == 9 else YR < hi)
        if m.sum() < 10: continue
        bins.append(dict(lo=float(lo), hi=float(hi), share=float(m.mean()),
                         signed=float((YR[m]-YC[m]).mean()), mae=float(np.abs(YR[m]-YC[m]).mean()),
                         rr=float(R[...,0][m].mean()), rg=float(R[...,1][m].mean()), rb=float(R[...,2][m].mean()),
                         cr=float(C[...,0][m].mean()), cg=float(C[...,1][m].mean()), cb=float(C[...,2][m].mean())))
    out['luma_deciles'] = bins
    # chromaticity
    rr = R - R.mean(axis=2, keepdims=True); cc = C - C.mean(axis=2, keepdims=True)
    out['chroma_rg_ref'] = float((R[...,0]-R[...,1]).mean()); out['chroma_rg_cand'] = float((C[...,0]-C[...,1]).mean())
    out['chroma_gb_ref'] = float((R[...,1]-R[...,2]).mean()); out['chroma_gb_cand'] = float((C[...,1]-C[...,2]).mean())
    satR = (R.max(axis=2) - R.min(axis=2)) / np.maximum(R.max(axis=2), 1)
    satC = (C.max(axis=2) - C.min(axis=2)) / np.maximum(C.max(axis=2), 1)
    out['sat_ref'] = float(satR.mean()); out['sat_cand'] = float(satC.mean())
    # frequency bands
    out['fft_ref'] = radial_power(YR); out['fft_cand'] = radial_power(YC)
    out['fft_diff'] = radial_power(YR - YC)
    # spatial blocks 16 cols x 12 rows
    H, W = YR.shape
    gy, gx = 12, 16
    blocks = []
    for j in range(gy):
        for i in range(gx):
            y0, y1 = j*H//gy, (j+1)*H//gy; x0, x1 = i*W//gx, (i+1)*W//gx
            blocks.append(dict(i=i, j=j, ssim=ssim_luma(R[y0:y1, x0:x1], C[y0:y1, x0:x1]),
                               signed=float((YR[y0:y1, x0:x1]-YC[y0:y1, x0:x1]).mean()),
                               mae=float(np.abs(YR[y0:y1, x0:x1]-YC[y0:y1, x0:x1]).mean()),
                               yr=float(YR[y0:y1, x0:x1].mean())))
    out['blocks'] = blocks
    # pixel classes on reference
    mx, mn = R.max(axis=2), R.min(axis=2)
    cls = {
        'dark_unexplored(Yr<70)': YR < 70,
        'shadow_band(70..110)': (YR >= 70) & (YR < 110) & ((mx-mn) < 40),
        'bright(>170)': YR > 170,
        'warm_sand(R-G>25 & R>120)': (R[...,0]-R[...,1] > 25) & (R[...,0] > 120) & (R[...,0] >= R[...,1]) & (R[...,1] >= R[...,2]),
        'green(G>R & G>B)': (R[...,1] > R[...,0]) & (R[...,1] > R[...,2]),
        'blue(B>R)': (R[...,2] > R[...,0]),
    }
    cstats = {}
    tot_err = float(((YR-YC)**2).sum())
    for name, m in cls.items():
        if m.sum() < 20: continue
        cstats[name] = dict(share=float(m.mean()), signed_luma=float((YR[m]-YC[m]).mean()), mae_luma=float(np.abs(YR[m]-YC[m]).mean()),
                            err_share=float(((YR[m]-YC[m])**2).sum() / tot_err) if tot_err > 0 else 0,
                            ref_rgb=[float(R[...,k][m].mean()) for k in range(3)], cand_rgb=[float(C[...,k][m].mean()) for k in range(3)])
    out['classes'] = cstats
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='base')
    ap.add_argument('--json', default='')
    ap.add_argument('--dir', default='')
    ap.add_argument('--prefix', default='')
    a = ap.parse_args()
    refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    rows = {}
    for i, r in enumerate(refs):
        hid = f'hd-{i+1:02d}'
        refp = ROOT / 'playback/reference' / r['path']
        d = a.dir or ('shots/' + a.tag); pre = a.prefix or (a.tag + '-')
        candp = WORK / d / f'{pre}{hid}.png'
        if not candp.exists():
            print('missing', candp); continue
        rows[hid] = analyze_frame(refp, candp)
    # aggregate
    keys1 = ['bias_signed_luma', 'mae_luma', 'rmse_luma', 'ssim_luma', 'ssim_rgb', 'mae_rgb', 'chroma_rg_ref', 'chroma_rg_cand', 'chroma_gb_ref', 'chroma_gb_cand', 'sat_ref', 'sat_cand']
    agg = {k: float(np.mean([rows[h][k] for h in rows])) for k in keys1}
    agg['mean_signed_rgb'] = [float(np.mean([rows[h]['mean_signed_rgb'][c] for h in rows])) for c in range(3)]
    agg['mae_channels'] = [float(np.mean([rows[h]['mae_channels'][c] for h in rows])) for c in range(3)]
    agg['ref_mean_rgb'] = [float(np.mean([rows[h]['ref_mean_rgb'][c] for h in rows])) for c in range(3)]
    agg['cand_mean_rgb'] = [float(np.mean([rows[h]['cand_mean_rgb'][c] for h in rows])) for c in range(3)]
    agg['fft_diff'] = {k: float(np.mean([rows[h]['fft_diff'][k] for h in rows])) for k in rows[next(iter(rows))]['fft_diff']}
    agg['fft_ref'] = {k: float(np.mean([rows[h]['fft_ref'][k] for h in rows])) for k in rows[next(iter(rows))]['fft_ref']}
    # class aggregate weighted by pixel count
    cls_names = set().union(*[set(rows[h]['classes']) for h in rows])
    clsagg = {}
    for n in cls_names:
        sh = np.mean([rows[h]['classes'][n]['share'] for h in rows if n in rows[h]['classes']])
        clsagg[n] = dict(share=float(sh),
                         signed_luma=float(np.average([rows[h]['classes'][n]['signed_luma'] for h in rows if n in rows[h]['classes']], weights=[rows[h]['classes'][n]['share'] for h in rows if n in rows[h]['classes']])),
                         mae_luma=float(np.average([rows[h]['classes'][n]['mae_luma'] for h in rows if n in rows[h]['classes']], weights=[rows[h]['classes'][n]['share'] for h in rows if n in rows[h]['classes']])),
                         err_share=float(np.mean([rows[h]['classes'][n]['err_share'] for h in rows if n in rows[h]['classes']])),
                         ref_rgb=[float(np.average([rows[h]['classes'][n]['ref_rgb'][c] for h in rows if n in rows[h]['classes']], weights=[rows[h]['classes'][n]['share'] for h in rows if n in rows[h]['classes']])) for c in range(3)],
                         cand_rgb=[float(np.average([rows[h]['classes'][n]['cand_rgb'][c] for h in rows if n in rows[h]['classes']], weights=[rows[h]['classes'][n]['share'] for h in rows if n in rows[h]['classes']])) for c in range(3)])
    out = dict(tag=a.tag, dir=a.dir, prefix=a.prefix, frames=rows, aggregate=agg, class_aggregate=clsagg)
    outp = WORK / (a.json or f'results/analyze-{a.tag}.json')
    outp.write_text(json.dumps(out, indent=1))
    print(f"tag={a.tag} n={len(rows)}  lumaSSIM={agg['ssim_luma']:.4f} rgbSSIM={agg['ssim_rgb']:.4f} MAE_luma={agg['mae_luma']:.2f} bias_luma={agg['bias_signed_luma']:+.2f}")
    print('  mean signed RGB (ref-ours):', [round(x, 2) for x in agg['mean_signed_rgb']], ' MAE/ch:', [round(x, 2) for x in agg['mae_channels']])
    print('  ref mean rgb', [round(x,1) for x in agg['ref_mean_rgb']], ' cand', [round(x,1) for x in agg['cand_mean_rgb']])
    print('  chroma r-g ref/cand: %.2f / %.2f ; g-b ref/cand: %.2f / %.2f ; sat ref/cand: %.3f / %.3f' % (agg['chroma_rg_ref'], agg['chroma_rg_cand'], agg['chroma_gb_ref'], agg['chroma_gb_cand'], agg['sat_ref'], agg['sat_cand']))
    print('  FFT diff power (luma):', {k: round(v, 1) for k, v in agg['fft_diff'].items()})
    print('  FFT ref  power (luma):', {k: round(v, 1) for k, v in agg['fft_ref'].items()})
    print('  classes:')
    for n, v in sorted(clsagg.items(), key=lambda kv: -kv[1]['err_share']):
        print('   %-34s share=%.3f errShare=%.3f signedLuma=%+6.1f MAE=%5.1f ref=%s cand=%s' % (n, v['share'], v['err_share'], v['signed_luma'], v['mae_luma'], [round(x) for x in v['ref_rgb']], [round(x) for x in v['cand_rgb']]))
    print('  per-frame luma SSIM:', ' '.join(f"{h}:{rows[h]['ssim_luma']:.3f}" for h in rows))
    deciles = [np.mean([rows[h]['luma_deciles'][k]['signed'] for h in rows if k < len(rows[h]['luma_deciles'])]) for k in range(10)]
    print('  signed luma diff by ref-luma decile (dark->bright):', [round(x, 1) for x in deciles])

if __name__ == '__main__':
    main()
