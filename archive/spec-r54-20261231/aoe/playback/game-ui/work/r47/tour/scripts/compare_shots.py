#!/usr/bin/env python3
"""R47 E1b shot comparison: natural-play screenshots vs seek-reference screenshots of the same frame.
Reads results/shots/*.png, writes results/shot-compare.json. Pure read-only on PNG files."""
import json, os, sys, hashlib
from PIL import Image, ImageChops

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(WORK, 'results', 'shots')
OUT = os.path.join(WORK, 'results', 'shot-compare.json')

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def cmp_pair(a, b):
    if not (os.path.exists(a) and os.path.exists(b)):
        return {'ok': False, 'reason': 'missing', 'a': os.path.basename(a), 'b': os.path.basename(b)}
    ia, ib = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    r = {'a': os.path.basename(a), 'b': os.path.basename(b), 'size': list(ia.size), 'sameSize': ia.size == ib.size,
         'shaEqual': sha(a) == sha(b), 'shaA': sha(a), 'shaB': sha(b)}
    if ia.size != ib.size:
        r['ok'] = False; return r
    # fast path
    if r['shaEqual']:
        r.update({'diffPixels': 0, 'totalPixels': ia.size[0] * ia.size[1], 'diffPct': 0.0, 'maxAbsDiff': 0, 'bbox': None, 'identicalPixels': True})
        r['ok'] = True; return r
    d = ImageChops.difference(ia, ib)
    bbox = d.getbbox()
    hist = d.convert('L').histogram()
    # convert L of RGB difference is lossy; compute exact per-pixel max channel diff via numpy
    import numpy as np
    na, nb = np.asarray(ia, dtype=np.int16), np.asarray(ib, dtype=np.int16)
    ad = np.abs(na - nb)
    mx = ad.max(axis=2)
    changed = int((mx > 0).sum())
    r.update({'diffPixels': changed, 'totalPixels': int(mx.size), 'diffPct': round(100.0 * changed / mx.size, 4),
              'maxAbsDiff': int(ad.max()), 'meanAbsDiff': round(float(ad.mean()), 4), 'bbox': None if changed == 0 else [int(x) for x in (
                  int(np.where(mx > 0)[1].min()), int(np.where(mx > 0)[0].min()), int(np.where(mx > 0)[1].max()) + 1, int(np.where(mx > 0)[0].max()) + 1)],
              'identicalPixels': changed == 0})
    r['ok'] = True
    return r

def main():
    out = {'generatedAt': __import__('datetime').datetime.now().isoformat(timespec='seconds'), 'pairs': {}}
    # A-anchor shots -> seek shots
    files = sorted(x for x in os.listdir(SHOTS) if x.startswith('play-'))
    for f in files:
        parts = f[:-4].split('-')
        if len(parts) >= 2 and parts[1].isdigit():
            fr = int(parts[1])
            s = 'seek-%04d.png' % fr
            out['pairs']['play_vs_seek_%04d' % fr] = cmp_pair(os.path.join(SHOTS, f), os.path.join(SHOTS, s))
    for f in files:
        if f.startswith('play-9486-'):
            out['pairs']['endvariants_' + f] = cmp_pair(os.path.join(SHOTS, f), os.path.join(SHOTS, 'seek-9486.png'))
    for f in sorted(x for x in os.listdir(SHOTS) if x.startswith('natural-paused-')):
        fr = int(f[:-4].split('-')[-1])
        out['pairs']['naturalpaused_vs_seek_%04d' % fr] = cmp_pair(os.path.join(SHOTS, f), os.path.join(SHOTS, 'seek-%04d.png' % fr))
    json.dump(out, open(OUT, 'w'), indent=1)
    for k, v in out['pairs'].items():
        print(k, 'sameSize=', v.get('sameSize'), 'shaEqual=', v.get('shaEqual'), 'diffPix=', v.get('diffPixels'), 'diffPct=', v.get('diffPct'), 'maxAbs=', v.get('maxAbsDiff'), 'bbox=', v.get('bbox'), v.get('reason', ''))

if __name__ == '__main__':
    main()
