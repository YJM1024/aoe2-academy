#!/usr/bin/env python3
"""W3-R19-MENUS: byte/pixel comparison of screenshots captured in the same headless run.
No browser, no server: reads evidence/shots only, writes evidence/comparisons.json."""
import hashlib, json, os, sys
from PIL import Image, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, 'evidence', 'shots')
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def cmp_pair(label, a, b):
    pa, pb = os.path.join(S, a), os.path.join(S, b)
    if not (os.path.exists(pa) and os.path.exists(pb)):
        return {'name': label, 'a': a, 'b': b, 'missing': True, 'identical': False}
    ia, ib = Image.open(pa).convert('RGB'), Image.open(pb).convert('RGB')
    ha, hb = sha(pa), sha(pb)
    rec = {'name': label, 'a': a, 'b': b, 'sha256_a': ha, 'sha256_b': hb, 'bytes_a': os.path.getsize(pa), 'bytes_b': os.path.getsize(pb), 'size_a': list(ia.size), 'size_b': list(ib.size), 'identical': ha == hb}
    if ha != hb:
        if ia.size != ib.size:
            rec['diff'] = {'size_mismatch': True}
        else:
            d = ImageChops.difference(ia, ib)
            bbox = d.getbbox()
            r, g, b = d.split()
            mx = max(r.getextrema()[1], g.getextrema()[1], b.getextrema()[1])
            # count changed pixels
            mask = d.convert('L').point(lambda v: 255 if v else 0)
            hist = d.convert('L').histogram()
            nonzero = sum(hist[1:])
            rec['diff'] = {'bbox': list(bbox) if bbox else None, 'changed_pixels': nonzero, 'total_pixels': ia.size[0]*ia.size[1], 'max_channel_diff': mx}
    return rec
pairs = []
for n in ['01-f0-hud.png', '02-f2367-hud.png', '03-f6000-hud.png', '04-end-prompt.png', '05-end-hud-after-return.png', '06-stats-tab1.png', '06-stats-tab2.png', '06-stats-tab3.png', '06-stats-tab4.png', '06-stats-tab5.png', '06-stats-tab6.png', '07-back-to-hud.png']:
    pairs.append(cmp_pair('default-no-flag: baseline/' + n + ' vs trial-default/' + n, 'baseline/' + n, 'trial-default/' + n))
for n in ['08-default-after-icon-click.png', '09-default-after-esc.png', '10-default-after-api-attempts.png']:
    pairs.append(cmp_pair('default-no-flag no-op: baseline/05-end-hud-after-return.png vs trial-default/' + n, 'baseline/05-end-hud-after-return.png', 'trial-default/' + n))
pairs.append(cmp_pair('opt-in: HUD before open vs after Esc close', 'optin/A0c-hud-before-open.png', 'optin/A5-after-esc-closed.png'))
pairs.append(cmp_pair('opt-in: menu via icon click vs menu via Esc', 'optin/A2-menu-open-via-icon.png', 'optin/A6-menu-open-via-esc.png'))
out = {'method': 'sha256 byte equality first; if different, PIL RGB pixel diff (bbox, changed_pixels by non-zero L difference, max channel diff)', 'shots': {}, 'pairs': pairs}
for sub in ['baseline', 'trial-default', 'optin']:
    d = os.path.join(S, sub)
    out['shots'][sub] = {n: {'bytes': os.path.getsize(os.path.join(d, n)), 'sha256': sha(os.path.join(d, n))} for n in sorted(os.listdir(d)) if n.endswith('.png')}
json.dump(out, open(os.path.join(ROOT, 'evidence', 'comparisons.json'), 'w'), ensure_ascii=False, indent=1)
for p in pairs:
    print(('EQ  ' if p['identical'] else 'DIFF'), p['name'], '|', p.get('sha256_a', '')[:16], 'vs', p.get('sha256_b', '')[:16])
print('ALL IDENTICAL:', all(p['identical'] for p in pairs), '| pairs:', len(pairs))
