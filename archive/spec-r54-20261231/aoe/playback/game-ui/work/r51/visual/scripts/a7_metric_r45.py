#!/usr/bin/env python3
"""R49 A7 (R27 caliber script path-adapted from work/r45/ab/scripts/a7_metric_r45.py): class-ROI SSIM/MAE on R49 fresh 18-frame default shots (app.js sha 0710984e, 426255B).

Reads only: 18 refs, R26 gate default shots (new-hd-01..18.png), R25 pixel-verdict bars,
R19 particle attachments, hud-extra ageUps. Writes only under work/w2-r27-dynamic/out/.
"""
import json, sys, glob
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as M

GUI = ROOT / 'playback/game-ui'
OUT = GUI / 'work/r51/visual/results/a7'
OUT.mkdir(parents=True, exist_ok=True)
REFS = sorted(glob.glob(str(ROOT / 'playback/reference/game/*.png')))[:18]
CANDS = sorted(glob.glob(str(GUI / 'work/r51/visual/shots/cand/cand-hd-*.png')))
assert len(REFS) == 18 and len(CANDS) == 18

WORLD = (340, 100, 1190, 840)  # x,y,w,h official world ROI
WX0, WY0, WX1, WY1 = 340, 100, 1530, 940

refs = [np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) for p in REFS]
cands = [np.asarray(Image.open(p).convert('RGB'), dtype=np.float32) for p in CANDS]
yl_ref = [M.rgb_to_luma(r) for r in refs]
yl_cand = [M.rgb_to_luma(c) for c in cands]

# precompute world-level arrays per frame: SSIM map and abs RGB diff (world slice)
WS_REF = np.zeros((18, WY1 - WY0, WX1 - WX0), dtype=np.float64)
WS_CAND = np.zeros_like(WS_REF)
SSIM_MAP = np.zeros((18, WY1 - WY0, WX1 - WX0), dtype=np.float64)
ABS_RGB = np.zeros((18, WY1 - WY0, WX1 - WX0), dtype=np.float64)
for i in range(18):
    WS_REF[i] = yl_ref[i][WY0:WY1, WX0:WX1]
    WS_CAND[i] = yl_cand[i][WY0:WY1, WX0:WX1]
    SSIM_MAP[i] = M.ssim_map_luma(WS_REF[i], WS_CAND[i])
    ABS_RGB[i] = np.mean(np.abs(refs[i][WY0:WY1, WX0:WX1] - cands[i][WY0:WY1, WX0:WX1]), axis=2)


def masked_eval(i, rect=None):
    """SSIM/MAE over world ROI, or a sub-rect (x,y,w,h in screen coords) clipped to world."""
    if rect is None:
        a = WS_REF[i]; b = WS_CAND[i]; sm = SSIM_MAP[i]; ad = ABS_RGB[i]
    else:
        x, y, w, h = rect
        x0 = max(WX0, x); y0 = max(WY0, y); x1 = min(WX1, x + w); y1 = min(WY1, y + h)
        if x1 <= x0 or y1 <= y0:
            return None
        sy0, sy1, sx0, sx1 = y0 - WY0, y1 - WY0, x0 - WX0, x1 - WX0
        a = WS_REF[i][sy0:sy1, sx0:sx1]; b = WS_CAND[i][sy0:sy1, sx0:sx1]
        sm = SSIM_MAP[i][sy0:sy1, sx0:sx1]; ad = ABS_RGB[i][sy0:sy1, sx0:sx1]
    return {'ssim': float(np.mean(sm, dtype=np.float64)),
            'mae_rgb': float(np.mean(ad, dtype=np.float64)),
            'mae_luma': float(np.mean(np.abs(a - b), dtype=np.float64)),
            'pixels': int(a.size)}


