#!/usr/bin/env python3
"""W1-FOG-FAST visual scoring (official verification/pixel-baseline/measure_ssim.py, 18 refs).
Compares candidate shots (fastlive-*) with off baseline (base18-*) and old JS-loop live shots (liveunion-*) from
work/w1-visibility/shots, plus pixel-level delta between candidate and old loop and formula replay."""
import json, sys, hashlib
from pathlib import Path
import numpy as np
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0, str(ROOT / 'verification/pixel-baseline')); import measure_ssim as ms
W = Path(__file__).resolve().parent.parent
SH = W / 'shots'; OLD = ROOT / 'playback/game-ui/work/w1-visibility/shots'; ROI = (340, 100, 1530, 940); x0, y0, x1, y1 = ROI
cams = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
def rgb(p): return ms.load_rgb_1920x1080(str(p))
refs = {r['id']: rgb(ROOT / 'playback/reference' / r['path']) for r in cams}
def path_for(m, i):
    p = SH / f'{m}-hd-{i}.png'
    return p if p.exists() else OLD / f'{m}-hd-{i}.png'
MODES = [m for m in sys.argv[1:]] or ['base18', 'fastlive', 'liveunion']
res = {}
for m in MODES:
    per = []
    for r in cams:
        i = r['id']; A = refs[i]; B = rgb(path_for(m, i)); yA = ms.rgb_to_luma(A); yB = ms.rgb_to_luma(B)
        per.append(dict(id=i, camera=r['camera'], world=float(ms.mean_ssim_luma(yA[y0:y1, x0:x1], yB[y0:y1, x0:x1])), full=float(ms.mean_ssim_luma(yA, yB)),
                        mae_luma=float(np.abs(yA[y0:y1, x0:x1] - yB[y0:y1, x0:x1]).mean()),
                        mae_rgb=float(np.abs(A[y0:y1, x0:x1].astype(np.float32) - B[y0:y1, x0:x1].astype(np.float32)).mean())))
    res[m] = per
b = res.get('base18') or res[MODES[0]]
print('mode        world_mean  dWorld_vs_off  dMin      n+  full_mean  mae_luma mae_rgb')
summary = {}
for m in MODES:
    per = res[m]; wm = float(np.mean([p['world'] for p in per])); fm = float(np.mean([p['full'] for p in per])); ds = [p['world'] - q['world'] for p, q in zip(per, b)]
    summary[m] = dict(world=wm, full=fm, mae_luma=float(np.mean([p['mae_luma'] for p in per])), mae_rgb=float(np.mean([p['mae_rgb'] for p in per])), delta_world=float(np.mean(ds)), delta_min=float(np.min(ds)), n_pos=int(sum(d > 0 for d in ds)))
    s = summary[m]; print(f"{m:11s} {wm:.6f} {s['delta_world']:+.6f} {s['delta_min']:+.6f} {s['n_pos']:2d}  {fm:.6f} {s['mae_luma']:.3f} {s['mae_rgb']:.3f}")
out = dict(summary=summary, per_frame=res)

