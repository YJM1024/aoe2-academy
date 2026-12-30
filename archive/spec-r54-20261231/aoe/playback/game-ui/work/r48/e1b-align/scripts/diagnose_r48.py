#!/usr/bin/env python3
"""R48 E1b-align — diagnose WHERE the nat-vs-seek pixel differences are.

For each anchor where nat-<f>.png != seek-<f>.png: connected components of the RGB-diff mask, bounding boxes,
how many match the health-bar 33x7 / 23x11-ish geometry, which HUD-region RECTANGLES contain them (note: the
regions.json rects overlap world pixels: resource_bar 0..875 x 0..138 etc.), and whether the differing pixels sit
in the world. Also compares fresh-seek shots (fresh load -> direct seekFrame) against the incremental-seek shots.
Writes results/diagnostics.json. Read-only for public; reads shots + score.json.
"""
import json
import os
from collections import OrderedDict

import numpy as np
from PIL import Image

ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
REGIONS = json.load(open(os.path.join(ROOT, 'verification/pixel-baseline/regions.json'), encoding='utf-8'))
WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(WORK, 'results')
SHOTS = os.path.join(RES, 'shots')
OUT = os.path.join(RES, 'diagnostics.json')


def load(p):
    with Image.open(p) as im:
        return np.array(im.convert('RGB'), dtype=np.int16, copy=True)


def components(mask):
    H, W = mask.shape
    seen = np.zeros_like(mask, bool)
    out = []
    ys, xs = np.where(mask)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        stack = [(int(y0), int(x0))]
        seen[y0, x0] = True
        mnx = mxx = int(x0); mny = mxy = int(y0); n = 0
        while stack:
            y, x = stack.pop(); n += 1
            if x < mnx: mnx = x
            if x > mxx: mxx = x
            if y < mny: mny = y
            if y > mxy: mxy = y
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        out.append({'x': mnx, 'y': mny, 'w': mxx - mnx + 1, 'h': mxy - mny + 1, 'pixels': n})
    return out


def is_hp_bar_like(c):
    # full bar 33x7 at s=1; clipped-at-edge / merged / anti-aliased variants: narrower/wider or <=13 high
    return (c['h'] <= 13) and (c['w'] <= 66)


