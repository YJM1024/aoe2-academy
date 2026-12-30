#!/usr/bin/env python3
"""W5-R22 HUD gate pixel/quality scoring (same ROI defs + official measure_ssim as R19 hud_score.py).
Inputs : shots/anchors-{base,none,r19c}/hd-XX.png, results/anchors-{base,none,r19c}.json
Outputs: results/pixel-r22.json, results/gate-pixel.json (P1/P2/P3 verdicts per prereg/PREREG.md)
"""
import json, sys, argparse, hashlib
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
W = ROOT / 'playback/game-ui/work/w5-r22-hud-gate'
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

LABELS = ['base', 'none', 'r19c']
ROIS = [
    ('topbar', 0, 0, 1920, 48), ('top_resources', 0, 0, 690, 48), ('top_age_time', 690, 0, 1600, 48),
    ('top_buttons', 1600, 0, 1920, 48), ('topleft_idleicons', 0, 48, 360, 122), ('topleft_log', 0, 150, 336, 560),
    ('bottomleft_controls', 0, 884, 256, 1080), ('bottomcenter_panel', 256, 884, 900, 1080),
    ('bottom_bar', 900, 1034, 1500, 1080), ('playerlist_right', 1560, 684, 1916, 892),
    ('minimap', 1500, 894, 1920, 1080), ('world_roi', 340, 100, 1530, 940),
]
HUD_ROIS = [r[0] for r in ROIS if r[0] not in ('world_roi', 'top_resources', 'top_age_time', 'top_buttons')]
HUD_MASK = np.zeros((1080, 1920), bool)
for _n, _x0, _y0, _x1, _y1 in ROIS:
    if _n in HUD_ROIS:
        HUD_MASK[_y0:_y1, _x0:_x1] = True
HUD_AREA = int(HUD_MASK.sum())

def rgb_ssim(a, b):
    return float(np.mean([ms.mean_ssim_luma(a[..., c].astype(np.float64), b[..., c].astype(np.float64)) for c in range(3)]))

def metrics(A, B, box):
    x0, y0, x1, y1 = box; a = A[y0:y1, x0:x1]; b = B[y0:y1, x0:x1]; ya = ms.rgb_to_luma(a); yb = ms.rgb_to_luma(b)
    return dict(luma_ssim=float(ms.mean_ssim_luma(ya, yb)), rgb_ssim=rgb_ssim(a, b), mae_luma=float(np.abs(ya - yb).mean()),
                mae_rgb=float(np.abs(a.astype(np.float64) - b.astype(np.float64)).mean()), area=int((x1 - x0) * (y1 - y0)))

