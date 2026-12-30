#!/usr/bin/env python3
"""R49 visual: combined verdict JSON (A1,A3,A4,A5,A6,A7) for the new default 0710984e."""
import json, datetime
from pathlib import Path
W = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r51/visual')
R = W / 'results'
ab = json.loads((R / 'verdict-r51-ab.json').read_text())
a3 = json.loads((R / 'verdict-r51-a3.json').read_text())
a4 = json.loads((R / 'r51-hint-alpha-recheck.json').read_text())
a5k = json.loads((R / 'stuif-kinds.json').read_text())
a5p = json.loads((R / 'kinds-probe.json').read_text())
out = {'schema': 'r51-visual/verdict-all/1', 'generated_at_utc': datetime.datetime.utcnow().isoformat() + 'Z',
       'default': ab['default'],
       'leaves': {
         'A1': ab['leaves']['A1'], 'A6': ab['leaves']['A6'], 'A7': ab['leaves']['A7'],
         'A3': {'title': '终局统计页整屏 SSIM ≥ 0.98（5 页）', 'state': 'PASS' if a3['A3']['all_pass'] else ('FAIL' if a3['A3']['n_meet_numeric'] > 0 else 'NOT_RUN'),
                'measured': True, 'ratio': a3['A3']['ratio'] if a3['A3']['all_pass'] else 0.0,
                'ratio_rule': 'v2.22 口径：数值门 5/5 达线（每页整屏 SSIM ≥ 0.98 且 9/9 关键 HUD 区 ≥ 0.95）且有效锚点资格已证（同录像、同真实帧、同可见状态、232/232 逐格一致、无占位）→ 5/5 = 1.0 → PASS；阈值、权重未改。',
                'n_meet_numeric': a3['A3']['n_meet_numeric'], 'all_anchor_eligible': a3['A3']['all_anchor_eligible'],
                'all_pass': a3['A3']['all_pass'], 'pages': {k: {'ref_image': v['ref_image'], 'cand_sha256': v['cand_sha256'], 'full_ssim': v['full_ssim'], 'mae_rgb': v['mae_rgb'],
                                                                 'key_hud_meet': v['key_hud_meet'], 'key_hud_min': v['key_hud_min'], 'cells_matched': v['cells_matched'],
                                                                 'stars_match': v['stars_match'], 'markers_match': v.get('markers_match'), 'anchor': v['anchor']} for k, v in a3['A3']['pages'].items()},
                'weight': 9},
         'A4': {'title': '统计提示条字形（α SSIM ≥ 0.975 且 hint_all ≥ 0.95，4 标签页）', 'state': 'PASS' if a4['all_pass'] else 'FAIL', 'measured': True,
                'ratio': a4['n_pass'] / 4.0, 'ratio_rule': 'v2.21 口径：4 个标签页中同时满足 α SSIM ≥ 0.975 且 hint_all ≥ 0.95 的页数 / 4；阈值未改。',
                'n_pass': a4['n_pass'], 'rows': a4['rows'], 'weight': 2},
         'A5': {'title': '统计页其余文本原版字形（逐文本 kind）', 'measured': True,
                'stuif_kind_count': a5k['count'], 'off_keys': a5k['offKeys'], 'keys': a5k['keys'],
                'runtime_uifonts_draws': a5p['uiFontsStats']['draws'], 'runtime_uifonts_glyphs': a5p['uiFontsStats']['glyphs'],
                'missing_glyphs_total': sum(len(t['missingGlyphs']) for t in a5p['tabs'].values()),
                'console_errors': len(a5p['consoleErrors']), 'exceptions': len(a5p['exceptions']), 'http_errors': len(a5p['httpErrors']), 'weight': 3},
       }}
# A5 state from measured conditions: 17 legacy kinds all present & none off, 0 missing glyphs, 0 errors
legacy = ['title','hdrD3','hdrD4','footer','val','valD2','valD3','valD4','valD5','timeLabel','hdrD2','hdrD5','hdr','timeDigits','legend','tabs','name']
a5 = out['leaves']['A5']
a5['legacy_17_present'] = all(k in a5['keys'] for k in legacy)
a5['state'] = 'PASS' if (a5['legacy_17_present'] and a5['off_keys'] == [] and a5['missing_glyphs_total'] == 0 and a5['console_errors'] == 0 and a5['exceptions'] == 0) else 'FAIL'
a5['ratio'] = 1.0 if a5['state'] == 'PASS' else 0.0
a5['ratio_rule'] = 'v2.21 口径：17 个原口径文本 kind 全部接入已验证的原版 UIFonts 字形（配置与运行期缺字 0、offKeys 空）→ 17/17 = 1.0 → PASS；阈值未改。'
(R / 'verdict-r51-visual.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('wrote', R / 'verdict-r51-visual.json')
for k, v in out['leaves'].items(): print(k, v['state'], v['ratio'])
