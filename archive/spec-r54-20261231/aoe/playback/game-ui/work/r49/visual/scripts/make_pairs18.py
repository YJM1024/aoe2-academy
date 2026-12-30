#!/usr/bin/env python3
"""R49 visual: build pairs18 manifest for the official measure_ssim.py from the R45-AB anchor list
(same 18 refs / frames) with candidate = R49 fresh 18-frame default shots."""
import json, hashlib
from pathlib import Path
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
W = ROOT / 'playback/game-ui/work'
V = W / 'r49/visual'
old = json.loads((W / 'r45/ab/results/pairs18.manifest.json').read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
pairs = []
for p in old['pairs']:
    hid = p['id']
    cand = V / 'shots/cand' / f'cand-{hid}.png'
    assert cand.exists(), cand
    ref = p['ref']
    assert sha(ref) == p['expected_ref_sha256'], ('ref hash changed', ref)
    pairs.append({'id': hid, 'label': f'r49vis-{hid}', 'ref': str(ref), 'cand': str(cand),
                  'expected_ref_sha256': p['expected_ref_sha256'], 'expected_cand_sha256': sha(cand),
                  'frame': p['frame'], 'ref_name': p['ref_name'], 'old_r45_cand_sha256': p['expected_cand_sha256']})
m = {'description': 'R49 visual: default app.js 0710984e (424551B) fresh 18-anchor capture vs official reference screenshots (same anchors/ROI as R45-AB; metric-only, anchor.eligible=false per R45-AB)',
     'base_dir': '.', 'output': 'r49-visual-official-ssim.json', 'pairs': pairs}
(V / 'results/pairs18-r49.manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=1))
print('pairs', len(pairs), 'cand identical to R45:', sum(p['expected_cand_sha256'] == p['old_r45_cand_sha256'] for p in pairs), '/18')
