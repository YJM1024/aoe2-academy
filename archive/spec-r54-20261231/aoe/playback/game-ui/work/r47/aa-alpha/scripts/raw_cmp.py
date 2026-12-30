#!/usr/bin/env python3
"""R47-aa-alpha: compare the boolean-coverage AA (engine Combine o0.w) with the diagnostic raw-alpha AA
(?aa_cov=raw) on the 4 diagnostic frames and against the reference."""
import json, os
from PIL import Image, ImageChops
import numpy as np

ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
refs = {r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']: r for r in json.load(open(os.path.join(ROOT, 'playback/engine-spec/camera/reference-cameras.json')))['references'][:18]}
cap = json.load(open(os.path.join(W, 'results/capture_diag_raw.json')))
out = []
for r in cap['records']:
    if r['variant'] != 'raw':
        continue
    hid = r['id']
    ref = np.asarray(Image.open(os.path.join(ROOT, 'playback/reference', refs[hid]['path'])).convert('RGB')).astype(np.float32)
    comp = np.asarray(Image.open(os.path.join(W, 'shots/comp/comp-' + hid + '.png')).convert('RGB')).astype(np.float32)
    aa = np.asarray(Image.open(os.path.join(W, 'shots/aa/aa-' + hid + '.png')).convert('RGB')).astype(np.float32)
    raw = np.asarray(Image.open(os.path.join(W, 'shots/raw/raw-' + hid + '.png')).convert('RGB')).astype(np.float32)
    d = np.abs(aa - raw).sum(axis=2) > 0
    n = int(d.sum())
    ec = np.abs(comp - ref).mean(axis=2)
    ea = np.abs(aa - ref).mean(axis=2)
    er = np.abs(raw - ref).mean(axis=2)
    out.append({'id': hid, 'raw_vs_bool_changed_px': n,
                'meanAbs_aa_vs_raw': round(float(np.abs(aa - raw).mean()), 4),
                'mae_aa_full': round(float(ea.mean()), 4), 'mae_raw_full': round(float(er.mean()), 4),
                'mae_comp_full': round(float(ec.mean()), 4),
                'raw_closer_than_bool_px': int(((er < ea) & d).sum()), 'raw_farther_than_bool_px': int(((er > ea) & d).sum()),
                'raw_vs_aa_state': (r.get('aaDiag') or {}).get('cover')})
s = {'perFrame': out, 'summary': {
    'frames': len(out),
    'raw_vs_bool_changed_px_total': int(sum(x['raw_vs_bool_changed_px'] for x in out)),
    'aa_mae_full_mean': round(float(np.mean([x['mae_aa_full'] for x in out])), 4),
    'raw_mae_full_mean': round(float(np.mean([x['mae_raw_full'] for x in out])), 4),
    'comp_mae_full_mean': round(float(np.mean([x['mae_comp_full'] for x in out])), 4),
    'frames_raw_better_than_bool': int(sum(x['mae_raw_full'] < x['mae_aa_full'] for x in out)),
    'frames_bool_better_than_comp': int(sum(x['mae_aa_full'] < x['mae_comp_full'] for x in out)),
}}
json.dump(s, open(os.path.join(W, 'results/raw_cmp.json'), 'w'), indent=1)
print(json.dumps(s, indent=1))
