#!/usr/bin/env python3
"""W5-R16 gate: locality + HUD/minimap invariance of candidate 18-frame shots vs frozen c6b32502 baseline shots.
Also explains the one frame (08) where the fresh candidate retake differs from R15's stored oogfix capture."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
W = Path(__file__).resolve().parents[1]
BASE = W.parent / 'w5-r14-hudnext' / 'shots' / 'live18'
CAND = W / 'shots' / 'live18-oogfix'
R15 = W.parent / 'w1-r15-world-probe' / 'shots' / 'oogfix'
ROIS = [
    ('topbar', 0, 0, 1920, 48), ('top_resources', 0, 0, 690, 48), ('top_age_time', 690, 0, 1600, 48),
    ('top_buttons', 1600, 0, 1920, 48), ('topleft_idleicons', 0, 48, 360, 122), ('topleft_log', 0, 150, 336, 560),
    ('bottomleft_controls', 0, 884, 256, 1080), ('bottomcenter_panel', 256, 884, 900, 1080),
    ('bottom_bar', 900, 1034, 1500, 1080), ('playerlist_right', 1560, 684, 1916, 892),
    ('minimap', 1500, 894, 1920, 1080), ('world_roi', 340, 100, 1530, 940),
]
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)
def diffstats(a, b):
    d = np.abs(a - b).max(axis=2)
    ys, xs = np.nonzero(d)
    per = {}
    for n, x0, y0, x1, y1 in ROIS:
        per[n] = int((d[y0:y1, x0:x1] > 0).sum())
    out = {'changed_px': int(len(xs)), 'max_channel_diff': int(d.max()),
           'bbox': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None,
           'per_roi_changed_px': {k: v for k, v in per.items() if v}}
    return out
res = {'schema': 'aoe-w5-r16-locality/1', 'baseline_dir': str(BASE), 'candidate_dir': str(CAND), 'frames': []}
for i in range(1, 19):
    n = f'{i:02d}'
    A = load(BASE / f'default-hd-{n}.png'); B = load(CAND / f'oogfix-hd-{n}.png')
    r = {'id': i, 'candidate_vs_baseline': diffstats(A, B)}
    # exact equality of HUD DOM? Pixels outside world_roi:
    d = np.abs(A - B).max(axis=2)
    r['outside_world_roi_changed_px'] = int(d.sum() - d[100:940, 340:1530].sum()) if False else int((d > 0).sum() - (d[100:940, 340:1530] > 0).sum())
    # minimap ROI excluding the 30x46 overlap with world_roi
    mm = d[894:1080, 1500:1920].copy(); mm[0:46, 0:30] = 0
    r['minimap_roi_excl_world_overlap_changed_px'] = int((mm > 0).sum())
    r['minimap_roi_changed_px_in_world_overlap'] = int((d[894:940, 1500:1530] > 0).sum())
    # R15 stored capture vs baseline and vs our fresh capture
    R = load(R15 / f'oogfix-hd-{n}.png')
    r['fresh_vs_r15stored'] = diffstats(B, R)
    r['r15stored_vs_baseline'] = diffstats(A, R)
    res['frames'].append(r)
def total(key):
    return sum(f[key]['changed_px'] for f in res['frames'])
res['summary'] = {
    'frames': 18,
    'changed_px_total': total('candidate_vs_baseline'),
    'frames_zero_diff_hud_minimap_outside_world': sum(1 for f in res['frames'] if f['outside_world_roi_changed_px'] == 0),
    'outside_world_roi_changed_px_total': sum(f['outside_world_roi_changed_px'] for f in res['frames']),
    'minimap_roi_excl_overlap_changed_px_total': sum(f['minimap_roi_excl_world_overlap_changed_px'] for f in res['frames']),
    'minimap_roi_changed_px_total_incl_overlap': sum(f['candidate_vs_baseline']['per_roi_changed_px'].get('minimap', 0) for f in res['frames']),
    'hud_roi_changed_px_total': sum(v for f in res['frames'] for k, v in f['candidate_vs_baseline']['per_roi_changed_px'].items() if k != 'world_roi'),
    'fresh_vs_r15stored_changed_frames': [f['id'] for f in res['frames'] if f['fresh_vs_r15stored']['changed_px'] > 0],
    'fresh_vs_r15stored_changed_px_total': total('fresh_vs_r15stored'),
    'r15stored_vs_baseline_changed_px_total': total('r15stored_vs_baseline'),
}
json.dump(res, open(W / 'results' / 'locality-oogfix.json', 'w'), indent=1)
print('SUMMARY', json.dumps(res['summary']))
for f in res['frames']:
    c = f['candidate_vs_baseline']; fr = f['fresh_vs_r15stored']
    print(f"{f['id']:02d} cand-vs-base changed={c['changed_px']:7d} bbox={c['bbox']} perROI={c['per_roi_changed_px']} outside_world={f['outside_world_roi_changed_px']} mm_excl={f['minimap_roi_excl_world_overlap_changed_px']} mm_overlap={f['minimap_roi_changed_px_in_world_overlap']} fresh-vs-r15stored={fr['changed_px']} bbox={fr['bbox']} maxdiff={fr['max_channel_diff']}")
