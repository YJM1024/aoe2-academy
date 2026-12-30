#!/usr/bin/env python3
"""R51 visual vs R49: pure arithmetic comparison of fresh R51 measurements with R49 (same caliber).
Reads only; writes results/equivalence-vs-r49.json."""
import json, hashlib
from pathlib import Path

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
V51 = ROOT / 'playback/game-ui/work/r51/visual'
V49 = ROOT / 'playback/game-ui/work/r49/visual'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rd(p): return json.loads(Path(p).read_text())

out = {'schema': 'r51-visual/equivalence-vs-r49/1',
       'note': 'Fresh R51 measurements on new default 2ec6dd0a (426255 B, R50 hpwin-merge default ON) vs R49 on 0710984e (424551 B); same caliber, pure arithmetic comparison.',
       'r51': {'app_js_sha256': sha(V51 / 'snapshot/app.js'), 'app_js_bytes': (V51 / 'snapshot/app.js').stat().st_size,
               'drops_sha256': sha(V51 / 'snapshot/hp-window-drops.json')},
       'r49': {'app_js_sha256': sha(V49 / 'snapshot/app.js'), 'app_js_bytes': (V49 / 'snapshot/app.js').stat().st_size}}

# ---- shot sha equality: 18 A1/A6/A7 frames + 5 A3 pages + 6 stats1 tabs ----
sh = {}
for name in ['cand/cand-hd-%02d.png' % i for i in range(1, 19)] + \
            ['r49-a3-tab%d-f9486-t773272-%s-1920x1080.png' % (t, s) for t, s in zip(range(1, 6), ['score', 'military', 'economy', 'technology', 'society'])] + \
            ['r49-stats1-tab%d.png' % t for t in range(1, 7)]:
    a = V51 / 'shots' / name.replace('r49-stats1-', 'r51-stats1-').replace('r49-a3-', 'r51-a3-'); b = V49 / 'shots' / name
    sh[name] = {'r51_sha256': sha(a) if a.exists() else None, 'r49_sha256': sha(b) if b.exists() else None,
                'identical': bool(a.exists() and b.exists() and sha(a) == sha(b))}
out['shots_sha256'] = {'n': len(sh), 'identical': sum(1 for v in sh.values() if v['identical']),
                       'not_identical': [k for k, v in sh.items() if not v['identical']], 'items': sh}

# ---- 18-frame shot-set score (R28 caliber): per-frame primary metrics and deltas ----
a51 = rd(V51 / 'results/r51-visual-shotsets-score.json'); a49 = rd(V49 / 'results/r49-visual-shotsets-score.json')
k51 = list(a51['sets'])[0]; k49 = list(a49['sets'])[0]
s51 = a51['sets'][k51]; s49 = a49['sets'][k49]
out['score_summary_equal'] = json.dumps(a51['summary'][k51], sort_keys=True) == json.dumps(a49['summary'][k49], sort_keys=True)
out['score_summary_r51'] = a51['summary'][k51]; out['score_summary_r49'] = a49['summary'][k49]
delta = []
for fid in sorted(s51):
    x, y = s51[fid], s49[fid]
    row = {'id': fid}
    for m in ['world_roi', 'full', 'hud_union']:
        row[m] = {'r51': x['r28'][m]['luma_ssim'], 'r49': y['r28'][m]['luma_ssim'], 'delta': x['r28'][m]['luma_ssim'] - y['r28'][m]['luma_ssim']}
    delta.append(row)
out['per_frame_metric_deltas'] = delta
out['changed_frames'] = [r['id'] for r in delta if abs(r['world_roi']['delta']) + abs(r['full']['delta']) + abs(r['hud_union']['delta']) > 0]

# ---- official SSIM 18 pairs ----
o51 = rd(V51 / 'results/official-ssim/r51-visual-official-ssim.json'); o49 = rd(V49 / 'results/official-ssim/r49-visual-official-ssim.json')
diffs = []; kd = []
for a, b in zip(o51['pairs'], o49['pairs']):
    diffs.append(abs(a['full']['ssim'] - b['full']['ssim']))
    kd += [abs(x['ssim'] - y['ssim']) for x, y in zip(a['key_hud'], b['key_hud'])]
