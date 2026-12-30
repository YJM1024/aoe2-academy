#!/usr/bin/env python3
"""W5-R19 pixel parity metrics: PSNR / SSIM (8x8 uniform window, grayscale) / max abs diff / diff px count."""
import sys, json
import numpy as np
from PIL import Image

def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)

def ssim_gray(a, b, win=8):
    # grayscale (BT.601 luma) like standard SSIM implementations
    ga = 0.299*a[...,0] + 0.587*a[...,1] + 0.114*a[...,2]
    gb = 0.299*b[...,0] + 0.587*b[...,1] + 0.114*b[...,2]
    H, W = ga.shape
    Hc, Wc = H//win*win, W//win*win
    ga, gb = ga[:Hc,:Wc], gb[:Hc,:Wc]
    def blocks(x):
        return x.reshape(Hc//win, win, Wc//win, win).transpose(0,2,1,3).reshape(-1, win*win)
    A, B = blocks(ga), blocks(gb)
    muA, muB = A.mean(1), B.mean(1)
    vA, vB = A.var(1), B.var(1)
    cov = ((A-muA[:,None])*(B-muB[:,None])).mean(1)
    C1, C2 = (0.01*255)**2, (0.03*255)**2
    s = ((2*muA*muB + C1)*(2*cov + C2))/((muA**2+muB**2+C1)*(vA+vB+C2))
    return float(s.mean()), float(s.min())

a = load(sys.argv[1]); b = load(sys.argv[2])
if a.shape != b.shape: raise SystemExit('shape mismatch %s vs %s' % (a.shape, b.shape))
d = np.abs(a-b); mse = float(((a-b)**2).mean())
psnr = float('inf') if mse == 0 else float(10*np.log10(255**2/mse))
m, mn = ssim_gray(a, b)
out = {'a': sys.argv[1], 'b': sys.argv[2], 'w': a.shape[1], 'h': a.shape[0],
       'identical': bool((a-b).sum() == 0), 'diffPx': int((d.sum(2) > 0).sum()),
       'diffPxAnyChannel': int((d.max(2) > 0).sum()), 'maxAbsDiff': float(d.max()),
       'meanAbsDiff': float(d.mean()), 'mse': mse, 'psnrDb': (None if not np.isfinite(psnr) else round(psnr, 3)),
       'ssimGray8x8': round(m, 8), 'ssimMinBlock': round(mn, 8)}
print(json.dumps(out))
