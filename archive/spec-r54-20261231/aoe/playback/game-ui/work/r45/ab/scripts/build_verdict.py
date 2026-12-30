#!/usr/bin/env python3
"""R45-AB: assemble results/verdict-r45-ab.json from measured result files.
No scoring of old defaults; only v2.21 candidate numbers for A1/A6/A7 on c377afee."""
import json, hashlib
from pathlib import Path
W = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r45/ab')
ss = json.loads((W/'results/shotsets-timeline-score.json').read_text())
cap = json.loads((W/'results/r45-ab-capture.json').read_text())
off = json.loads((W/'results/official-ssim/r45-ab-official-ssim.json').read_text())
a7 = json.loads((W/'results/a7/a7-default-metrics-r45.json').read_text())
s = ss['summary']['r45ab_c377afee']; rows = ss['sets']['r45ab_c377afee']
import statistics as st
classes = {}
for k, v in a7['classes'].items():
    key = 'ssim_mean' if k == 'hp_bar' else 'ssim'
    vals = [x[key] for x in v['frames']]
    classes[k] = {'n_frames': len(vals), 'mean': st.mean(vals), 'min': min(vals), 'max': max(vals),
                  'frames_ge_0.95': sum(x >= 0.95 for x in vals), 'source_meta': v['meta']}
