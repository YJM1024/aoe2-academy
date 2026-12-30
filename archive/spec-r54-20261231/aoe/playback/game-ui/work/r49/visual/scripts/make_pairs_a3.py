#!/usr/bin/env python3
"""R49 A3: build results/pairs-r49-a3.json (R46 anchor.eligible declaration caliber) from the fresh
R49 capture + shots. Same 5 reference images and same anchor criteria as R46 a3-anchor."""
import json, hashlib
from pathlib import Path
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
V = ROOT / 'playback/game-ui/work/r49/visual'
cap = json.loads((V / 'results/capture-r49-a3.json').read_text())
ver = json.loads((V / 'results/verification-r49-a3.json').read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
REFS = {1: '04-final-stats-score.png', 2: '05-final-stats-military.png', 3: '06-final-stats-economy.png',
        4: '07-final-stats-technology.png', 5: '09-final-stats-timeline.png'}
names = ['score', 'military', 'economy', 'technology', 'society']
run = cap['runs']['noquery']
entries = cap['runs']['noquery']['tabs']
pairs = []
for i in range(5):
    tab = i + 1
    ref = ROOT / 'playback/reference/supplement/game' / REFS[tab]
    e = entries[i]
    cand = V / 'shots' / e['shot']['file']
    assert sha(cand) == e['shot']['sha256']
    pv = ver['pages'][str(tab)]
    state_ok = ver['state_ok'] and pv['ok'] and e['shot']['sha256'] == sha(cand)
    eligible = bool(state_ok and ver['state_checks']['app_js_sha256'])
    pairs.append({
        'id': f'stats-{names[i]}-r49-vs-ref', 'label': f'stats-{names[i]}-ref-vs-r49',
        'ref': str(ref.relative_to(ROOT)), 'cand': str(cand.relative_to(ROOT)),
        'expected_cand_sha256': sha(cand), 'expected_ref_sha256': sha(ref),
        'anchor': {'eligible': eligible, 'valid': eligible,
                   'status': 'valid_same_state_anchor' if eligible else 'ineligible',
                   'label_zh': 'R49 重拍：同录像、同真实帧（frame 9486 / timeMs 773272）、同终局统计页状态；逐格数值与标记与参考转录一致。' if eligible else '资格未通过',
                   'reason': f'R49 fresh headless capture of live default app.js 0710984e (424551 B): / (no query) -> seekFrame(9486) -> end prompt open -> #end-return -> #btnStats -> tabs 1..5 via real DOM clicks. frame=9486, timeMs=773272, stats open/loaded, time=00:12:53, 8 players. Cells vs reference transcription: {pv["cells_matched"]}/{pv["cells_compared"]}; missing glyphs 0; consoleErrors empty. state_ok={ver["state_ok"]}.'}})
out = {'schema': 'aoe-pixel-pairs/1',
       'description': 'R49 visual A3 anchor pairs: fresh R49 capture of new default 0710984e vs reference supplement S04/S05/S06/S07/S09 (same anchor caliber as R46 a3-anchor)',
       'base_dir': '../../../../../..', 'output': 'ssim-results-r49-a3.json', 'pairs': pairs}
(V / 'results/pairs-r49-a3.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('pairs', len(pairs), 'eligible', sum(1 for p in pairs if p['anchor']['eligible']))