# ---------- outline-color masks (ref vs cand), exact family tolerance ----------
def mask_family(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    out = {}
    out['red'] = (np.abs(r - 224) <= 6) & (g <= 12) & (b <= 12)
    out['green'] = (np.abs(r - 8) <= 6) & (np.abs(g - 158) <= 6) & (b <= 14)
    out['warmwhite'] = (np.abs(r - 224) <= 6) & (np.abs(g - 221) <= 6) & (np.abs(b - 217) <= 8)
    out['blue'] = (r <= 24) & (g <= 24) & (np.abs(b - 217) <= 8)
    out['orange'] = ((np.abs(r - 224) <= 6) & ((np.abs(g - 146) <= 6) | (np.abs(g - 134) <= 6)) & (b <= 10))
    return out

def world_mask(m):
    z = np.zeros((WY1 - WY0, WX1 - WX0), dtype=bool)
    z[:, :] = m[WY0:WY1, WX0:WX1]
    return z

outline = {}
for i in range(18):
    rid = f'{i+1:02d}'
    mr = mask_family(refs[i]); mc = mask_family(cands[i])
    per = {}
    for k in mr:
        per[k] = {'ref_px': int(world_mask(mr[k]).sum()), 'cand_px': int(world_mask(mc[k]).sum())}
    outline[rid] = per

# ---------- HP bars from R25 pixel verdicts (PRES only) ----------
bv = json.load(open(GUI / 'work/w2-r25-hpbar/tmp/bar_verdicts.json'))
BAR_PAD = 6
hpbars = {}
for rid, rows in bv.items():
    bars = []
    for r in rows:
        if r[-1] != 'PRES':
            continue
        bid, x, y = r[0], r[1] + r[4], r[2] + r[5]
        bars.append({'id': bid, 'x': x, 'y': y})
    hpbars[rid] = bars

# ---------- particles ----------
pa = json.load(open(GUI / 'work/w2-r19-particles/analysis/particle_attachments.json'))


def particle_rect(rid, prefix, pad):
    hits = [h for h in pa[rid]['hits'] if h['effect'].startswith(prefix) and 0 <= h['x'] < 1920 and 0 <= h['y'] < 1080]
    if not hits:
        return None, 0
    xs = [h['x'] for h in hits]; ys = [h['y'] for h in hits]
    x0 = max(WX0, int(min(xs) - pad)); y0 = max(WY0, int(min(ys) - pad))
    x1 = min(WX1, int(max(xs) + pad + 1)); y1 = min(WY1, int(max(ys) + pad + 1))
    if x1 <= x0 or y1 <= y0:
        return None, len(hits)
    return (x0, y0, x1 - x0, y1 - y0), len(hits)


result = {'schema': 'w2-r27-dynamic/a7-default/2',
          'app_js_sha256': '2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d',
          'default_shots': 'work/r51/visual/shots/cand/cand-hd-NN.png (query "?ab=1")',
          'world_roi': WORLD, 'frames': {}}

for i in range(18):
    rid = f'{i+1:02d}'
    w = masked_eval(i)
    sf = float(np.mean(M.ssim_map_luma(yl_ref[i], yl_cand[i]), dtype=np.float64))
    mf = float(np.mean(np.abs(refs[i] - cands[i]), dtype=np.float64))
    result['frames'][rid] = {'world_ssim': round(w['ssim'], 6), 'world_mae_rgb': round(w['mae_rgb'], 4),
                             'world_mae_luma': round(w['mae_luma'], 4),
                             'full_ssim': round(sf, 6), 'full_mae_rgb': round(mf, 4),
                             'outline': outline[rid], 'hp_bars': hpbars.get(rid, [])}

classes = {}


def add_class(name, entries, meta=None):
    classes[name] = {'frames': entries, 'n_frames': len(entries), 'meta': meta or {}}


# 1) HP bars: each R25 pixel-verified bar box (32x7) padded 6px
entries = []
for rid in sorted(hpbars.keys()):
    bars = hpbars[rid]
    if not bars:
        continue
    i = int(rid) - 1
    per = []
    for b in bars:
        rect = (max(0, b['x'] - BAR_PAD), max(0, b['y'] - BAR_PAD), 32 + 2 * BAR_PAD, 7 + 2 * BAR_PAD)
        x0, y0, w, h = rect
        x1, y1 = min(1920, x0 + w), min(1080, y0 + h)
        if x1 <= x0 or y1 <= y0:
            continue
        a = yl_ref[i][y0:y1, x0:x1]; b2 = yl_cand[i][y0:y1, x0:x1]
        m = {'ssim': float(np.mean(M.ssim_map_luma(a, b2), dtype=np.float64)),
             'mae_rgb': float(np.mean(np.abs(refs[i][y0:y1, x0:x1] - cands[i][y0:y1, x0:x1]), dtype=np.float64))}
        core = refs[i][b['y'] + 3, max(0, b['x'] + 2):min(1920, b['x'] + 30)] if 0 <= b['y'] + 3 < 1080 else None
        fill = int((core.max(axis=1) > 70).sum()) if core is not None and len(core) else 0
        # per-bar exact verdict: how many ref bar-colour px does the default shot reproduce?
        rc = refs[i][y0:y1, x0:x1]; cc = cands[i][y0:y1, x0:x1]
        bmask = (rc[..., 2] > 150) & (rc[..., 0] < 110) & (rc[..., 1] < 140)  # blue P1 fill
        cmask = (cc[..., 2] > 150) & (cc[..., 0] < 110) & (cc[..., 1] < 140)
        per.append({'id': b['id'], 'rect': rect, 'fill_ref': fill, 'ssim': round(m['ssim'], 6), 'mae_rgb': round(m['mae_rgb'], 4),
                    'ref_blue_px': int(bmask.sum()), 'cand_blue_px': int(cmask.sum())})
    if per:
        entries.append({'id': rid, 'n_bars': len(per), 'ssim_mean': round(float(np.mean([p['ssim'] for p in per])), 6),
                        'mae_rgb_mean': round(float(np.mean([p['mae_rgb'] for p in per])), 4), 'bars': per})
add_class('hp_bar', entries, {'roi': 'each pixel-verified bar 32x7 + 6px surround (union per bar, average)',
                              'source': 'work/w2-r25-hpbar/tmp/bar_verdicts.json PRES only',
                              'caveat': 'bars present in ref only; default render has none -> this is the "class missing" baseline'})

# 2) occlusion outline: EXACT OutlineColors pixels (spritecolors ×0.878), world ROI, high-confidence only
#    red/green/blue/orange1 need >=500 px in world; orange8/warmwhite need >=150 px (ref18 outline is sparse).
EXACT = {'red': (224, 4, 0), 'green': (8, 158, 10), 'blue': (17, 11, 217),
         'orange1': (224, 146, 0), 'orange8': (224, 134, 0), 'warmwhite': (224, 221, 217)}
THRESH = {'red': 500, 'green': 500, 'blue': 500, 'orange1': 500, 'orange8': 150, 'warmwhite': 150}
OUTLINE_ROI = {}
entries = []
for i in range(18):
    rid = f'{i+1:02d}'
    ar = refs[i][WY0:WY1, WX0:WX1]; ac = cands[i][WY0:WY1, WX0:WX1]
    qual = []
    per = {}
    for k, col in EXACT.items():
        mr = (ar[..., 0] == col[0]) & (ar[..., 1] == col[1]) & (ar[..., 2] == col[2])
        mc = (ac[..., 0] == col[0]) & (ac[..., 1] == col[1]) & (ac[..., 2] == col[2])
        n = int(mr.sum())
        per[k] = {'ref_px': n, 'cand_px': int(mc.sum())}
        if n >= THRESH[k]:
            ys, xs = np.nonzero(mr)
            qual.append((k, int(xs.min()) + WX0, int(ys.min()) + WY0, int(xs.max()) + WX0, int(ys.max()) + WY0, n))
    if not qual:
        continue
    x0 = min(q[1] for q in qual); y0 = min(q[2] for q in qual)
    x1 = max(q[3] for q in qual); y1 = max(q[4] for q in qual)
    rect = (max(WX0, x0 - 16), max(WY0, y0 - 16), min(WX1, x1 + 17) - max(WX0, x0 - 16), min(WY1, y1 + 17) - max(WY0, y0 - 16))
    m = masked_eval(i, rect)
    OUTLINE_ROI[rid] = {'rect': list(rect), 'qualifying': {q[0]: q[5] for q in qual}}
    entries.append({'id': rid, 'rect': list(rect), 'ref_px': per, 'qualifying': {q[0]: q[5] for q in qual},
                    'ssim': round(m['ssim'], 6), 'mae_rgb': round(m['mae_rgb'], 4),
                    'outline_recall': 0.0 if sum(p['cand_px'] for p in per.values()) == 0 else None})
add_class('outline', entries, {'roi': 'bbox of ref EXACT OutlineColors px (spritecolors×0.878) within world; red/green/blue/orange1>=500px, orange8/warmwhite>=150px; padded 16px',
                              'source': 'W2-R19-HIT-OUTLINE exact colors: red(224,4,0) green(8,158,10) blue(17,11,217) orange1(224,146,0) orange8(224,134,0) warmwhite(224,221,217)',
                              'caveat': 'ref01-06 excluded (blue exact 17-198px only, small clusters, cannot be separated from clothing/roof trim); ref18 outline sparse (orange8 250 + warmwhite 182 px in world). cand default exact count 0 in every frame -> recall 0'})

# 3) construction dust (data attachment hits), pad 96
for pref, name in [('construction', 'construction_dust'), ('smoke', 'smoke'), ('fire', 'fire')]:
    entries = []
    for i in range(18):
        rid = f'{i+1:02d}'
        rect, n = particle_rect(rid, pref, 96)
        if rect is None:
            continue
        m = masked_eval(i, rect)
        entries.append({'id': rid, 'rect': list(rect), 'hits': n, 'ssim': round(m['ssim'], 6), 'mae_rgb': round(m['mae_rgb'], 4)})
    add_class(name, entries, {'roi': 'bbox of on-screen data-attachment particle hits (fx,fy) +-96px, clipped to world',
                              'source': 'work/w2-r19-particles/analysis/particle_attachments.json',
                              'caveat': 'ROI is data-driven (particle attach anchors), NOT pixel-confirmed; fire_small_left hits include torches whose sprite is not visibly burning'})

# 4) AgeBar (default ON already; HUD group, listed for completeness)
ageUps = json.load(open(GUI / 'data/hud-extra.json'))['players']['1']['ageUps']
reftime = json.load(open(ROOT / 'playback/engine-spec/camera/reference-cameras.json'))['references']
agemap = {r['id']: r['frame_time_ms'] for r in reftime if r['id'] in [f'{k:02d}' for k in range(1, 19)]}
entries = []
for i in range(18):
    rid = f'{i+1:02d}'
    t = agemap[rid]
    up = next((u for u in ageUps if u['startMs'] <= t < u['endMs']), None)
    if up is None:
        continue
    rect = (625, 15, 188, 27)
    # HUD rect is outside WORLD; compute directly
    x, y, w, h = rect
    a = yl_ref[i][y:y + h, x:x + w]; b = yl_cand[i][y:y + h, x:x + w]
    s = float(np.mean(M.ssim_map_luma(a, b), dtype=np.float64))
    mae = float(np.mean(np.abs(refs[i][y:y + h, x:x + w] - cands[i][y:y + h, x:x + w]), dtype=np.float64))
    entries.append({'id': rid, 'time_ms': t, 'up': f"{up['from']}->{up['to']}", 'rect': list(rect),
                    'ssim': round(s, 6), 'mae_rgb': round(mae, 4)})
add_class('age_bar_default_on', entries, {'roi': '(625,15,188,27) HUD age bar (W3-AGEBAR doc)',
                                          'caveat': 'already default ON, HUD group; outside A7 world dynamic group — shown for completeness'})

result['classes'] = classes

print('\n== CLASS SUMMARY ==')
for k, v in classes.items():
    s = [e.get('ssim', e.get('ssim_mean')) for e in v['frames']]
    m = [e.get('mae_rgb', e.get('mae_rgb_mean')) for e in v['frames']]
    print(k, 'frames', v['n_frames'], 'ssim mean', round(float(np.mean(s)), 4) if s else None,
          'min', round(float(np.min(s)), 4) if s else None, 'max', round(float(np.max(s)), 4) if s else None,
          'mae', round(float(np.mean(m)), 3) if m else None)
    print('   ', [(e['id'], e.get('ssim', e.get('ssim_mean'))) for e in v['frames']])

ws = [result['frames'][f'{i:02d}']['world_ssim'] for i in range(1, 19)]
fs = [result['frames'][f'{i:02d}']['full_ssim'] for i in range(1, 19)]
print('world mean', round(float(np.mean(ws)), 6), 'full mean', round(float(np.mean(fs)), 6))
result['baseline'] = {'world_ssim_mean': round(float(np.mean(ws)), 6), 'full_ssim_mean': round(float(np.mean(fs)), 6),
                      'world_ssim_min': round(float(np.min(ws)), 6), 'world_ssim_max': round(float(np.max(ws)), 6)}

# appendix: what is the per-frame share of world pixels covered by each ROI mask (to judge key-zone size)
cov = {}
for k, v in classes.items():
    if k == 'age_bar_default_on':
        continue
    cov[k] = []
    for e in v['frames']:
        if 'rect' not in e:
            continue
        x, y, w, h = e['rect']
        x0 = max(WX0, x); y0 = max(WY0, y); x1 = min(WX1, x + w); y1 = min(WY1, y + h)
        cov[k].append(round((max(0, x1 - x0) * max(0, y1 - y0)) / ((WX1 - WX0) * (WY1 - WY0)), 4))
result['roi_world_fraction'] = cov

json.dump(result, open(OUT / 'a7-default-metrics-r45.json', 'w'), ensure_ascii=False, indent=1)
print('wrote', OUT / 'a7-default-metrics-r45.json')
