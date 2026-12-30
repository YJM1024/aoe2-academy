#!/usr/bin/env python3
"""R51 tour: freeze the current default public/ into snapshot/ and write the manifest BEFORE the run.

- copies every file under playback/game-ui/public (recursively, byte-identical) to work/r51/tour/snapshot
- writes results/snapshot-manifest.json: sha256+bytes for snapshot/<rel> and public/<rel> (capturedAt = now)
- writes logs/snapshot-hashes.txt: sha256, bytes, rel
- verify mode: --verify re-hashes snapshot and public and reports differences (does not copy)
"""
import datetime
import hashlib
import json
import os
import shutil
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUI = os.path.abspath(os.path.join(W, '..', '..', '..'))
PUB = os.path.join(GUI, 'public')
SNAP = os.path.join(W, 'snapshot')
RES = os.path.join(W, 'results')
LOGS = os.path.join(W, 'logs')


def h(p):
    b = open(p, 'rb').read()
    return {'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}


def walk(root):
    out = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            out.append(os.path.relpath(p, root))
    return sorted(out)


def now():
    d = datetime.datetime.now(datetime.timezone.utc)
    return d.strftime('%Y-%m-%dT%H:%M:%S.') + '%03dZ' % (d.microsecond // 1000)


def main():
    verify = '--verify' in sys.argv
    os.makedirs(RES, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    rels = walk(PUB)
    files = {}
    problems = []
    served = 0
    for rel in rels:
        p = os.path.join(PUB, rel)
        s = os.path.join(SNAP, rel)
        ph = h(p)
        if not verify:
            os.makedirs(os.path.dirname(s), exist_ok=True)
            shutil.copyfile(p, s)
        if not os.path.exists(s):
            problems.append('missing snapshot ' + rel)
            continue
        sh = h(s)
        files['snapshot/' + rel] = sh
        files['public/' + rel] = {**ph, 'equalsSnapshot': ph['sha256'] == sh['sha256'] and ph['bytes'] == sh['bytes']}
        if ph['sha256'] != sh['sha256']:
            problems.append('public/%s != snapshot/%s' % (rel, rel))
        served += 1
    # files present in snapshot but not in public
    extra = sorted(set(walk(SNAP)) - set(rels))
    for rel in extra:
        problems.append('extra file in snapshot ' + rel)

    if verify:
        print(json.dumps({'verify': True, 'files': len(rels), 'problems': problems[:20], 'ok': not problems}, ensure_ascii=False))
        return 0 if not problems else 1

    for f in ['server.mjs', 'data/timeline.json', 'data/map.json', 'data/meta.json', 'data/hud-players.json']:
        files[f] = h(os.path.join(GUI, f))
    manifest = {
        'schema': 'aoe-w5-current-fulltour-snapshot/1',
        'capturedAt': now(),
        'purpose': 'R51 full tour on the R50 hpwin-merge new default app.js 2ec6dd0a (426,255B, adds public/hp-window-drops.json): byte-identical copy of the complete playback/game-ui/public tree (460 files), taken before the traversal starts. The in-process proxy serves every static path that exists in snapshot/ from this copy; only /api, /data and the assetpacks are forwarded to the read-only upstream game-ui server.',
        'reconstructed': False,
        'snapshotDir': SNAP,
        'publicDir': PUB,
        'fileCount': len(rels),
        'totalBytes': sum(v['bytes'] for k, v in files.items() if k.startswith('snapshot/')),
        'files': files,
        'snapshotEqualsDiskAtCapture': len(problems) == 0,
        'problems': problems,
    }
    json.dump(manifest, open(os.path.join(RES, 'snapshot-manifest.json'), 'w'), indent=1)
    with open(os.path.join(LOGS, 'snapshot-hashes.txt'), 'w') as fh:
        for k in sorted(k for k in files if k.startswith('snapshot/')):
            v = files[k]
            fh.write('%s  %9d  %s\n' % (v['sha256'], v['bytes'], k))
        for k in sorted(k for k in files if not k.startswith('snapshot/') and not k.startswith('public/')):
            v = files[k]
            fh.write('%s  %9d  %s\n' % (v['sha256'], v['bytes'], k))
    print(json.dumps({'files': len(rels), 'bytes': manifest['totalBytes'], 'problems': problems, 'manifest': os.path.join(RES, 'snapshot-manifest.json')}, ensure_ascii=False))
    return 0 if not problems else 1


if __name__ == '__main__':
    sys.exit(main())
