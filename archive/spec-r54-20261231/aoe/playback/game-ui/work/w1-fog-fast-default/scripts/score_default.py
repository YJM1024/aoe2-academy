#!/usr/bin/env python3
"""W1-FOG-FAST-DEFAULT visual acceptance (same official verification/pixel-baseline/measure_ssim.py, 18 refs, ROI 340,100-1530,940).

New shots (work/w1-fog-fast-default/shots):
  defaultlive     = candidate, NO query (default-on live)            -> must match phase-1 fastlive (?fog=live) byte-for-byte
  defaultexplicit = candidate, ?fog=live                             -> must equal defaultlive
  defaultoff      = candidate, ?fog=off                              -> must equal base18 / phase-1 fastoff
  defaultlegacy   = candidate, ?fog=legacy                           -> must equal base18
  defaultfit      = candidate, ?fog=fit                              -> must equal phase-1 fastfit
  defaultp1       = candidate, ?fogp=p1 (no fog param -> default live + policy p1) -> near old JS-loop livep1 (<=1 LSB)
References: work/w1-fog-fast/shots (fastlive/fastoff/fastfit) and work/w1-visibility/shots (base18/liveunion/livep1/fogfit).
Writes results/visual-default.json and prints tables.
"""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms  # noqa: E402
W = Path(__file__).resolve().parent.parent
SH = W / 'shots'
OLD = ROOT / 'playback/game-ui/work/w1-visibility/shots'
FAST = ROOT / 'playback/game-ui/work/w1-fog-fast/shots'
ROI = (340, 100, 1530, 940)
x0, y0, x1, y1 = ROI
cams = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]


def rgb(p):
    return ms.load_rgb_1920x1080(str(p))


def path_for(m, i):
    for d in (SH, FAST, OLD):
        p = d / f'{m}-hd-{i}.png'
        if p.exists():
            return p
    raise FileNotFoundError(m, i)


refs = {r['id']: rgb(ROOT / 'playback/reference' / r['path']) for r in cams}
MODES = ['base18', 'liveunion', 'fogfit', 'livep1', 'fastlive', 'defaultlive', 'defaultexplicit', 'defaultoff', 'defaultlegacy', 'defaultfit', 'defaultp1']
res = {}
for m in MODES:
    per = []
    for r in cams:
        i = r['id']; A = refs[i]; pa = path_for(m, i); B = rgb(pa); yA = ms.rgb_to_luma(A); yB = ms.rgb_to_luma(B)
        per.append(dict(id=i, camera=r['camera'], file=str(pa), sha256=hashlib.sha256(pa.read_bytes()).hexdigest(),
                        world=float(ms.mean_ssim_luma(yA[y0:y1, x0:x1], yB[y0:y1, x0:x1])), full=float(ms.mean_ssim_luma(yA, yB)),
                        mae_luma=float(np.abs(yA[y0:y1, x0:x1] - yB[y0:y1, x0:x1]).mean()),
                        mae_rgb=float(np.abs(A[y0:y1, x0:x1].astype(np.float32) - B[y0:y1, x0:x1].astype(np.float32)).mean())))
    res[m] = per

b = res['base18']
print('mode              world_mean  dWorld_vs_off  dMin      n+  full_mean  dFull_vs_off  mae_luma  mae_rgb')
summary = {}
for m in MODES:
    per = res[m]; wm = float(np.mean([p['world'] for p in per])); fm = float(np.mean([p['full'] for p in per]))
    ds = [p['world'] - q['world'] for p, q in zip(per, b)]; fs = [p['full'] - q['full'] for p, q in zip(per, b)]
    summary[m] = dict(world=wm, full=fm, delta_world=float(np.mean(ds)), delta_min=float(np.min(ds)),
                      n_pos=int(sum(d > 0 for d in ds)), full_delta=float(np.mean(fs)), full_delta_min=float(np.min(fs)), n_pos_full=int(sum(d > 0 for d in fs)),
                      mae_luma=float(np.mean([p['mae_luma'] for p in per])), mae_rgb=float(np.mean([p['mae_rgb'] for p in per])))
    s = summary[m]
    print(f"{m:17s} {wm:.6f}  {s['delta_world']:+.6f}        {s['delta_min']:+.6f}  {s['n_pos']:2d}  {fm:.6f}  {s['full_delta']:+.6f}      {s['mae_luma']:.3f}    {s['mae_rgb']:.3f}")