out['official_ssim'] = {'n_pairs': len(o51['pairs']), 'per_pair_full_ssim_max_abs_diff': max(diffs),
                        'per_pair_key_hud_ssim_max_abs_diff': max(kd), 'all_pairs_identical': max(diffs) == 0 and max(kd) == 0,
                        'identical_pairs': sum(1 for d in diffs if d == 0),
                        'r51_mean_full': sum(a['full']['ssim'] for a in o51['pairs']) / len(o51['pairs']),
                        'r49_mean_full': sum(a['full']['ssim'] for a in o49['pairs']) / len(o49['pairs']),
                        'changed_pairs': [a['id'] for a, d in zip(o51['pairs'], diffs) if d != 0]}

# ---- A7 classes incl. HP bar sub-items ----
m51 = rd(V51 / 'results/a7/a7-default-metrics-r45.json'); m49 = rd(V49 / 'results/a7/a7-default-metrics-r45.json')
cls = {}
for k in m51['classes']:
    e51 = m51['classes'][k]['frames']; e49 = m49['classes'][k]['frames']
    key = 'ssim_mean' if k == 'hp_bar' else 'ssim'
    v51 = [x[key] for x in e51]; v49 = [x[key] for x in e49]
    sameids = [x['id'] for x in e51] == [x['id'] for x in e49]
    rec = {'n_frames': len(v51), 'r51_mean': sum(v51) / len(v51), 'r49_mean': sum(v49) / len(v49),
           'delta_mean': sum(v51) / len(v51) - sum(v49) / len(v49),
           'max_abs_frame_diff': max(abs(a - b) for a, b in zip(v51, v49)) if sameids else None,
           'identical': sameids and [round(x, 6) for x in v51] == [round(x, 6) for x in v49],
           'frames': [{'id': x['id'], 'r51': x[key], 'r49': y[key], 'delta': x[key] - y[key],
                        'r51_mae': x.get('mae_rgb_mean' if k == 'hp_bar' else 'mae_rgb'), 'r49_mae': y.get('mae_rgb_mean' if k == 'hp_bar' else 'mae_rgb')} for x, y in zip(e51, e49)]}
    if k == 'hp_bar':
        bars = {}
        for f51, f49 in zip(e51, e49):
            bars[f51['id']] = {'n_bars_r51': f51['n_bars'], 'n_bars_r49': f49['n_bars'],
                               'r51_ssim_mean': f51['ssim_mean'], 'r49_ssim_mean': f49['ssim_mean'],
                               'delta': round(f51['ssim_mean'] - f49['ssim_mean'], 6),
                               'r51_mae_mean': f51['mae_rgb_mean'], 'r49_mae_mean': f49['mae_rgb_mean'],
                               'per_bar': [{'id': b51['id'], 'rect': b51['rect'], 'fill_ref': b51['fill_ref'],
                                            'r51_ssim': b51['ssim'], 'r49_ssim': b49['ssim'], 'delta': round(b51['ssim'] - b49['ssim'], 6),
                                            'r51_mae': b51['mae_rgb'], 'r49_mae': b49['mae_rgb'],
                                            'ref_blue_px': b51['ref_blue_px'], 'r51_cand_blue_px': b51['cand_blue_px'], 'r49_cand_blue_px': b49['cand_blue_px']}
                                           for b51, b49 in zip(f51['bars'], f49['bars'])]}
        rec['per_frame_bars'] = bars
        rec['n_bars_total'] = sum(x['n_bars'] for x in e51)
    cls[k] = rec
out['a7_classes'] = cls
out['A7_classes_other_than_hp_bar_identical'] = all(v['identical'] for k, v in cls.items() if k != 'hp_bar')