# pixel delta candidate vs old JS loop (if both present)
if 'fastlive' in MODES and 'liveunion' in MODES:
    print('\nFAST vs OLD-LOOP pixel delta (full 1920x1080, per frame):')
    delta = {}
    for r in cams:
        i = r['id']; A = rgb(path_for('liveunion', i)); B = rgb(path_for('fastlive', i)); ad = np.abs(A.astype(np.int16) - B.astype(np.int16))
        ch = ad.max(axis=2); changed = ch > 0
        roi = ch[y0:y1, x0:x1]
        delta[i] = dict(changed_px=int(changed.sum()), changed_frac=float(changed.mean()), max_abs=int(ad.max()), mean_abs_changed=float(ad[changed].mean()) if changed.any() else 0.0,
                        roi_changed_px=int((roi > 0).sum()), roi_max=int(roi.max()), roi_mae=float(ad[y0:y1, x0:x1].mean()), full_mae=float(ad.mean()),
                        hist_ge2=int((roi >= 2).sum()), hist_ge8=int((roi >= 8).sum()))
    for i, d in delta.items(): print(f"  {i}: changed_px={d['changed_px']} ({100*d['changed_frac']:.2f}%) max_abs={d['max_abs']} mean|d|_changed={d['mean_abs_changed']:.3f} roi_mae={d['roi_mae']:.4f} roi>=2:{d['hist_ge2']} roi>=8:{d['hist_ge8']} roi_max={d['roi_max']}")
    out['fast_vs_oldloop'] = delta
    # where are the changed pixels? count classes predicted by replay
    rawp = ROOT / 'playback/game-ui/work/w1-visibility/visibility_grids_raw.npz'
    if rawp.exists():
        raw = np.load(rawp); specs = json.load(open(W / 'scripts/specs18.json')); sp = {s['name'].split('-')[1]: s for s in specs}
        formula = {}
        for r in cams:
            i = r['id']; s = sp[i]; A = rgb(path_for('base18', i)).astype(np.float32); B = rgb(path_for('fastlive', i)).astype(np.float32)
            yy, xx = np.mgrid[0:1080, 0:1920]; U = (xx + 0.5 - 960) / (48 * s['s']) + s['u']; V = (yy + 0.5 - 540) / (48 * s['s']) + s['v']; tx = np.floor(U / 2 - V).astype(int); ty = np.floor(U / 2 + V).astype(int)
            g = raw[f"{i}_union"]; ok = (tx >= 0) & (tx < 120) & (ty >= 0) & (ty < 120); c = np.zeros((1080, 1920), np.uint8); c[ok] = g[ty[ok], tx[ok]]
            pred = A.copy(); mm = c == 1; pred[mm] *= np.array([.75, .67, .58], np.float32); m0 = c == 0; pred[m0] = np.array([8, 4, 0], np.float32)
            se = np.abs(B - pred); roi = se[y0:y1, x0:x1]; m = (c == 1); m0 = (c == 0)
            # candidate is expected to differ from float formula by <=1; check diff against base off for class 1 (dim) and class 0
            d = np.abs(B - A).max(axis=2)
            formula[i] = dict(formula_match_le1_roi=float((roi.max(axis=2) <= 1.01).mean()), formula_max_roi=float(roi.max()), formula_mean_roi=float(roi.mean()),
                              dim_px=int(m.sum()), dim_diff_min=float((B[m] - A[m]).min()), dim_diff_max=float((B[m] - A[m]).max()), dim_mean_abs=float(np.abs(B[m] - A[m]).mean()),
                              dark_px=int(m0.sum()), dark_max_abs_roi=float(se[y0:y1, x0:x1][m0[y0:y1, x0:x1]].max()) if (m0[y0:y1, x0:x1]).any() else 0.0,
                              untouched_nonfog_max=int(d[(c == 2) & (np.indices((1080, 1920))[0] < 1080)].max()) if (c == 2).any() else 0)
        for i, f in formula.items(): print(f"  {i}: formula<=1 roi={100*f['formula_match_le1_roi']:.3f}% max={f['formula_max_roi']:.1f} mean={f['formula_mean_roi']:.4f} dim_px={f['dim_px']} dim_delta=[{f['dim_diff_min']:.1f},{f['dim_diff_max']:.1f}] dim_mae={f['dim_mean_abs']:.3f} dark_max_roi={f['dark_max_abs_roi']}")
        out['formula_replay'] = formula
# DOM-strip identity: candidate vs old loop outside world ROI must be byte/pixel identical
if 'fastlive' in MODES and 'liveunion' in MODES:
    print('\nDOM strips / outside-ROI pixel identity fastlive vs liveunion:')
    ds = {}
    for r in cams:
        i = r['id']; A = rgb(path_for('liveunion', i)); B = rgb(path_for('fastlive', i)); ad = np.abs(A.astype(np.int16) - B.astype(np.int16))
        outside = ad.copy(); outside[y0:y1, x0:x1] = 0
        ds[i] = dict(outside_changed_px=int((outside.max(axis=2) > 0).sum()), outside_max=int(outside.max()), top_strip_max=int(ad[0:60].max()), left_max=int(ad[60:1080, 0:330].max()), right_max=int(ad[60:1080, 1540:1920].max()))
        print(f"  {i}: outside_changed={ds[i]['outside_changed_px']} outside_max={ds[i]['outside_max']} top={ds[i]['top_strip_max']} left={ds[i]['left_max']} right={ds[i]['right_max']}")
    out['dom_strips'] = ds
(W / 'results').mkdir(exist_ok=True)
(W / 'results' / 'visual-fast.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('wrote results/visual-fast.json')
