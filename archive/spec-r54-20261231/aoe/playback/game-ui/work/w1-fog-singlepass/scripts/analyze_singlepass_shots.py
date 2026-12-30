#!/usr/bin/env python3
"""Pixel-level attribution of the single-pass candidate vs old two-pass live (19cefd) shots, using the reconstructed
tile class map (scripts/simulate_singlepass.masks_for). Splits changed pixels into class0 / class1 / class2, and an
'interior' set (pixels whose 4-neighbours share the same class) vs a 1-px 'boundary band'. Also checks that the
candidate's interior class0 pixels equal the simulated 8-bit multiply floor(off*K/255+0.5) and that class1/class2
interiors are unchanged. Writes results/analyze-singlepass-shots.json."""
import json
import numpy as np
from pathlib import Path
import simulate_singlepass as sim
W = Path(__file__).resolve().parent.parent
K = np.array([128, 64, 0], dtype=np.float32)
out = []; tot = {k: 0 for k in ['class0_changed', 'class1_changed', 'class2_changed', 'band_changed', 'interior_class0', 'interior_class1', 'interior_class2', 'band']}
mx = {k: 0 for k in ['interior_class0', 'interior_class1', 'interior_class2', 'band']}
simdev = 0; simdev_n = 0
for i, sp in enumerate(sim.specs, 1):
    cls = sim.masks_for(sp)
    cand = sim.ms.load_rgb_1920x1080(str(W / f'shots/single-hd-{i:02d}.png')).astype(np.int16)
    live = sim.ms.load_rgb_1920x1080(str(W / f'shots/../..' / f'w1-fog-fast-default/shots/defaultlive-hd-{i:02d}.png')).astype(np.int16) if False else sim.ms.load_rgb_1920x1080(str(sim.OLD / f'defaultlive-hd-{i:02d}.png')).astype(np.int16)
    off = sim.ms.load_rgb_1920x1080(str(sim.OLD / f'defaultoff-hd-{i:02d}.png')).astype(np.int16)
    d = np.abs(cand - live).max(axis=2)
    # 4-neighbour same-class = interior; else boundary band (includes outer frame edge)
    same = np.ones_like(cls, dtype=bool)
    same[1:, :] &= cls[1:, :] == cls[:-1, :]; same[:-1, :] &= cls[1:, :] == cls[:-1, :]
    same[:, 1:] &= cls[:, 1:] == cls[:, :-1]; same[:, :-1] &= cls[:, 1:] == cls[:, :-1]
    band = ~same
    row = dict(name=f'{i:02d}')
    for c in (0, 1, 2):
        m = (cls == c) & ~band
        row[f'interior_class{c}_px'] = int(m.sum()); row[f'interior_class{c}_max'] = int(d[m].max()) if m.any() else 0; row[f'interior_class{c}_changed'] = int((d[m] > 0).sum())
        tot[f'interior_class{c}'] += int((d[m] > 0).sum()); mx[f'interior_class{c}'] = max(mx[f'interior_class{c}'], row[f'interior_class{c}_max'])
    row['band_px'] = int(band.sum()); row['band_max'] = int(d[band].max()); row['band_changed'] = int((d[band] > 0).sum())
    tot['band'] += int(band.sum()); tot['band_changed'] += row['band_changed']; mx['band'] = max(mx['band'], row['band_max'])
    # changed pixels by class (incl. band):
    for c in (0, 1, 2):
        m = cls == c; row[f'class{c}_changed'] = int((d[m] > 0).sum()); row[f'class{c}_max'] = int(d[m].max()) if m.any() else 0; tot[f'class{c}_changed'] += row[f'class{c}_changed']
    # candidate interior class0 vs 8-bit multiply of old OFF pixel (simulated formula)
    m0 = (cls == 0) & ~band
    pred = np.floor(off[m0].astype(np.float32) * K / 255.0 + 0.5).astype(np.int16)
    dv = np.abs(cand[m0] - pred); simdev = max(simdev, int(dv.max())); simdev_n += int((dv.max(axis=1) > 0).sum())
    row['interior0_vs_sim_max'] = int(dv.max())
    # interior class2 candidate vs old off (escape unchanged)
    m2 = (cls == 2) & ~band
    row['interior2_vs_off_max'] = int(np.abs(cand[m2] - off[m2]).max()) if m2.any() else 0
    out.append(row)
    print(f"{i:02d} interior0 changed={row['interior_class0_changed']}/{row['interior_class0_px']} max={row['interior_class0_max']} (vs sim max {row['interior0_vs_sim_max']}) | interior1 changed={row['interior_class1_changed']}/{row['interior_class1_px']} max={row['interior_class1_max']} | interior2 changed={row['interior_class2_changed']} max={row['interior_class2_max']} | band changed={row['band_changed']}/{row['band_px']} max={row['band_max']}")
summ = dict(K=K.tolist(), totals=tot, interior_max=mx, interior0_rounding_deviation_max=simdev, interior0_pixels_dev_from_sim=simdev_n, rows=out)
(W / 'results/analyze-singlepass-shots.json').write_text(json.dumps(summ, indent=1))
print('\nTOTALS', json.dumps(tot)); print('MAX', json.dumps(mx)); print('interior0 rounding deviation max', simdev, 'pixels', simdev_n)
