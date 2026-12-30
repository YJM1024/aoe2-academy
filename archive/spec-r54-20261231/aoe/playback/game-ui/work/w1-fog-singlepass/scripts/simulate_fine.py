#!/usr/bin/env python3
"""Fine sweep of class0 multiply colour K around (128,64,0) using the cached simulation (no captures).
Objectives: world SSIM (primary, target >=.499 / not worse than old default .499931), full SSIM (not worse than old
default .519979 ideally), MAE, fog-zone vs old live maxdiff. Writes results/simulate-fine.json."""
import json, sys
from pathlib import Path
import simulate_singlepass as sim
import numpy as np
W = Path(__file__).resolve().parent.parent
cache = sim.build_cache()
base = sim.summarize(cache, lambda c: c['live']); offr = sim.summarize(cache, lambda c: c['off'])
sim.pr('OLD defaultlive 19cefd', base); sim.pr('old OFF baseline', offr)
cands = [(96,48,0),(112,56,0),(128,64,0),(144,72,0),(160,80,0),(176,88,0),(192,96,0),(208,104,0),(224,112,0),(240,120,0),(255,127,0),
         (128,48,0),(128,80,0),(128,96,0),(128,64,12),(128,64,24),(128,64,36),(144,84,16),(144,72,24),(160,72,0),(160,88,16),(176,72,0)]
rows = []
for k in cands:
    r = sim.summarize(cache, lambda c, k=k: sim._apply(c, k)); sim.pr(f'single k={k}', r, base); r['k'] = list(k); rows.append(r)
json.dump(dict(old_live=base, old_off={kk: vv for kk, vv in offr.items() if kk != 'per_world'}, sweep=[{kk: vv for kk, vv in r.items() if kk != 'per_world'} for r in rows]), open(W/'results/simulate-fine.json','w'), indent=1)
print('FINE_SWEEP_DONE')