def pair_delta(am, bm):
    per = {}; eq = 0; changed_total = 0
    for r in cams:
        i = r['id']; pa = path_for(am, i); pb = path_for(bm, i)
        se = pa.read_bytes() == pb.read_bytes()
        A = rgb(pa); B = rgb(pb); ad = np.abs(A.astype(np.int16) - B.astype(np.int16)); ch = ad.max(axis=2)
        roi = ad[y0:y1, x0:x1]
        d = dict(sha_equal=bool(se), max_abs=int(ad.max()), roi_max_abs=int(roi.max()), mean_abs=float(ad.mean()), roi_mean_abs=float(roi.mean()),
                 changed_px=int((ch > 0).sum()), changed_frac=float((ch > 0).mean()), roi_ge2=int((roi.max(axis=2) >= 2).sum()))
        per[i] = d; eq += int(se); changed_total += d['changed_px']
    agg = dict(frames=len(cams), sha_equal_frames=eq, max_abs=int(max(v['max_abs'] for v in per.values())),
               max_roi_abs=int(max(v['roi_max_abs'] for v in per.values())), mean_abs=float(np.mean([v['mean_abs'] for v in per.values()])),
               total_changed_px=int(changed_total), max_changed_px=int(max(v['changed_px'] for v in per.values())),
               total_roi_ge2=int(sum(v['roi_ge2'] for v in per.values())))
    return dict(a=am, b=bm, aggregate=agg, per_frame=per)


PAIRS = [
    ('defaultlive', 'fastlive', 'expect identical: default-on == phase-1 ?fog=live'),
    ('defaultexplicit', 'defaultlive', 'expect identical: ?fog=live == no query'),
    ('defaultlive', 'liveunion', 'expect <=1 LSB: default-on vs old JS loop live'),
    ('defaultlive', 'base18', 'expect differs: fog applied by default'),
    ('defaultoff', 'base18', 'expect identical: ?fog=off == off baseline'),
    ('defaultoff', 'fastoff', 'expect identical: ?fog=off == phase-1 candidate off'),
    ('defaultlegacy', 'base18', 'expect identical: ?fog=legacy == off baseline'),
    ('defaultfit', 'fastfit', 'expect identical: ?fog=fit == phase-1 fit'),
    ('defaultfit', 'fogfit', 'expect <=1 LSB: ?fog=fit vs old JS loop fit'),
    ('defaultp1', 'livep1', 'expect <=1 LSB: default live + ?fogp=p1 vs old JS loop p1'),
    ('defaultp1', 'liveunion', 'expect differs: p1 policy active'),
    ('defaultp1', 'defaultlive', 'expect differs: p1 policy active'),
    ('fastlive', 'liveunion', 'sanity: phase-1 candidate vs old JS loop live'),
]
print('\nPAIR DELTAS (full 1920x1080):')
pairs = {}
for am, bm, note in PAIRS:
    p = pair_delta(am, bm); p['note'] = note; pairs[f'{am}__vs__{bm}'] = p; a = p['aggregate']
    print(f"  {am:16s} vs {bm:12s} shaEq={a['sha_equal_frames']:2d}/18 max_abs={a['max_abs']} max_roi={a['max_roi_abs']} mean_abs={a['mean_abs']:.4f} changed_px_total={a['total_changed_px']} max_changed_px={a['max_changed_px']} roi_ge2={a['total_roi_ge2']}  [{note}]")

out = dict(summary=summary, per_frame=res, pairs=pairs)
(W / 'results').mkdir(exist_ok=True)
(W / 'results' / 'visual-default.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('\nwrote results/visual-default.json')
