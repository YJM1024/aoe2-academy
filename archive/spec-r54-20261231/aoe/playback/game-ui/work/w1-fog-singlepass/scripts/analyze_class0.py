#!/usr/bin/env python3
"""Pre-analysis from existing old-live (19cefd) vs old-off shots: identify class0 (unexplored) pixels in old live,
measure the underlying world (off) distribution there, and derive the best multiplicative class0 colour."""
import sys, json
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
from PIL import Image
OLD = ROOT / 'playback/game-ui/work/w1-fog-fast-default/shots'
W = Path(__file__).resolve().parent.parent
tot0 = 0; tot1 = 0; tot2 = 0
acc_off0 = []; acc_live1 = []; acc_off1 = []
for i in range(1, 19):
    L = np.asarray(Image.open(OLD / f'defaultlive-hd-{i:02d}.png').convert('RGB')).astype(np.int16)
    O = np.asarray(Image.open(OLD / f'defaultoff-hd-{i:02d}.png').convert('RGB')).astype(np.int16)
    c0 = (L[...,0] == 8) & (L[...,1] == 4) & (L[...,2] == 0)
    # class1: live == round(off * [191,171,148]/255) and not class0
    exp1 = np.stack([np.round(O[...,0]*191/255), np.round(O[...,1]*171/255), np.round(O[...,2]*148/255)], axis=-1).astype(np.int16)
    c1 = (~c0) & (np.abs(L - exp1).max(axis=2) <= 1) & (np.abs(L - O).max(axis=2) >= 3)
    c2 = ~(c0 | c1)
    tot0 += int(c0.sum()); tot1 += int(c1.sum()); tot2 += int(c2.sum())
    acc_off0.append(O[c0]); acc_live1.append(L[c1]); acc_off1.append(O[c1])
    print(f'ref{i:02d}: class0={int(c0.sum()):7d} class1={int(c1.sum()):7d} class2={int(c2.sum()):7d}', flush=True)
off0 = np.concatenate(acc_off0).astype(np.float32)
print('\nTOTALS class0=%d class1=%d class2=%d' % (tot0, tot1, tot2))
print('class0 underlying (off) pixel stats per channel:')
for ch, name in enumerate('RGB'):
    v = off0[:, ch]
    print(f'  {name}: mean={v.mean():.2f} p10={np.percentile(v,10):.0f} p50={np.percentile(v,50):.0f} p90={np.percentile(v,90):.0f} max={v.max():.0f} zeros={float((v==0).mean()):.3f}')
# optimal multiplicative byte k per channel minimising MSE to target 8,4,0 (and weighted by luma relevance)
print('\nbest class0 multiply byte (MSE to target [8,4,0]) and actual error:')
for ch, (name, tgt) in enumerate(zip('RGB', [8,4,0])):
    v = off0[:, ch]
    best = None
    for k in range(0, 65):
        pred = np.floor(v * k / 255.0 + 0.5)  # approx
        mse = float(((pred - tgt) ** 2).mean()); mae = float(np.abs(pred - tgt).mean())
        if best is None or mse < best[0]: best = (mse, k, mae, float(pred.mean()))
    print(f'  {name}: best k={best[1]} mse={best[0]:.2f} mae={best[2]:.2f} mean_out={best[3]:.2f}')
for cand in [(16,8,4),(8,4,2),(12,6,3),(24,12,6),(32,16,8),(0,0,0)]:
    errs = []
    for ch, tgt in enumerate([8,4,0]):
        pred = np.floor(off0[:, ch] * cand[ch] / 255.0 + 0.5)
        errs.append((float(((pred - tgt) ** 2).mean()) ** 0.5, float(pred.mean())))
    print(f'  cand {cand}: per-channel rmse/meanout = {[(round(a,2), round(b,2)) for a,b in errs]}')