# ---- A3 five pages ----
a3_51 = rd(V51 / 'results/verdict-r51-a3.json') if (V51 / 'results/verdict-r51-a3.json').exists() else None
a3_49 = rd(V49 / 'results/verdict-r49-a3.json')
if a3_51:
    p3 = {}
    for t in ['1', '2', '3', '4', '5']:
        x = a3_51['A3']['pages'][t]; y = a3_49['A3']['pages'][t]
        p3[t] = {'r51_full_ssim': x['full_ssim'], 'r49_full_ssim': y['full_ssim'], 'delta_full_ssim': x['full_ssim'] - y['full_ssim'],
                 'r51_mae_rgb': x['mae_rgb'], 'r49_mae_rgb': y['mae_rgb'], 'delta_mae_rgb': x['mae_rgb'] - y['mae_rgb'],
                 'r51_key_hud_min': x['key_hud_min'], 'r49_key_hud_min': y['key_hud_min'],
                 'r51_key_hud_meet': x['key_hud_meet'], 'r49_key_hud_meet': y['key_hud_meet'],
                 'r51_cells': x['cells_matched'], 'r49_cells': y['cells_matched'],
                 'r51_anchor_eligible': x['anchor']['eligible'], 'r49_anchor_eligible': y['anchor']['eligible'],
                 'identical': x['full_ssim'] == y['full_ssim'] and x['mae_rgb'] == y['mae_rgb'] and x['key_hud_min'] == y['key_hud_min']}
    out['a3_pages'] = p3
    out['a3_all_identical'] = all(v['identical'] for v in p3.values())

# ---- A4 hint alpha ----
h51 = rd(V51 / 'results/r51-hint-alpha-recheck.json'); h49 = rd(V49 / 'results/r49-hint-alpha-recheck.json')
h = {}
for t in ['2', '3', '4', '5']:
    x = h51['rows'][t]; y = h49['rows'][t]
    h[t] = {'r51_alpha_ssim': x['alpha_ssim_full'], 'r49_alpha_ssim': y['alpha_ssim_full'],
            'r51_hint_all': x['hint_all_official'], 'r49_hint_all': y['hint_all_official'],
            'r51_pass': x['pass_both'], 'r49_pass': y['pass_both'],
            'r51_alpha_mae': x['alpha_mae'], 'r49_alpha_mae': y['alpha_mae'],
            'r51_inkMassRatio': x['inkMassRatio'], 'r49_inkMassRatio': y['inkMassRatio'],
            'identical': x['alpha_ssim_full'] == y['alpha_ssim_full'] and x['hint_all_official'] == y['hint_all_official']}
out['a4_hint_alpha'] = {'rows': h, 'all_identical': all(v['identical'] for v in h.values()),
                        'r51_all_pass': h51['all_pass'], 'r49_all_pass': h49['all_pass']}

(V51 / 'results/equivalence-vs-r49.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('shots identical', out['shots_sha256']['identical'], '/', out['shots_sha256']['n'], 'not:', [k.split('/')[-1] for k in out['shots_sha256']['not_identical']])
print('score_summary_equal', out['score_summary_equal'], 'changed_frames', out['changed_frames'])
print('official:', out['official_ssim'])
for k, v in cls.items():
    print(' A7', k, v['n_frames'], 'r51 %.6f r49 %.6f delta %+.6f' % (v['r51_mean'], v['r49_mean'], v['delta_mean']), 'identical', v['identical'], 'maxdiff', v['max_abs_frame_diff'])
print('A7 hp_bar n_bars_total', cls['hp_bar']['n_bars_total'])
print('A7 other identical:', out['A7_classes_other_than_hp_bar_identical'])
if a3_51:
    print('A3 all identical', out['a3_all_identical'])
    for t, v in out['a3_pages'].items(): print('  tab', t, v['r51_full_ssim'], v['r49_full_ssim'], 'd', round(v['delta_full_ssim'], 7), 'mae', v['r51_mae_rgb'], v['r49_mae_rgb'], 'min', v['r51_key_hud_min'], v['r49_key_hud_min'])
print('A4 all identical', out['a4_hint_alpha']['all_identical'], 'r51_all_pass', h51['all_pass'])
for t, v in h.items(): print('  tab', t, v['r51_alpha_ssim'], v['r51_hint_all'], v['r51_alpha_mae'], v['r51_inkMassRatio'], v['r51_pass'])