def union(row):
    area = sum(row['rois'][n]['area'] for n in HUD_ROIS)
    return dict(luma_ssim=float(sum(row['rois'][n]['luma_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                rgb_ssim=float(sum(row['rois'][n]['rgb_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_luma=float(sum(row['rois'][n]['mae_luma'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_rgb=float(sum(row['rois'][n]['mae_rgb'] * row['rois'][n]['area'] for n in HUD_ROIS) / area), area=area)

def diffinfo(A, B):
    """A,B uint8 RGB. Full diff stats + outside-HUD magnitude buckets."""
    ai = A.astype(np.int16); bi = B.astype(np.int16)
    d = np.abs(ai - bi).max(axis=2)
    ys, xs = np.nonzero(d > 0)
    out = dict(changed_px=int(len(xs)), outside_hud_gt2=int(((d > 2) & ~HUD_MASK).sum()), outside_hud_le2=int(((d > 0) & (d <= 2) & ~HUD_MASK).sum()),
               world_gt2=int((d[100:940, 340:1530] > 2).sum()), world_le2=int(((d[100:940, 340:1530] > 0) & (d[100:940, 340:1530] <= 2)).sum()),
               max_channel_diff=int(d.max()) if len(xs) else 0, mean_abs_rgb=float(np.abs(ai.astype(np.float64) - bi.astype(np.float64)).mean()))
    out['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None
    out['per_roi_changed_px'] = {n: int((d[y0:y1, x0:x1] > 0).sum()) for n, x0, y0, x1, y1 in ROIS if int((d[y0:y1, x0:x1] > 0).sum())}
    out['hist_by_maxdiff'] = {str(k): int((d == k).sum()) for k in range(1, min(int(d.max()), 30) + 1) if int((d == k).sum())} if len(xs) else {}
    return out

def load_variant(label):
    d = W / 'shots' / ('anchors-' + label)
    imgs = {}
    for i in range(1, 19):
        p = d / f'hd-{i:02d}.png'
        if not p.exists():
            raise SystemExit(f'missing shot {p}')
        imgs[f'{i:02d}'] = ms.load_rgb_1920x1080(str(p))
        assert imgs[f'{i:02d}'].shape == (1080, 1920, 3), imgs[f'{i:02d}'].shape
    rep = json.loads((W / 'results' / f'anchors-{label}.json').read_text())
    return imgs, rep

def score(refs, imgs, rep):
    rows = []
    byname = {a['name']: a for a in rep['anchors']}
    for r in refs:
        i = r['id']; hid = 'hd-' + i
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        B = imgs[i]
        row = dict(id=i, rois={})
        for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
        row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row)
        a = byname.get(hid, {}); m = a.get('main') or {}
        row['state'] = {k: m.get(k) for k in ('frame', 'dataFrame', 'rows', 'selectedId', 'rowPicked', 'mapHash', 'miniHash', 'hudHash', 'sha256')}
        row['anchor_ok'] = a.get('ok'); row['anchor_error'] = a.get('error')
        rows.append(row)
    out = {'n': len(rows), 'summary': {}, 'frames': rows}
    names = [n for n, *_ in ROIS] + ['full', 'hud_union']
    for n in names:
        vals = [f['rois'][n] if n in f['rois'] else f[n] for f in rows]
        out['summary'][n] = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
        out['summary'][n]['luma_min'] = float(min(v['luma_ssim'] for v in vals)); out['summary'][n]['luma_max'] = float(max(v['luma_ssim'] for v in vals))
    return out

def main():
    refs = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    data = {}; reps = {}
    for lab in LABELS:
        data[lab], reps[lab] = load_variant(lab)
    res = {'schema': 'aoe-w5-r22-pixel/1', 'frames': [r['id'] for r in refs], 'anchors': {}, 'scores': {}, 'P1': {}, 'P2': {}, 'P3': {}}
    for lab in LABELS:
        res['anchors'][lab] = {'label': reps[lab].get('label'), 'url': reps[lab].get('url'), 'okCount': reps[lab].get('okCount'), 'fontWait': reps[lab].get('fontWait'),
                               'loadavgAtStart': reps[lab].get('loadavgAtStart'), 'loadavgAtEnd': reps[lab].get('loadavgAtEnd'), 'consoleErrors': len(reps[lab].get('consoleErrors') or []),
                               'appSha256': (reps[lab].get('inputs') or {}).get('appSha256') or (reps[lab].get('inputs') or {}).get('appSha') or None,
                               'inputKeys': sorted((reps[lab].get('inputs') or {}).keys()),
                               'perFrame': [{'name': a['name'], 'ok': a.get('ok'), 'error': a.get('error'), 'frame': (a.get('main') or {}).get('frame'), 'dataFrame': (a.get('main') or {}).get('dataFrame'), 'rows': (a.get('main') or {}).get('rows'), 'elapsedMs': a.get('elapsedMs')} for a in reps[lab]['anchors']]}
        res['scores'][lab] = score(refs, data[lab], reps[lab])
    # deltas vs base
    for lab in ('none', 'r19c'):
        dl = {}
        for n in [x for x, *_ in ROIS] + ['full', 'hud_union']:
            dl[n] = {k: res['scores'][lab]['summary'][n][k] - res['scores']['base']['summary'][n][k] for k in ('luma_ssim', 'rgb_ssim', 'mae_luma')}
        res['scores'][lab]['delta_mean_vs_base'] = dl
    # ---- P1: none == base
    keys = ['frame', 'dataFrame', 'rows', 'selectedId', 'rowPicked', 'mapHash', 'miniHash', 'hudHash']
    p1frames = []
    for r in refs:
        i = r['id']
        sa = res['scores']['base']['frames'][int(i) - 1]['state']; sn = res['scores']['none']['frames'][int(i) - 1]['state']
        diffs = [k for k in keys if sa.get(k) != sn.get(k)]
        di = diffinfo(data['base'][i], data['none'][i])
        ok0 = (di['changed_px'] == 0)
        env_ok = (di['changed_px'] <= 1738 and di['max_channel_diff'] <= 73 and di['bbox'] is not None and di['bbox'][0] >= 274 and di['bbox'][2] <= 307 and di['bbox'][1] >= 931 and di['bbox'][3] <= 1061)
        p1frames.append({'id': i, 'stateDiffs': diffs, 'changed_px': di['changed_px'], 'max_channel_diff': di['max_channel_diff'], 'bbox': di['bbox'], 'outside_hud_gt2': di['outside_hud_gt2'], 'zero': ok0, 'natural_jitter_envelope_ok': bool(env_ok and di['bbox'] is not None)})
    p1_zero = all(f['zero'] for f in p1frames); p1_env = all(f['zero'] or f['natural_jitter_envelope_ok'] for f in p1frames)
    res['P1'] = {'pass': bool(p1_zero and all(len(f['stateDiffs']) == 0 for f in p1frames)), 'strict_zero_all_frames': bool(p1_zero), 'natural_jitter_envelope_fallback_ok': bool(p1_env),
                 'state_hashes_equal': all(len(f['stateDiffs']) == 0 for f in p1frames), 'frames': p1frames,
                 'note': 'PASS iff strict zero pixel diff AND all state hashes equal (natural-jitter envelope only a documented fallback, flagged non-zero)'}
    # ---- P2: HUD-only scope cand vs base
    p2frames = []
    for idx, r in enumerate(refs):
        i = r['id']
        di = diffinfo(data['base'][i], data['r19c'][i])
        sb = res['scores']['base']['frames'][idx]['state']; sc = res['scores']['r19c']['frames'][idx]['state']
        map_eq = sb.get('mapHash') == sc.get('mapHash'); mini_eq = sb.get('miniHash') == sc.get('miniHash')
        p2frames.append({'id': i, 'changed_px': di['changed_px'], 'outside_hud_gt2': di['outside_hud_gt2'], 'outside_hud_le2': di['outside_hud_le2'], 'world_gt2': di['world_gt2'], 'world_le2': di['world_le2'],
                         'max_channel_diff': di['max_channel_diff'], 'bbox': di['bbox'], 'mapHashEqual': map_eq, 'miniHashEqual': mini_eq, 'per_roi_changed_px': di['per_roi_changed_px'], 'hist_by_maxdiff': di['hist_by_maxdiff']})
    p2ok = all(f['mapHashEqual'] and f['miniHashEqual'] and f['outside_hud_gt2'] == 0 and f['outside_hud_le2'] <= 2000 and f['world_gt2'] == 0 for f in p2frames)
    res['P2'] = {'pass': bool(p2ok), 'thresholds': {'outside_hud_gt2': 0, 'outside_hud_le2': 2000, 'world_gt2': 0, 'mapHashEqual': True, 'miniHashEqual': True},
                 'hud_union_area_px': HUD_AREA, 'hud_rois': HUD_ROIS, 'frames': p2frames}
    # ---- P3: visual positive (same-env vs reference frames)
    b = res['scores']['base']; c = res['scores']['r19c']; n = res['scores']['none']
    d_hud = [x['hud_union']['luma_ssim'] - y['hud_union']['luma_ssim'] for x, y in zip(c['frames'], b['frames'])]
    d_full = [x['full']['luma_ssim'] - y['full']['luma_ssim'] for x, y in zip(c['frames'], b['frames'])]
    d_world = [x['rois']['world_roi']['luma_ssim'] - y['rois']['world_roi']['luma_ssim'] for x, y in zip(c['frames'], b['frames'])]
    d_none_hud = [x['hud_union']['luma_ssim'] - y['hud_union']['luma_ssim'] for x, y in zip(n['frames'], b['frames'])]
    mean = lambda a: float(np.mean(a))
    p3 = {'thresholds': {'hud_mean_delta_ge': 0.0100, 'hud_positive_frames_ge': 17, 'full_mean_delta_ge': 0.002, 'world_mean_delta_ge': -0.0005},
          'hud_mean_delta': mean(d_hud), 'hud_positive_frames': int(sum(1 for x in d_hud if x > 0)), 'hud_delta_per_frame': [float(x) for x in d_hud],
          'full_mean_delta': mean(d_full), 'full_delta_per_frame': [float(x) for x in d_full],
          'world_mean_delta': mean(d_world), 'world_delta_per_frame': [float(x) for x in d_world],
          'none_vs_base_hud_mean_delta': mean(d_none_hud), 'none_vs_base_hud_delta_per_frame': [float(x) for x in d_none_hud],
          'base_hud_union_luma_mean': b['summary']['hud_union']['luma_ssim'], 'cand_hud_union_luma_mean': c['summary']['hud_union']['luma_ssim'],
          'base_full_luma_mean': b['summary']['full']['luma_ssim'], 'cand_full_luma_mean': c['summary']['full']['luma_ssim'],
          'base_world_luma_mean': b['summary']['world_roi']['luma_ssim'], 'cand_world_luma_mean': c['summary']['world_roi']['luma_ssim']}
    p3['pass'] = bool(p3['hud_mean_delta'] >= 0.0100 and p3['hud_positive_frames'] >= 17 and p3['full_mean_delta'] >= 0.002 and p3['world_mean_delta'] >= -0.0005)
    p3['systematic_negative'] = bool(p3['hud_positive_frames'] <= 12 or p3['hud_mean_delta'] < -0.005)
    res['P3'] = p3
    res['scores']['base']['per_frame_hud_union'] = [f['hud_union']['luma_ssim'] for f in b['frames']]
    res['scores']['cand'] = res['scores'].pop('r19c')
    res['scores']['none']['delta_mean_vs_base'] = res['scores']['none'].get('delta_mean_vs_base', {})
    res['scores'].pop('r19c', None)
    (W / 'results' / 'pixel-r22.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    gate = {'schema': 'aoe-w5-r22-gate-pixel/1', 'P1': {k: v for k, v in res['P1'].items() if k != 'frames'}, 'P2': {k: v for k, v in res['P2'].items() if k != 'frames'} | {'outside_hud_gt2_total': int(sum(f['outside_hud_gt2'] for f in p2frames)), 'outside_hud_le2_total': int(sum(f['outside_hud_le2'] for f in p2frames)), 'world_gt2_total': int(sum(f['world_gt2'] for f in p2frames)), 'world_le2_total': int(sum(f['world_le2'] for f in p2frames)), 'changed_px_per_frame': [f['changed_px'] for f in p2frames], 'max_channel_diff_per_frame': [f['max_channel_diff'] for f in p2frames], 'bbox_per_frame': [f['bbox'] for f in p2frames]}, 'P3': p3}
    (W / 'results' / 'gate-pixel.json').write_text(json.dumps(gate, ensure_ascii=False, indent=1))
    print('=== P1 none vs base: pass=%s zero=%s state_all_equal=%s' % (res['P1']['pass'], res['P1']['strict_zero_all_frames'], res['P1']['state_hashes_equal']))
    for f in p1frames: print('  ', f['id'], 'changed', f['changed_px'], 'max', f['max_channel_diff'], 'stateDiffs', f['stateDiffs'], 'ok0', f['zero'], 'env', f['natural_jitter_envelope_ok'])
    print('=== P2 cand vs base: pass=%s' % res['P2']['pass'])
    for f in p2frames: print('  ', f['id'], 'changed', f['changed_px'], 'max', f['max_channel_diff'], 'out>2', f['outside_hud_gt2'], 'out<=2', f['outside_hud_le2'], 'world>2', f['world_gt2'], 'world<=2', f['world_le2'], 'mapEq', f['mapHashEqual'], 'miniEq', f['miniHashEqual'], 'rois', f['per_roi_changed_px'])
    print('=== P3 pass=%s' % p3['pass'])
    for k in ('hud_mean_delta', 'hud_positive_frames', 'full_mean_delta', 'world_mean_delta', 'none_vs_base_hud_mean_delta'):
        print('  ', k, round(p3[k], 6) if isinstance(p3[k], float) else p3[k])
    print('  base hud_union', round(p3['base_hud_union_luma_mean'], 5), 'cand', round(p3['cand_hud_union_luma_mean'], 5))
    print('  per-frame hud delta:', ' '.join(f'{x:+.5f}' for x in d_hud))
    print('  per-frame full delta:', ' '.join(f'{x:+.5f}' for x in d_full))
    print('  per-frame world delta:', ' '.join(f'{x:+.5f}' for x in d_world))
    print('  anchors: ', {lab: res['anchors'][lab]['okCount'] for lab in LABELS}, {lab: (res['anchors'][lab]['fontWait'] or {}).get('pages') for lab in LABELS})

if __name__ == '__main__':
    main()
