#!/usr/bin/env python3
"""R50 hpwin-merge E1b alignment scoring: natural-paused screenshot vs seek-same-frame screenshot of the SAME real frame.

Reads (never writes) results/shots/*.png + results/run-summary.json; writes results/score.json (+ optional diff images).
Uses the project's existing SSIM implementation unchanged: verification/pixel-baseline/measure_ssim.py
(luma SSIM, Gaussian 11x11 sigma 1.5, C1=(0.01*255)^2, C2=(0.03*255)^2, reflect border, BT.709 luma) and the
existing key HUD region definitions verification/pixel-baseline/regions.json (9 regions).
Thresholds are reported verbatim from regions.json; nothing here changes them or declares sign-off.

Scoring scope: the alignment comparison is candidate-vs-itself (state path consistency). It is NOT a comparison
against the original game reference screenshots; no reference source is involved.
"""
import hashlib
import json
import os
import sys
from collections import OrderedDict

import numpy as np
from PIL import Image

ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
sys.path.insert(0, os.path.join(ROOT, 'verification', 'pixel-baseline'))
import measure_ssim as M

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(WORK, 'results', 'e1b')
SHOTS = os.path.join(RESULTS, 'shots')
REGIONS = json.load(open(os.path.join(ROOT, 'verification', 'pixel-baseline', 'regions.json'), encoding='utf-8'))
OUT = os.path.join(RESULTS, 'score.json')


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def load_rgb(p):
    with Image.open(p) as im:
        w, h = im.size
        assert (w, h) == (1920, 1080), (p, im.size)
        return np.array(im.convert('RGB'), dtype=np.float32, copy=True)


def byte_pixel_compare(a, b):
    ba = open(a, 'rb').read(); bb = open(b, 'rb').read()
    r = OrderedDict()
    r['shaA'] = hashlib.sha256(ba).hexdigest(); r['shaB'] = hashlib.sha256(bb).hexdigest()
    r['bytesA'] = len(ba); r['bytesB'] = len(bb)
    r['byteIdenticalFile'] = ba == bb
    ia = load_rgb(a); ib = load_rgb(b)
    diff = np.abs(ia - ib)
    mx = diff.max(axis=2)
    changed = mx > 0
    n = int(changed.sum())
    r['diffPixels'] = n; r['totalPixels'] = int(mx.size)
    r['diffPct'] = round(100.0 * n / mx.size, 6) if n else 0.0
    r['maxAbsDiff'] = int(mx.max()); r['meanAbsDiffRGB'] = round(float(diff.mean()), 6)
    if n:
        ys, xs = np.where(changed)
        r['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        # per-channel-channel mean inside changed pixels
        ch = diff[changed].mean(axis=0)
        r['meanAbsDiffRGB_inChangedPixels'] = [round(float(x), 3) for x in ch]
    else:
        r['bbox'] = None
    r['pixelIdenticalRGB'] = n == 0
    return r, ia, ib


def ssim_block(ia, ib):
    ya = M.rgb_to_luma(ia); yb = M.rgb_to_luma(ib)
    full_map = M.ssim_map_luma(ya, yb)
    full_thr = float(REGIONS['thresholds']['full_screen_ssim'])
    hud_thr = float(REGIONS['thresholds']['key_hud_ssim'])
    out = OrderedDict()
    out['full'] = {'ssim': round(float(np.mean(full_map)), 6), 'threshold': full_thr, 'metricPass': bool(float(np.mean(full_map)) >= full_thr),
                   'mae_rgb': round(float(np.abs(ia - ib).mean()), 6),
                   'fraction_ssim_lt_0_90': round(float(np.mean(full_map < 0.90)), 6),
                   'fraction_ssim_lt_0_50': round(float(np.mean(full_map < 0.50)), 6)}
    regs = []
    for reg in REGIONS['key_hud_regions']:
        m = M.region_metrics(ya, yb, ia, ib, (int(reg['x']), int(reg['y']), int(reg['w']), int(reg['h'])))
        m['id'] = reg['id']; m['threshold'] = hud_thr; m['metricPass'] = bool(m['ssim'] >= hud_thr)
        regs.append(m)
    out['keyHud'] = {'threshold': hud_thr, 'regionsTotal': len(regs), 'regionsPass': sum(1 for r in regs if r['metricPass']),
                     'allPass': all(r['metricPass'] for r in regs), 'minRegion': min(regs, key=lambda r: r['ssim'])['id'],
                     'minSsim': round(min(r['ssim'] for r in regs), 6),
                     'areaWeightedMeanDiagnosticOnly': round(sum(r['ssim'] * r['pixels'] for r in regs) / sum(r['pixels'] for r in regs), 6),
                     'regions': [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()} for r in regs]}
    diag = []
    for reg in REGIONS.get('diagnostic_regions', []):
        m = M.region_metrics(ya, yb, ia, ib, (int(reg['x']), int(reg['y']), int(reg['w']), int(reg['h'])))
        m['id'] = reg['id']; m['ssim'] = round(m['ssim'], 6); m['mae_rgb'] = round(m['mae_rgb'], 6); m['mae_luma'] = round(m['mae_luma'], 6)
        diag.append(m)
    out['diagnosticRegions'] = diag
    return out


