#!/usr/bin/env python3
"""R46-world-gap: on pixels changed by the AA pass, does AA move toward the reference?"""
import json, glob, os
from PIL import Image
import numpy as np

ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
refs = json.load(open(os.path.join(ROOT, 'playback/engine-spec/camera/reference-cameras.json')))['references'][:18]
out = []
for r in refs:
    hid = r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']
    ref = np.asarray(Image.open(os.path.join(ROOT, 'playback/reference', r['path'])).convert('RGB')).astype(np.float32)
    comp = np.asarray(Image.open(os.path.join(W, 'shots/comp/comp-' + hid + '.png')).convert('RGB')).astype(np.float32)
    aa = np.asarray(Image.open(os.path.join(W, 'shots/aa/aa-' + hid + '.png')).convert('RGB')).astype(np.float32)
    d = np.abs(comp - aa).sum(axis=2) > 0
    n = int(d.sum())
    ec = np.abs(comp - ref).mean(axis=2)[d]
    ea = np.abs(aa - ref).mean(axis=2)[d]
    out.append({'id': hid, 'changed_px': n,
                'err_comp_on_changed': round(float(ec.mean()), 3),
                'err_aa_on_changed': round(float(ea.mean()), 3),
                'aa_closer_px': int((ea < ec).sum()), 'aa_farther_px': int((ea > ec).sum()),
                'delta': round(float((ea - ec).mean()), 4)})
    out[-1]['closer_frac'] = round(out[-1]['aa_closer_px'] / max(1, n), 3)

s = {'perFrame': out}
s['summary'] = {
    'changed_px_total': int(sum(x['changed_px'] for x in out)),
    'aa_closer_px_total': int(sum(x['aa_closer_px'] for x in out)),
    'aa_farther_px_total': int(sum(x['aa_farther_px'] for x in out)),
    'err_delta_mean': round(float(np.mean([x['delta'] for x in out])), 3),
    'frames_aa_closer_majority': int(sum(x['aa_closer_px'] > x['aa_farther_px'] for x in out)),
}
json.dump(s, open(os.path.join(W, 'results/edge_err.json'), 'w'), indent=1)
print(json.dumps(s['summary'], indent=1))
for x in out: print(x['id'], x['changed_px'], x['err_comp_on_changed'], x['err_aa_on_changed'], x['closer_frac'], x['delta'])
