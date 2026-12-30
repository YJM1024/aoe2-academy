#!/usr/bin/env python3
"""W5: score the 18 static reference cams captured from the FINAL default viewer (no query params)
against the official reference frames with the official measure_ssim.py, and compare per-frame
with the latest W1 live baseline (work/w1-gap-2026-12-22/live-ab.json, base variant).

Usage: w5_score_live18.py [--shots DIR] [--baseline PATH] [--json OUT]
"""
import argparse, json, sys
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

HERE = Path(__file__).resolve().parent.parent
ROI = (340, 100, 1530, 940)
x0, y0, x1, y1 = ROI
TARGET_WORLD = 0.468311
TARGET_FULL = 0.465240

ap = argparse.ArgumentParser()
ap.add_argument('--shots', default=str(HERE / 'shots/live18'))
ap.add_argument('--baseline', default=str(ROOT / 'playback/game-ui/work/w1-gap-2026-12-22/live-ab.json'))
ap.add_argument('--cameras', default=str(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))
ap.add_argument('--report', default=str(HERE / 'results/live18-capture-report.json'))
ap.add_argument('--json', default=str(HERE / 'results/live18-score.json'))
a = ap.parse_args()
SH = Path(a.shots)

cams = json.loads(Path(a.cameras).read_text())['references'][:18]
base = json.loads(Path(a.baseline).read_text())['per_frame']['base']
base_by_id = {p['id']: p for p in base}

def rgb(p):
    return ms.load_rgb_1920x1080(str(p))

refs = {r['id']: rgb(ROOT / 'playback/reference' / r['path']) for r in cams}
per = []
missing = []
for r in cams:
    i = r['id']
    cand = SH / f'base-hd-{i}.png'
    if not cand.exists():
        missing.append(i)
        continue
    A = refs[i]
    B = rgb(cand)
    yA = ms.rgb_to_luma(A)
    yB = ms.rgb_to_luma(B)
    row = dict(id=i, camera=r['camera'], frame=r['frame'], file=cand.name,
               world=float(ms.mean_ssim_luma(yA[y0:y1, x0:x1], yB[y0:y1, x0:x1])),
               full=float(ms.mean_ssim_luma(yA, yB)),
               mae_luma=float(np.abs(yA[y0:y1, x0:x1] - yB[y0:y1, x0:x1]).mean()),
               mae_rgb=float(np.abs(A[y0:y1, x0:x1].astype(np.float32) - B[y0:y1, x0:x1]).mean()))
    b = base_by_id.get(i)
    if b:
        row['baseline_world'] = b['world']
        row['baseline_full'] = b['full']
        row['delta_world'] = row['world'] - b['world']
        row['delta_full'] = row['full'] - b['full']
    per.append(row)

if missing:
    print('MISSING:', missing)

wm = float(np.mean([p['world'] for p in per])) if per else float('nan')
fm = float(np.mean([p['full'] for p in per])) if per else float('nan')
deltas_w = [p.get('delta_world') for p in per if p.get('delta_world') is not None]
deltas_f = [p.get('delta_full') for p in per if p.get('delta_full') is not None]
summary = dict(
    generatedAt=__import__('datetime').datetime.now().astimezone().isoformat(),
    n=len(per), missing=missing,
    world_mean=wm, full_mean=fm,
    target_world=TARGET_WORLD, target_full=TARGET_FULL,
    delta_world_vs_target=wm - TARGET_WORLD, delta_full_vs_target=fm - TARGET_FULL,
    mae_luma_mean=float(np.mean([p['mae_luma'] for p in per])) if per else None,
    mae_rgb_mean=float(np.mean([p['mae_rgb'] for p in per])) if per else None,
    max_abs_delta_world_vs_baseline=float(max(abs(d) for d in deltas_w)) if deltas_w else None,
    max_abs_delta_full_vs_baseline=float(max(abs(d) for d in deltas_f)) if deltas_f else None,
    all_within_1e_5_of_baseline=bool(deltas_w and all(abs(d) <= 1e-5 for d in deltas_w) and all(abs(d) <= 1e-5 for d in deltas_f)),
    all_within_5e_4_of_target=bool(abs(wm - TARGET_WORLD) <= 5e-4 and abs(fm - TARGET_FULL) <= 5e-4),
)
cap = None
if Path(a.report).exists():
    rj = json.loads(Path(a.report).read_text())
    cap = dict(url=rj.get('url'), origin=rj.get('origin'), at=rj.get('at'), shots=len(rj.get('out', [])),
               errors=rj.get('errors'), pageErrors=[o['name'] for o in rj.get('out', []) if o.get('pageErrors')],
               frames=[dict(name=o['name'], frame=o['frame'], renders=o.get('renders'), sha256=o.get('sha256')) for o in rj.get('out', [])])
out = dict(schema='aoe-w5-live18-score/1', summary=summary, capture=cap, per_frame=per,
           note='FINAL default viewer (no query); official measure_ssim.py; world ROI = (340,100)-(1530,940); baseline = W1 live-ab.json per_frame.base')
Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('n', len(per), 'world_mean %.6f' % wm, 'full_mean %.6f' % fm)
print('vs target: dWorld %+.6f dFull %+.6f' % (wm - TARGET_WORLD, fm - TARGET_FULL))
print('vs baseline: max|dWorld|', summary['max_abs_delta_world_vs_baseline'], 'max|dFull|', summary['max_abs_delta_full_vs_baseline'])
print('per frame:')
for p in per:
    print(' ', p['id'], p['camera'], 'world %.6f full %.6f' % (p['world'], p['full']), 'dW %+.6f dF %+.6f' % (p.get('delta_world', float('nan')), p.get('delta_full', float('nan'))))
print('wrote', a.json)