def grid(ia, ib):
    diff = np.abs(ia - ib); mx = diff.max(axis=2)
    cells = []
    for r in range(4):
        for c in range(4):
            x0, x1 = c * 480, (c + 1) * 480; y0, y1 = r * 270, (r + 1) * 270
            m = mx[y0:y1, x0:x1]
            cells.append({'row': r, 'col': c, 'rect': [x0, y0, 480, 270], 'diffPixels': int((m > 0).sum()), 'maxAbsDiff': int(m.max())})
    return cells


def write_diff_assets(name, ia, ib):
    diff = np.abs(ia - ib); mx = diff.max(axis=2)
    outdir = os.path.join(RESULTS, 'diff'); os.makedirs(outdir, exist_ok=True)
    # heatmap (reuse project heat colour table at scale 16: max diff ~50)
    from measure_ssim import _heat_rgb
    heat = _heat_rgb(mx.astype(np.float32), 16.0)
    Image.fromarray(heat, 'RGB').save(os.path.join(outdir, '%s.heatmap.png' % name), optimize=True)
    # binary mask of changed pixels (white)
    mask = np.zeros((1080, 1920, 3), dtype=np.uint8); mask[mx > 0] = 255
    Image.fromarray(mask, 'RGB').save(os.path.join(outdir, '%s.changed-mask.png' % name), optimize=True)


