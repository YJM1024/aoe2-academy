#!/usr/bin/env python3
"""R49 visual: assemble results/verdict-r49-ab.json (A1/A6/A7) from fresh R49 measurements,
same ratio rules as v2.21/v2.22 (R45-AB caliber). No old-default numbers are reused as scores."""
import json, hashlib, statistics as st, datetime
from pathlib import Path
W = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r49/visual')
ss = json.loads((W / 'results/r49-visual-shotsets-score.json').read_text())
cap = json.loads((W / 'results/r49-visual-capture.json').read_text())
off = json.loads((W / 'results/official-ssim/r49-visual-official-ssim.json').read_text())
a7 = json.loads((W / 'results/a7/a7-default-metrics-r45.json').read_text())
label = 'r49vis_0710984e'
s = ss['summary'][label]; rows = ss['sets'][label]
# derived: frames with HUD union luma SSIM >= 0.98 (not in score summary; computed from per-frame rows)
_hud_vals = [r['r28']['hud_union']['luma_ssim'] for r in rows.values()]
_key_vals = [r['official']['key_hud'][k] for r in rows.values() for k in r['official']['key_hud']]
s['frames_hud_union_ge_0.98'] = int(sum(v >= 0.98 for v in _hud_vals))
s['derived_note'] = 'frames_hud_union_ge_0.98 / per-type counts derived in build_verdict_ab.py from per-frame rows of the same score JSON'
classes = {}
for k, v in a7['classes'].items():
    key = 'ssim_mean' if k == 'hp_bar' else 'ssim'
    vals = [x[key] for x in v['frames']]
    classes[k] = {'n_frames': len(vals), 'mean': st.mean(vals), 'min': min(vals), 'max': max(vals),
                  'frames_ge_0.95': sum(x >= 0.95 for x in vals), 'source_meta': v['meta']}
out = {
 'schema': 'r49-visual/verdict-ab/1',
 'generated_at_utc': datetime.datetime.utcnow().isoformat() + 'Z',
 'default': {'app_js_sha256': cap['hashes']['cand']['app'], 'app_js_bytes': (W / 'snapshot/app.js').stat().st_size,
             'css_sha256': cap['hashes']['cand']['css'], 'index_sha256': cap['hashes']['cand']['index'],
             'served_app_matches_disk': cap['hashes']['cand']['servedAppMatchesDisk']},
 'capture': {'ok': cap['ok'], 'query': cap['query'], 'records': len(cap['records']), 'window': cap['window_cand'],
             'network': {k: {'requests': v['requests'], 'failureTotal': v['failureTotal'], 'httpErrors': len(v.get('httpErrors', [])),
                             'exceptions': len(v.get('exceptions', [])), 'consoleErrors': len(v.get('consoleErrors', []))} for k, v in cap['network'].items()}},
 'leaves': {
  'A1': {'title': '世界静态整屏 SSIM ≥ 0.98（18 帧锚点）', 'state': 'FAIL' if s['frames_world_ge_0.98'] == 0 else 'PASS', 'measured': True,
         'ratio': s['frames_world_ge_0.98'] / 18.0,
         'ratio_rule': '通过样本 / 总样本 = 18 帧中 world ROI（R28 口径 340,100,1190,840）luma SSIM ≥ 0.98 的帧数 / 18',
         'n_pass': s['frames_world_ge_0.98'], 'n_total': 18,
         'world_ssim_mean': s['world_roi_luma']['mean'], 'world_ssim_min': s['world_roi_luma']['min'], 'world_ssim_max': s['world_roi_luma']['max'],
         'full_ssim_mean': s['full_official_ssim']['mean'], 'full_ssim_min': s['full_official_ssim']['min'], 'full_ssim_max': s['full_official_ssim']['max'],
         'frames_full_ge_0.98': s['frames_full_ge_0.98'], 'weight': 10},
  'A6': {'title': '对局中 HUD 整屏 / 关键区保真（默认路径）', 'state': 'FAIL' if (s['key_hud_regions_ge_0.95'] == 0 and s['frames_hud_union_ge_0.98'] == 0) else 'PASS', 'measured': True,
         'ratio': (s['key_hud_regions_ge_0.95'] + s['frames_hud_union_ge_0.98']) / (s['key_hud_regions_total'] + 18),
         'ratio_rule': '通过样本 / 总样本 = (18 帧中 HUD 整屏 ≥ 0.98 的帧数 + 每帧 ≥ 0.95 的官方关键 HUD 区域数) / 对应总样本',
         'hud_union_luma_mean': s['hud_union_luma']['mean'], 'hud_union_luma_min': s['hud_union_luma']['min'], 'hud_union_luma_max': s['hud_union_luma']['max'],
         'hud_union_rgb_mean': s['hud_union_rgb']['mean'],
         'frames_hud_union_ge_0.98': s['frames_hud_union_ge_0.98'],
         'key_hud_official_regions_total': s['key_hud_regions_total'], 'key_hud_official_regions_ge_0.95': s['key_hud_regions_ge_0.95'],
         'key_hud_official_mean': s['key_hud_all']['mean'], 'key_hud_official_min': s['key_hud_all']['min'], 'key_hud_official_max': s['key_hud_all']['max'],
         'key_hud_per_region': s['key_hud'], 'weight': 3},
  'A7': {'title': '动态层保真（火焰 / 雾 / 粒子 / HP 条 / 范围条 / 选中轮廓）', 'state': 'PASS' if sum(1 for k, v in classes.items() if k not in ('age_bar_default_on', 'fire') and v['mean'] >= 0.95) else 'FAIL', 'measured': True,
         'ratio': sum(1 for k, v in classes.items() if k not in ('age_bar_default_on', 'fire') and v['mean'] >= 0.95) / 5.0,
         'ratio_rule': '通过样本 / 总样本 = 默认路径逐类（R27 口径）达到 ≥ 0.95 的类别数 / 5（不含 HUD 的 age_bar；火类为挂点非像素确认类，只记录不计正式均值）→ 0/5 = 0 → FAIL',
         'classes': {k: v for k, v in sorted(classes.items())},
         'classes_ge_0.95': sum(1 for k, v in classes.items() if k not in ('age_bar_default_on', 'fire') and v['mean'] >= 0.95),
         'pixel_confirmed_classes': ['hp_bar', 'outline', 'construction_dust', 'smoke'],
         'four_class_equal_mean': st.mean([classes[k]['mean'] for k in ('hp_bar', 'outline', 'construction_dust', 'smoke')]),
         'weight': 6,
         'metric': 'work/r49/visual/scripts/a7_metric_r45.py（work/r45/ab/scripts/a7_metric_r45.py 的路径替换版；口径未改）', 'note': 'R49: 新默认 0710984e 18 帧 与 R45 逐类数值相同（差 0）；age_bar_default_on 属 HUD 不计 A7'},
 },
}
(W / 'results/verdict-r49-ab.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('wrote verdict; leaves:', {k: (v['state'], v['ratio']) for k, v in out['leaves'].items()})
print('A1 world mean %.6f full %.6f; A6 hud_union %.6f keyhud mean %.4f max %.4f %d/%d; A7 four-class %.6f' % (
  s['world_roi_luma']['mean'], s['full_official_ssim']['mean'], s['hud_union_luma']['mean'], s['key_hud_all']['mean'], s['key_hud_all']['max'],
  s['key_hud_regions_ge_0.95'], s['key_hud_regions_total'], out['leaves']['A7']['four_class_equal_mean']))