wp_order = {k: v for k, v in sorted(classes.items())}
out = {
 'schema': 'r45-ab/verdict/1',
 'generated_at_utc': __import__('datetime').datetime.utcnow().isoformat() + 'Z',
 'default': {'app_js_sha256': cap['hashes']['cand']['app'], 'app_js_bytes': (Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/public/app.js')).stat().st_size,
             'css_sha256': cap['hashes']['cand']['css'], 'index_sha256': cap['hashes']['cand']['index'],
             'served_app_matches_disk': cap['hashes']['cand']['servedAppMatchesDisk']},
 'capture': {'ok': cap['ok'], 'query': cap['query'], 'records': len(cap['records']), 'window': cap['window_cand'],
             'network': {k: {'requests': v['requests'], 'failureTotal': v['failureTotal'], 'httpErrors': len(v.get('httpErrors', [])), 'exceptions': len(v.get('exceptions', [])), 'consoleErrors': len(v.get('consoleErrors', []))} for k, v in cap['network'].items()}},
 'leaves': {
   'A1': {'title': '世界静态整屏 SSIM ≥ 0.98（18 帧锚点）', 'state': 'FAIL', 'measured': True, 'ratio': 0.0,
          'ratio_rule': '通过样本 / 总样本 = 18 帧中 world ROI（R28 口径 340,100,1190,840）luma SSIM ≥ 0.98 的帧数 / 18',
          'n_pass': s['frames_world_ge_0.98'], 'n_total': 18,
          'world_ssim_mean': s['world_roi_luma']['mean'], 'world_ssim_min': s['world_roi_luma']['min'], 'world_ssim_max': s['world_roi_luma']['max'],
          'full_ssim_mean': s['full_official_ssim']['mean'], 'full_ssim_min': s['full_official_ssim']['min'], 'full_ssim_max': s['full_official_ssim']['max'],
          'frames_full_ge_0.98': s['frames_full_ge_0.98'],
          'state_before': 'NOT_RUN', 'score_before': 0.0, 'score_after': 0.0, 'weight': 10,
          'note': 'c377afee 首次与 18 张参考图做官方 SSIM 对照；结果为实测 FAIL，ratio 0，分数不变。'},
   'A6': {'title': '对局中 HUD 整屏 / 关键区保真（默认路径）', 'state': 'FAIL', 'measured': True, 'ratio': 0.0,
          'ratio_rule': '通过样本 / 总样本 = (18 帧中 HUD 整屏 ≥ 0.98 的帧数 + 每帧 ≥ 0.95 的官方关键 HUD 区域数) / 对应总样本；两者均 0',
          'hud_union_luma_mean': s['hud_union_luma']['mean'], 'hud_union_luma_min': s['hud_union_luma']['min'], 'hud_union_luma_max': s['hud_union_luma']['max'],
          'hud_union_rgb_mean': s['hud_union_rgb']['mean'],
          'frames_hud_union_ge_0.98': int(sum(x['r28']['hud_union']['luma_ssim'] >= 0.98 for x in rows.values())),
          'key_hud_official_regions_total': s['key_hud_regions_total'], 'key_hud_official_regions_ge_0.95': s['key_hud_regions_ge_0.95'],
          'key_hud_official_mean': s['key_hud_all']['mean'], 'key_hud_official_min': s['key_hud_all']['min'], 'key_hud_official_max': s['key_hud_all']['max'],
          'key_hud_per_region': s['key_hud'],
          'state_before': 'NOT_RUN', 'score_before': 0.0, 'score_after': 0.0, 'weight': 3,
          'note': '官方 regions.json 9 个关键 HUD 区域 × 18 帧 = 162 样本，无一 ≥ 0.95（最高为 menu_buttons 的 .9010，hd-09）；HUD 并集 luma 均值 .430490。'},
   'A7': {'title': '动态层保真（R27 基线已测 FAIL）', 'state': 'FAIL', 'measured': True, 'ratio': 0.0,
          'ratio_rule': '通过样本 / 总样本 = 默认路径逐类（R27 口径）达到 ≥ 0.95 的类别数 / 5；0/5。逐帧-类 39 个值（不含火挂点非像素确认类）也无一 ≥ 0.95。',
          'classes': wp_order, 'classes_ge_0.95': sum(1 for k, v in classes.items() if k != 'age_bar_default_on' and v['mean'] >= 0.95),
          'pixel_confirmed_classes': ['hp_bar', 'outline', 'construction_dust', 'smoke'],
          'four_class_equal_mean': st.mean([classes[k]['mean'] for k in ('hp_bar', 'outline', 'construction_dust', 'smoke')]),
          'state_before': 'NOT_RUN', 'score_before': 0.0, 'score_after': 0.0, 'weight': 6,
          'metric': 'work/r45/ab/scripts/a7_metric_r45.py（w2-r27-dynamic/a7_metric_default.py 的路径替换版；口径未改）',
          'note': 'A7 有独立可测口径（R27 既有脚本），在 c377afee 的 18 帧上重跑：由 NOT_RUN 转为实测 FAIL，ratio 0，分数不变。age_bar_default_on 属 HUD，不属 A7 世界动态组。'},
 },
 'index_delta': {'v2_20_index': 24.045472, 'r45_ab_adds_credit': 0.0, 'note': '三叶由 NOT_RUN(0) 改为 FAIL(ratio 0)，严格加权指数不变 24.045472。'},
 'v2_21_inputs': {'A1': {'state': 'FAIL', 'ratio': 0.0}, 'A6': {'state': 'FAIL', 'ratio': 0.0}, 'A7': {'state': 'FAIL', 'ratio': 0.0}},
 'trend': {
   'r28c6_e7daf94b': {'world': 0.558900, 'full': 0.550633, 'hud_union': 0.483723, 'keyhud_ge_0.95': 10},
   'r40gate_0e12652b': {'world': 0.597998, 'full': 0.557583, 'hud_union': 0.428899, 'keyhud_ge_0.95': 0},
   'r41gate_dc5121da': {'world': 0.607075, 'full': 0.562809, 'hud_union': 0.430231, 'keyhud_ge_0.95': 0},
   'r42merge_494cd0d5': {'world': 0.608427, 'full': 0.563877, 'hud_union': 0.430490, 'keyhud_ge_0.95': 0},
   'r44gate_c377afee': {'world': 0.608427, 'full': 0.563877, 'hud_union': 0.430490, 'keyhud_ge_0.95': 0},
   'r45ab_c377afee': {'world': 0.608427, 'full': 0.563877, 'hud_union': 0.430490, 'keyhud_ge_0.95': 0},
 },
}
(W/'results/verdict-r45-ab.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('wrote verdict; leaves:', {k: (v['state'], v['ratio']) for k, v in out['leaves'].items()})