def luma(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def main():
    score = json.load(open(os.path.join(RES, 'score.json'), encoding='utf-8'))
    pairs = {p['frame']: p for p in score['pairs'] if p['kind'] == 'anchor'}
    out = OrderedDict()
    out['schema'] = 'aoe-r48-e1b-align-diagnostics/1'
    out['note'] = ('HUD region rectangles from regions.json overlap world pixels (e.g. resource_bar is 0..875 x 0..138 and '
                   'contains the top-left world); "inHudRect" therefore only says the pixel falls inside a scoring rectangle, '
                   'not that it is HUD chrome.')
    out['pairs'] = []
    for f in sorted(pairs):
        p = pairs[f]; bp = p['bytePixel']
        rec = OrderedDict(); rec['frame'] = f; rec['diffPixels'] = bp['diffPixels']; rec['diffPct'] = bp['diffPct']
        if bp['pixelIdenticalRGB']:
            rec['identical'] = True; out['pairs'].append(rec); continue
        rec['identical'] = False
        a = load(os.path.join(SHOTS, 'nat-%04d.png' % f)); b = load(os.path.join(SHOTS, 'seek-%04d.png' % f))
        m = np.abs(a - b).max(axis=2) > 0
        cs = components(m)
        la, lb = luma(a), luma(b)
        for c in cs:
            x, y, w, h = c['x'], c['y'], c['w'], c['h']
            c['barLike'] = bool(is_hp_bar_like(c))
            sa = float(la[y:y + h, x:x + w].mean()); sb = float(lb[y:y + h, x:x + w].mean())
            c['darker'] = 'natural' if sa < sb else 'seek'
            c['meanLumaNat'] = round(sa, 1); c['meanLumaSeek'] = round(sb, 1)
            c['inHudRect'] = [r['id'] for r in REGIONS['key_hud_regions']
                              if x < r['x'] + r['w'] and x + w > r['x'] and y < r['y'] + r['h'] and y + h > r['y']]
        barpx = sum(c['pixels'] for c in cs if c['barLike'])
        rec['components'] = len(cs)
        rec['barLikeComponents'] = sum(1 for c in cs if c['barLike'])
        rec['barLikePixels'] = barpx
        rec['barLikePixelShare'] = round(barpx / bp['diffPixels'], 4)
        rec['darkerInNatural'] = sum(1 for c in cs if c['barLike'] and c['darker'] == 'natural')
        rec['darkerInSeek'] = sum(1 for c in cs if c['barLike'] and c['darker'] == 'seek')
        rec['nonBarLikeComponents'] = [c for c in cs if not c['barLike']]
        rec['barSizes'] = sorted({(c['w'], c['h']) for c in cs if c['barLike']})
        rec['componentList'] = cs
        # maximum-luma changed colours (to characterise draws: coloured fill = HP bar fill, dark = trough)
        rec['changedPixelCountByHudRect'] = OrderedDict(
            (r['id'], int(m[r['y']:r['y'] + r['h'], r['x']:r['x'] + r['w']].sum())) for r in REGIONS['key_hud_regions']
            if int(m[r['y']:r['y'] + r['h'], r['x']:r['x'] + r['w']].sum()) > 0)
        out['pairs'].append(rec)

    # fresh-seek vs incremental-seek shots
    fresh = os.path.join(SHOTS, 'fresh')
    fresh_cmp = []
    if os.path.isdir(fresh):
        for f in sorted(pairs):
            p = pairs[f]
            fp = os.path.join(fresh, 'fresh-%04d.png' % f)
            if not os.path.exists(fp):
                continue
            a = load(os.path.join(SHOTS, 'nat-%04d.png' % f)); b = load(os.path.join(SHOTS, 'seek-%04d.png' % f)); c = load(fp)
            fresh_cmp.append({'frame': f, 'freshVSeekDiffPixels': int((np.abs(b - c).max(axis=2) > 0).sum()),
                              'freshVNatDiffPixels': int((np.abs(a - c).max(axis=2) > 0).sum()),
                              'freshEqualsSeek': bool(np.array_equal(b, c)), 'freshEqualsNat': bool(np.array_equal(a, c))})
    out['freshVsIncrementalSeek'] = fresh_cmp

    # path-dependence evidence from source (read-only): ST.hpDamage map accumulates on draw only
    app = open(os.path.join(ROOT, 'playback/game-ui/work/r47/tour/snapshot/app.js'), encoding='utf-8').read().splitlines()
    out['sourceEvidence'] = {
        'file': 'playback/game-ui/work/r47/tour/snapshot/app.js (app.js c377afee; the run snapshot, == public at run start)',
        'drawHpBars': {'line': next(i for i, l in enumerate(app, 1) if l.startswith('function drawHpBars')),
                       'text': 'const dmg = ST.hpDamage || (ST.hpDamage = new Map()); ... if (Number.isFinite(st.last) && r.hp < st.last) st.expiry = now + HP_R30.DAMAGE_WINDOW_MS; st.last = r.hp; ... inWin = now < st.expiry'},
        'hpDamageReset': [{'line': i, 'text': app[i - 1].strip()[:160]} for i, l in enumerate(app, 1) if 'ST.hpDamage = new Map()' in l],
        'visibility': {'line': next(i for i, l in enumerate(app, 1) if l.startswith('function hpR30Visible')),
                       'text': 'own/ally/enemy shown only when inDamageWindow (default mode), i.e. shown only if this draw loop observed an hp decrease within 3000 ms of game time'},
        'damageWindowMs_line': next(i for i, l in enumerate(app, 1) if 'DAMAGE_WINDOW_MS:' in l),
    }
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in out['pairs']:
        if r.get('identical'):
            print('%04d identical' % r['frame']); continue
        print('%04d comps=%d barLike=%d barPix=%d/%d (%.1f%%) natOnly=%d seekOnly=%d nonBar=%d' % (
            r['frame'], r['components'], r['barLikeComponents'], r['barLikePixels'], r['diffPixels'], 100 * r['barLikePixelShare'],
            r['darkerInNatural'], r['darkerInSeek'], len(r['nonBarLikeComponents'])))
        print('      hudRects', dict(r['changedPixelCountByHudRect']), 'sizes', r['barSizes'][:12])
    print('fresh-vs-incremental-seek:', json.dumps(fresh_cmp, ensure_ascii=False))


if __name__ == '__main__':
    main()
