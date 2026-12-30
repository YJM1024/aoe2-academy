#!/usr/bin/env python3
"""W1-FOG-SINGLEPASS visual scoring: 18 refs, candidate default (no query) vs
  old live   = w1-fog-fast-default default-on two-pass (19cefd45) shots/defaultlive-hd-XX.png
  old off    = production 8907 baseline shots/defaultoff-hd-XX.png
Metric definitions identical to w1-fog-fast-default/scripts/score_default.py:
  rgb = verification/pixel-baseline/measure_ssim.load_rgb_1920x1080 (float32 0..255); luma = rgb_to_luma (BT.709)
  world = mean_ssim_luma over ROI (340,100)-(1530,940); full = mean_ssim_luma full 1920x1080
  mae_luma / mae_rgb over ROI.
Extra fog-zone diagnostics vs old live: old-fog mask = pixels where |old live - old off| > 0; class0 = mask & oldlive==(8,4,0),
  class1 = mask & not class0. Also verifies ?fog=off shots pixel-identical to old off, and not-fog pixels vs old off."""
import json, sys
from pathlib import Path
import numpy as np
W = Path(__file__).resolve().parent.parent
ROOT = W.parents[3]
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline')); import measure_ssim as ms
CAM = json.load(open(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))['references'][:18]
OLD = W.parent / 'w1-fog-fast-default/shots'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'single'
OFFMODE = 'singleoff'
OUTJ = W / 'results' / 'visual-summary.json'
ROI = (340, 100, 1530, 940); x0, y0, x1, y1 = ROI

def ld(p): return ms.load_rgb_1920x1080(str(p))

rows = []; keys = ['cand_world','cand_full','oldlive_world','oldlive_full','oldoff_world','oldoff_full','cand_mae_luma','cand_mae_rgb','oldlive_mae_luma','oldlive_mae_rgb','oldoff_mae_luma','oldoff_mae_rgb','cand_fogmae','oldlive_fogmae','fogmax','fogmean','class1_max','class0_max','notfog_vs_off_max']
agg = {k: [] for k in keys}
for i in range(1, 19):
    name = f'{i:02d}'
    A = ld(ROOT / 'playback/reference' / CAM[i-1]['path']); L = ld(OLD / f'defaultlive-hd-{name}.png'); O = ld(OLD / f'defaultoff-hd-{name}.png'); C = ld(W / 'shots' / f'{MODE}-hd-{name}.png')
    yR = ms.rgb_to_luma(A); yL = ms.rgb_to_luma(L); yO = ms.rgb_to_luma(O); yC = ms.rgb_to_luma(C)
    cw = float(ms.mean_ssim_luma(yR[y0:y1, x0:x1], yC[y0:y1, x0:x1])); cf = float(ms.mean_ssim_luma(yR, yC))
    lw = float(ms.mean_ssim_luma(yR[y0:y1, x0:x1], yL[y0:y1, x0:x1])); lf = float(ms.mean_ssim_luma(yR, yL))
    ow = float(ms.mean_ssim_luma(yR[y0:y1, x0:x1], yO[y0:y1, x0:x1])); of = float(ms.mean_ssim_luma(yR, yO))
    cml = float(np.abs(yR[y0:y1, x0:x1] - yC[y0:y1, x0:x1]).mean()); cmr = float(np.abs(A[y0:y1, x0:x1] - C[y0:y1, x0:x1]).mean())
    lml = float(np.abs(yR[y0:y1, x0:x1] - yL[y0:y1, x0:x1]).mean()); lmr = float(np.abs(A[y0:y1, x0:x1] - L[y0:y1, x0:x1]).mean())
    oml = float(np.abs(yR[y0:y1, x0:x1] - yO[y0:y1, x0:x1]).mean()); omr = float(np.abs(A[y0:y1, x0:x1] - O[y0:y1, x0:x1]).mean())
    Ai = A.astype(np.int16); Li = L.astype(np.int16); Oi = O.astype(np.int16); Ci = C.astype(np.int16)
    fog = np.abs(Li - Oi).max(axis=2) > 0
    is0 = (Li[..., 0] == 8) & (Li[..., 1] == 4) & (Li[..., 2] == 0)
    class0 = fog & is0; class1 = fog & ~is0; notfog = ~fog
    d = np.abs(Ci - Li)
    fogmax = int(d[fog].max()); fogmean = float(d[fog].mean()); c1max = int(d[class1].max()) if class1.any() else 0; c0max = int(d[class0].max()) if class0.any() else 0
    nfmax = int(np.abs(Ci - Oi)[notfog].max()) if notfog.any() else 0
    cand_fogmae = float(np.abs(yC - yR)[fog].mean()); live_fogmae = float(np.abs(yL - yR)[fog].mean())
    pct_changed = float((d.max(axis=2) > 0).mean() * 100)
    r = dict(name=name, frame=CAM[i-1].get('frame'), cand_world=cw, cand_full=cf, oldlive_world=lw, oldlive_full=lf, oldoff_world=ow, oldoff_full=of, d_world_vs_olddefault=cw - lw, d_full_vs_olddefault=cf - lf, cand_mae_luma=cml, cand_mae_rgb=cmr, oldlive_mae_luma=lml, oldlive_mae_rgb=lmr, oldoff_mae_luma=oml, oldoff_mae_rgb=omr, cand_fogmae=cand_fogmae, oldlive_fogmae=live_fogmae, fogmax=fogmax, fogmean=fogmean, class1_max=c1max, class0_max=c0max, notfog_vs_off_max=nfmax, pct_changed=pct_changed, fog_px=int(fog.sum()), class0_px=int(class0.sum()))
    rows.append(r)
    for k in keys: agg[k].append(r[k])
    print(f'{name} cand world={cw:.6f} full={cf:.6f} maeL={cml:.3f} maeRGB={cmr:.3f} | oldlive world={lw:.6f} full={lf:.6f} | oldoff world={ow:.6f} | dW={cw-lw:+.6f} dF={cf-lf:+.6f} | fogmax={fogmax} fogmean={fogmean:.3f} c1max={c1max} c0max={c0max} notfog_vs_off_max={nfmax} changed={pct_changed:.2f}%')

