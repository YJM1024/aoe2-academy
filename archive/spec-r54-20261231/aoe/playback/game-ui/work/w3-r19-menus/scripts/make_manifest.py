#!/usr/bin/env python3
"""W3-R19-MENUS delivery manifest: hashes of production (read-only), c6 baseline copy, patched trial copy, prod-patch mirror, patch files, mainmenu assets."""
import hashlib, json, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))            # work/w3-r19-menus
G = os.path.abspath(os.path.join(W, '..', '..'))                           # playback/game-ui (production, read-only)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def info(p): return {'sha256': sha(p), 'bytes': os.path.getsize(p)} if os.path.exists(p) else None
files = ['server.mjs', 'public/app.js', 'public/app.css', 'public/index.html']
out = {
  'generatedAt': '2026-12-22 (Asia/Shanghai)',
  'root': 'playback/game-ui/work/w3-r19-menus',
  'productionUnmodified': {f: info(os.path.join(G, f)) for f in files},
  'baselineCopy_c6': {f: info(os.path.join(W, 'baseline', f)) for f in files},
  'trialCopy_rebased': {f: info(os.path.join(W, f)) for f in files},
  'prodPatchMirror_tmp_mirror': {f: info(os.path.join(W, 'tmp', 'mirror', 'playback', 'game-ui', f)) for f in files},
  'patches': {n: info(os.path.join(W, n)) for n in ['w3-r19-menus-c6.patch', 'w3-r19-menus-c6-prod.patch']},
  'mainmenuAssets': {n: info(os.path.join(W, 'public', 'mainmenu', n)) for n in sorted(os.listdir(os.path.join(W, 'public', 'mainmenu'))) if n.endswith('.png')},
  'notes': [
    'productionUnmodified hashes equal baselineCopy_c6 for public/app.js, public/app.css, public/index.html -> the c6 baseline copy is byte-identical to production public files.',
    'baselineCopy_c6/server.mjs differs from production only by the ROOT path (5-up) needed to run the copy from work/w3-r19-menus/baseline.',
    'trialCopy_rebased/public/* equal prodPatchMirror_tmp_mirror/playback/game-ui/public/* -> the production-safe patch reproduces the tested front-end files exactly.',
    'trialCopy_rebased/server.mjs differs from prodPatchMirror server.mjs only by the ROOT path (4-up) used to serve the isolated copy; the only production server change is the /mainmenu/ static route hunk.',
    'w3-r19-menus-c6-prod.patch is the production-safe patch (copy-specific ROOT hunk removed).',
  ],
}
json.dump(out, open(os.path.join(W, 'evidence', 'delivery-manifest.json'), 'w'), ensure_ascii=False, indent=1)
for n in ['w3-r19-menus-c6.patch', 'w3-r19-menus-c6-prod.patch']:
    print(n, out['patches'][n])
print('prod==baseline public:', all(out['productionUnmodified'][f]['sha256'] == out['baselineCopy_c6'][f]['sha256'] for f in files[1:]))
print('trial==mirror public:', all(out['trialCopy_rebased'][f]['sha256'] == out['prodPatchMirror_tmp_mirror'][f]['sha256'] for f in files[1:]))
print('trial app.js', out['trialCopy_rebased']['public/app.js']['sha256'][:16], '| prod app.js', out['productionUnmodified']['public/app.js']['sha256'][:16])
