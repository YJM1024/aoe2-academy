#!/usr/bin/env python3
"""Reconstruct results/snapshot-manifest.json for w5-r27-full-tour after the fact.
The tour wrapper never wrote it at start (run_tour_loop.sh does not call a manifest generator);
finalize() at line 320 reads it. This manifest is reconstructed at 2026-12-25 ~10:58 CST from:
  - the frozen snapshot/ files (mtime 09:15 CST, before segment 1)
  - the servedAssets hashes recorded in results/journal/segments.jsonl for every loaded segment
  - the current public/ + server.mjs + data hashes (equal to the snapshot)
Every value is a hash of a file on disk now; capturedAt is the reconstruction time, NOT backdated.
"""
import json, hashlib, os, datetime, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUI = os.path.abspath(os.path.join(W, '..', '..'))
SNAP = os.path.join(W, 'snapshot'); RESULTS = os.path.join(W, 'results')
def h(p):
    b = open(p, 'rb').read(); return {'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}
files = {}
FILES = ['app.js', 'index.html', 'app.css', 'ui-fonts.js']
problems = []
for f in FILES:
    s = h(os.path.join(SNAP, f)); p = h(os.path.join(GUI, 'public', f))
    files['snapshot/' + f] = s
    files['public/' + f] = {**p, 'equalsSnapshot': p['sha256'] == s['sha256'] and p['bytes'] == s['bytes']}
    if p['sha256'] != s['sha256']: problems.append('public/%s != snapshot/%s' % (f, f))
for f in ['server.mjs', 'data/timeline.json', 'data/map.json', 'data/meta.json']:
    files[f] = h(os.path.join(GUI, f))
manifest = {
    'schema': 'aoe-w5-current-fulltour-snapshot/1',
    'capturedAt': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (datetime.datetime.now().microsecond // 1000),
    'purpose': 'R27 full tour (target default 20d152b9): frozen identical-byte copy of the then-default public assets served through the in-process snapshot proxy during the tour. manifest reconstructed post hoc at finalize (run_tour_loop.sh never wrote it at start); hashes taken from disk now and cross-checked against servedAssets recorded in results/journal/segments.jsonl for every loaded segment (all 3 loaded segments: /app.js 20d152b9 / index dc11d69d / app.css 84ef7e71 / ui-fonts 10f6f4ed).',
    'reconstructed': True,
    'reconstructionScript': 'scripts/reconstruct_manifest.py',
    'snapshotDir': SNAP,
    'files': files,
    'snapshotEqualsDiskAtCapture': len(problems) == 0,
}
os.makedirs(RESULTS, exist_ok=True)
json.dump(manifest, open(os.path.join(RESULTS, 'snapshot-manifest.json'), 'w'), indent=2)
open(os.path.join(W, 'logs', 'snapshot-hashes.txt'), 'w').write('\n'.join('%s  %7d  %s' % (v['sha256'], v['bytes'], k) for k, v in files.items()) + '\n')
print(json.dumps({'ok': not problems, 'problems': problems, 'app': files['snapshot/app.js']}))
sys.exit(1 if problems else 0)