def main():
    run = json.load(open(os.path.join(RESULTS, 'run-summary.json'), encoding='utf-8'))
    N = run['phaseN']; S = run['phaseS']
    seek_by_frame = {r['frame']: r for r in S['seeks']}
    pairs = []
    for rec in N['anchors']:
        f = rec['frame']; srec = seek_by_frame.get(f)
        a = os.path.join(SHOTS, 'nat-%s.png' % ('%04d' % f)); b = os.path.join(SHOTS, 'seek-%04d.png' % f)
        entry = OrderedDict()
        entry['kind'] = 'anchor'
        entry['target'] = rec['target']; entry['frame'] = f
        entry['naturalShot'] = os.path.basename(a); entry['seekShot'] = os.path.basename(b)
        entry['exist'] = os.path.exists(a) and os.path.exists(b)
        if not entry['exist']:
            entry['missing'] = {'a': not os.path.exists(a), 'b': not os.path.exists(b)}; pairs.append(entry); continue
        cmp_, ia, ib = byte_pixel_compare(a, b)
        entry['bytePixel'] = cmp_
        entry['ssim'] = ssim_block(ia, ib)
        entry['grid'] = grid(ia, ib)
        entry['naturalState'] = {'frameAtShot': rec['preShot']['frame'], 'dataFrame': rec['preShot']['dataFrame'], 'playing': rec['preShot']['playing'], 'interpT': rec['preShot']['interpT'], 'interpActive': rec['preShot']['interpActive'], 'btnState': rec['preShot']['btn'], 'cam': rec['preShot']['cam'], 'track': rec['preShot']['track'], 'camEqualsTrack': rec['camEqualsTrack'], 'shotStable': rec['shotStable'], 'postShotFrame': rec['postShotFrame'], 'postShotRenders': rec['postShotRenders'], 'preShotRenders': rec['preShot']['renders'], 'seekCallsDuringNatural': rec['seekCallsDuringNatural'], 'wallElapsedMs': rec['wallElapsedMs'], 'beforeClickFrame': rec['beforeClick']['frame']}
        entry['seekState'] = {'frameAtShot': srec['preShot']['frame'], 'dataFrame': srec['preShot']['dataFrame'], 'playing': srec['preShot']['playing'], 'interpT': srec['preShot']['interpT'], 'interpActive': srec['preShot']['interpActive'], 'btnState': srec['preShot']['btn'], 'cam': srec['preShot']['cam'], 'track': srec['preShot']['track'], 'camEqualsTrack': srec['camEqualsTrack'], 'renders': srec['preShot']['renders'], 'postShotFrame': srec['postShotFrame'], 'postShotRenders': srec['postShotRenders']}
        entry['eligibleForPixelRegression'] = bool(rec['eligibleForPixelRegression'] and srec['camEqualsTrack'])
        if not cmp_['pixelIdenticalRGB']:
            write_diff_assets('nat-seek-%04d' % f, ia, ib)
        pairs.append(entry)
        print('%04d byte=%s pixelSame=%s diffPix=%s diffPct=%s maxAbs=%s fullSSIM=%.6f hudPass=%s/%s minHud=%.6f(%s)' % (
            f, cmp_['byteIdenticalFile'], cmp_['pixelIdenticalRGB'], cmp_['diffPixels'], cmp_['diffPct'], cmp_['maxAbsDiff'],
            entry['ssim']['full']['ssim'], entry['ssim']['keyHud']['regionsPass'], entry['ssim']['keyHud']['regionsTotal'],
            entry['ssim']['keyHud']['minSsim'], entry['ssim']['keyHud']['minRegion']))
    # supplemental end-state probe (natural auto-end vs seek 9486)
    pe = run.get('probeEnd') or {}
    if pe.get('pre'):
        f = pe['pre']['frame']; srec = seek_by_frame.get(f)
        a = os.path.join(SHOTS, 'nat-end-9486.png'); b = os.path.join(SHOTS, 'seek-%04d.png' % f)
        entry = OrderedDict(); entry['kind'] = 'supplemental-end-state'; entry['frame'] = f
        entry['naturalShot'] = 'nat-end-9486.png'; entry['seekShot'] = 'seek-%04d.png' % f
        entry['exist'] = os.path.exists(a) and os.path.exists(b)
        if entry['exist']:
            cmp_, ia, ib = byte_pixel_compare(a, b); entry['bytePixel'] = cmp_; entry['ssim'] = ssim_block(ia, ib); entry['grid'] = grid(ia, ib)
            entry['naturalState'] = {'frameAtShot': pe['pre']['frame'], 'playing': pe['pre']['playing'], 'endOpenAtShot': pe['pre']['endOpen'], 'endDrawnAtShot': pe['pre']['endDrawn'], 'btnState': pe['pre']['btn']}
            entry['seekState'] = {'frameAtShot': srec['preShot']['frame'], 'playing': srec['preShot']['playing'], 'endOpenAtShot': srec['preShot']['endOpen'], 'endDrawnAtShot': srec['preShot']['endDrawn'], 'interpT': srec['preShot']['interpT']}
            entry['eligibleForPixelRegression'] = False
            entry['note'] = '自然播放走到末帧会自动弹结束提示；seekFrame(9486) 不弹，属状态差异，单列为补充探针，不计入对齐样本的通过统计。'
            if not cmp_['pixelIdenticalRGB']: write_diff_assets('natend-seek-%04d' % f, ia, ib)
            pairs.append(entry)
            print('END %04d byte=%s diffPix=%s diffPct=%s fullSSIM=%.6f' % (f, cmp_['byteIdenticalFile'], cmp_['diffPixels'], cmp_['diffPct'], entry['ssim']['full']['ssim']))
    anchors = [p for p in pairs if p['kind'] == 'anchor' and p.get('exist')]
    elig = [p for p in anchors if p.get('eligibleForPixelRegression')]
    agg = OrderedDict()
    agg['anchorsTotal'] = len(anchors); agg['eligible'] = len(elig)
    agg['allByteIdentical'] = bool(len(anchors) > 0 and all(p['bytePixel']['byteIdenticalFile'] for p in anchors))
    agg['allPixelIdentical'] = bool(len(anchors) > 0 and all(p['bytePixel']['pixelIdenticalRGB'] for p in anchors))
    agg['eligibleAllByteIdentical'] = bool(len(elig) > 0 and all(p['bytePixel']['byteIdenticalFile'] for p in elig))
    agg['eligibleAllPixelIdentical'] = bool(len(elig) > 0 and all(p['bytePixel']['pixelIdenticalRGB'] for p in elig))
    if elig:
        agg['eligibleFullSsimMin'] = min(p['ssim']['full']['ssim'] for p in elig)
        agg['eligibleFullSsimMax'] = max(p['ssim']['full']['ssim'] for p in elig)
        agg['eligibleKeyHudMinSsim'] = min(p['ssim']['keyHud']['minSsim'] for p in elig)
        agg['eligibleKeyHudAllPass'] = all(p['ssim']['keyHud']['allPass'] for p in elig)
    out = OrderedDict()
    out['schema'] = 'aoe-r50-hpwin-merge-e1b-score/1'
    out['generatedAt'] = __import__('datetime').datetime.now().isoformat(timespec='seconds')
    out['method'] = 'natural playback -> real click pause -> neutral pointer -> paused screenshot  vs  fresh target seekFrame(same real frame) -> screenshot (paused). Offline byte + RGB pixel compare; SSIM via verification/pixel-baseline/measure_ssim.py unchanged; key HUD regions via verification/pixel-baseline/regions.json unchanged.'
    out['scope'] = 'candidate self-consistency (natural-paused state == seek state). NOT a reference-vs-candidate comparison.'
    out['thresholds'] = REGIONS['thresholds']
    out['pairs'] = pairs
    out['aggregate'] = agg
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('AGG', json.dumps(agg, ensure_ascii=False))


if __name__ == '__main__':
    main()
