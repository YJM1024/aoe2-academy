#!/usr/bin/env python3
"""R10: score the 18 static reference cams captured from the NEW default viewer (d5d68549, no query)
against the official reference frames with official measure_ssim.py, and compare per-frame with
W1's R9 fogfold-only candidate (gpu18-fogfold-score.json) and with R7 419 base (gpu18-t3-score.json).

Usage: score_live18_r10.py [--shots DIR] [--json OUT]
"""
import argparse, json, sys, hashlib, datetime
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

HERE = Path(__file__).resolve().parent.parent
WG = ROOT / 'playback/game-ui/work/w1-world-gpu'
ROI = (340, 100, 1530, 940)
x0, y0, x1, y1 = ROI

ap = argparse.ArgumentParser()
ap.add_argument('--shots', default=str(HERE / 'shots/live18'))
ap.add_argument('--cameras', default=str(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))
ap.add_argument('--report', default=str(HERE / 'live-base-report.json'))
ap.add_argument('--json', default=str(HERE / 'results/live18-score.json'))
a = ap.parse_args()
SH = Path(a.shots)
cams = json.loads(Path(a.cameras).read_text())['references'][:18]
fog = json.loads((WG / 'results/gpu18-fogfold-score.json').read_text())
t3 = json.loads((WG / 'results/gpu18-t3-score.json').read_text())

def rgb(p):
    return ms.load_rgb_1920x1080(str(p))
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

refs = {r['id']: rgb(ROOT / 'playback/reference' / r['path']) for r in cams}
per = []
missing = []
for idx, r in enumerate(cams):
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
               mae_rgb=float(np.abs(A[y0:y1, x0:x1].astype(np.float32) - B[y0:y1, x0:x1].astype(np.float32)).mean()),
               sha256=sha(cand))
    # W1 R9 fogfold-only candidate (same camera order)
    row['fogfold_world'] = float(fog['world'][idx]); row['fogfold_full'] = float(fog['full'][idx])
    row['delta_world_vs_fogfold'] = row['world'] - row['fogfold_world']
    row['delta_full_vs_fogfold'] = row['full'] - row['fogfold_full']
    row['r7_419_world'] = float(t3['base_world'][idx]); row['r7_419_full'] = float(t3['base_full'][idx])
    row['delta_world_vs_r7_419'] = row['world'] - row['r7_419_world']
    row['delta_full_vs_r7_419'] = row['full'] - row['r7_419_full']
    gpf = WG / 'shots18' / f'gpf-hd-{i}.png'
    row['equals_w1_fogfold_shot'] = bool(gpf.exists() and sha(gpf) == row['sha256'])
    per.append(row)

if missing:
    print('MISSING:', missing)
wm = float(np.mean([p['world'] for p in per])) if per else float('nan')
fm = float(np.mean([p['full'] for p in per])) if per else float('nan')
dw = [p['delta_world_vs_fogfold'] for p in per]
df = [p['delta_full_vs_fogfold'] for p in per]
summary = dict(
    generatedAt=datetime.datetime.now().astimezone().isoformat(),
    n=len(per), missing=missing, world_mean=wm, full_mean=fm,
    world_min=float(min(p['world'] for p in per)) if per else None,
    world_max=float(max(p['world'] for p in per)) if per else None,
    full_min=float(min(p['full'] for p in per)) if per else None,
    full_max=float(max(p['full'] for p in per)) if per else None,
    mae_luma_mean=float(np.mean([p['mae_luma'] for p in per])) if per else None,
    mae_rgb_mean=float(np.mean([p['mae_rgb'] for p in per])) if per else None,
    fogfold_world_mean=float(np.mean(fog['world'])), fogfold_full_mean=float(np.mean(fog['full'])),
    r7_419_world_mean=float(np.mean(t3['base_world'])), r7_419_full_mean=float(np.mean(t3['base_full'])),
    mean_delta_world_vs_fogfold=float(np.mean(dw)) if dw else None,
    mean_delta_full_vs_fogfold=float(np.mean(df)) if df else None,
    max_abs_delta_world_vs_fogfold=float(max(abs(d) for d in dw)) if dw else None,
    max_abs_delta_full_vs_fogfold=float(max(abs(d) for d in df)) if df else None,
    all_within_1e_6_of_fogfold=bool(dw and all(abs(d) <= 1e-6 for d in dw) and all(abs(d) <= 1e-6 for d in df)),
    equals_w1_fogfold_shot_count=int(sum(1 for p in per if p['equals_w1_fogfold_shot'])),
    all_positive_vs_r7_419_world=bool(per and all(p['delta_world_vs_r7_419'] > 0 for p in per)),
    count_ge_098_world=int(sum(1 for p in per if p['world'] >= 0.98)),
    count_ge_098_full=int(sum(1 for p in per if p['full'] >= 0.98)),
)
cap = None
if Path(a.report).exists():
    rj = json.loads(Path(a.report).read_text())
    cap = dict(url=rj.get('url'), origin=rj.get('origin'), at=rj.get('at'), shots=len(rj.get('out', [])),
               errors=rj.get('errors'), pageErrors=[o['name'] for o in rj.get('out', []) if o.get('pageErrors')],
               frames=[dict(name=o['name'], frame=o['frame'], sha256=o.get('sha256')) for o in rj.get('out', [])])
out = dict(schema='aoe-w5-r10-live18-score/1', summary=summary, capture=cap, per_frame=per,
           note='R10 NEW default viewer d5d68549 (no query, 54420); official measure_ssim.py; world ROI=(340,100)-(1530,940); refs=engine-spec/camera/reference-cameras.json first 18; comparators W1 R9 fogfold-only + R7 419 base.')
Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('n', len(per), 'world_mean %.6f' % wm, 'full_mean %.6f' % fm)
print('fogfold world %.6f full %.6f; delta %+.6f %+.6f' % (summary['fogfold_world_mean'], summary['fogfold_full_mean'], summary['mean_delta_world_vs_fogfold'], summary['mean_delta_full_vs_fogfold']))
print('r7_419 world %.6f full %.6f' % (summary['r7_419_world_mean'], summary['r7_419_full_mean']))
print('equals_w1_fogfold_shot_count', summary['equals_w1_fogfold_shot_count'], 'all_positive_vs_r7_419_world', summary['all_positive_vs_r7_419_world'], 'ge098 world/full', summary['count_ge_098_world'], summary['count_ge_098_full'])
for p in per:
    print(' ', p['id'], 'world %.6f full %.6f' % (p['world'], p['full']), 'dWfog %+.6f dFfog %+.6f' % (p['delta_world_vs_fogfold'], p['delta_full_vs_fogfold']), 'sameShot', p['equals_w1_fogfold_shot'])
print('wrote', a.json)