def mean(k): return float(np.mean(agg[k]))
summ = dict(mode=MODE, n=18, roi=ROI,
  candidate=dict(world_mean=mean('cand_world'), full_mean=mean('cand_full'), mae_luma=mean('cand_mae_luma'), mae_rgb=mean('cand_mae_rgb'), fogmae=mean('cand_fogmae')),
  oldlive_default_on=dict(world_mean=mean('oldlive_world'), full_mean=mean('oldlive_full'), mae_luma=mean('oldlive_mae_luma'), mae_rgb=mean('oldlive_mae_rgb'), fogmae=mean('oldlive_fogmae')),
  oldoff=dict(world_mean=mean('oldoff_world'), full_mean=mean('oldoff_full'), mae_luma=mean('oldoff_mae_luma'), mae_rgb=mean('oldoff_mae_rgb')),
  vs_oldlive=dict(fog_max_abs=int(max(agg['fogmax'])), fogmax_per_frame=agg['fogmax'], fog_mean_abs=mean('fogmean'), class1_max=int(max(agg['class1_max'])), class0_max=int(max(agg['class0_max'])), notfog_vs_off_max=int(max(agg['notfog_vs_off_max'])), pct_changed_mean=float(np.mean([r['pct_changed'] for r in rows]))),
  vs_olddefault=dict(world_delta_mean=mean('cand_world') - mean('oldlive_world'), full_delta_mean=mean('cand_full') - mean('oldlive_full'), world_up_count=int(sum(r['d_world_vs_olddefault'] > 0 for r in rows)), full_up_count=int(sum(r['d_full_vs_olddefault'] > 0 for r in rows)), cand_world_ge_0499=int(sum(r['cand_world'] >= 0.499 for r in rows))),
  rows=rows)
offdiff = []
for i in range(1, 19):
    p = W / 'shots' / f'{OFFMODE}-hd-{i:02d}.png'
    if not p.exists(): offdiff = None; break
    offdiff.append(int(np.abs(ld(p).astype(np.int16) - ld(OLD / f'defaultoff-hd-{i:02d}.png').astype(np.int16)).max()))
if offdiff is not None:
    summ['fog_off_escape_hatch'] = dict(mode=OFFMODE, max_abs_diff_vs_old_off_shots=int(max(offdiff)), per_frame=offdiff, identical=bool(max(offdiff) == 0))
OUTJ.write_text(json.dumps(summ, indent=1))
print('\nMEANS candidate:', json.dumps(summ['candidate'])); print('MEANS oldlive:', json.dumps(summ['oldlive_default_on'])); print('MEANS oldoff:', json.dumps(summ['oldoff']))
print('vs_oldlive:', json.dumps(summ['vs_oldlive'])); print('vs_olddefault:', json.dumps(summ['vs_olddefault']))
if 'fog_off_escape_hatch' in summ: print('fog-off escape hatch:', json.dumps({k: v for k, v in summ['fog_off_escape_hatch'].items() if k != 'per_frame'}))
print('->', OUTJ)
