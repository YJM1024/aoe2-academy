#!/usr/bin/env python3
"""Summarize one score JSON: means, deltas, per-frame direction counts, state audit flags."""
import json, sys
from pathlib import Path
WORK = Path(__file__).resolve().parent.parent
def directions(per, key, sub):
    pos = neg = zero = 0; vals = []
    for fid, f in per.items():
        d = f['cand'][sub][key] - f['base'][sub][key]
        vals.append((fid, d))
        if d > 1e-9: pos += 1
        elif d < -1e-9: neg += 1
        else: zero += 1
    return pos, neg, zero, vals
for s in sys.argv[1:]:
    d = json.loads((WORK / s).read_text())
    print('==', s)
    for tag in d['variants']:
        v = d['variants'][tag]['summary']
        print(f"  {tag}: world luma={v['world_roi']['luma_ssim']:.5f} rgb={v['world_roi']['rgb_ssim']:.5f} mAEL={v['world_roi']['mae_luma']:.3f} | full luma={v['full']['luma_ssim']:.5f} rgb={v['full']['rgb_ssim']:.5f} mAEL={v['full']['mae_luma']:.3f} | hud luma={v['hud_union']['luma_ssim']:.5f} rgb={v['hud_union']['rgb_ssim']:.5f} mAEL={v['hud_union']['mae_luma']:.3f}")
    delta = d['delta_cand_minus_base']
    for n in ('world_roi', 'full', 'hud_union'):
        print('  delta', n, {k: round(v, 5) for k, v in delta[n].items()})
    per = d['per_frame']
    for sub, key in (('world_roi','luma_ssim'), ('world_roi','rgb_ssim'), ('full','luma_ssim'), ('hud_union','luma_ssim')):
        p, n, z, vals = directions(per, key, sub)
        print(f'  dir {sub}.{key}: +{p} -{n} 0={z} max={max(v for _,v in vals):+.5f} min={min(v for _,v in vals):+.5f}')
    print('  world luma per frame:', ' '.join(f"{fid[-2:]}:{v:+.5f}" for fid, v in directions(per,'luma_ssim','world_roi')[3]))
    print('  full luma per frame: ', ' '.join(f"{fid[-2:]}:{v:+.5f}" for fid, v in directions(per,'luma_ssim','full')[3]))
    for grp in ('playing','paused'):
        if 'group_'+grp in d:
            g = d['group_'+grp]['metrics']
            print(f'  {grp}: world={g["world_roi"]["delta_luma"]:+.5f} full={g["full"]["delta_luma"]:+.5f} hud={g["hud_union"]["delta_luma"]:+.5f} | base world={g["world_roi"]["base_luma"]:.5f} cand={g["world_roi"]["cand_luma"]:.5f}')
    sa = d['stateAudit']
    bad = []
    for k, a in sa.items():
        if a['expect'] == 'playing' and not (a.get('afterClickPlaying') is True or a.get('playing') is True): bad.append((k,'not-playing', a.get('afterClickPlaying'), a.get('playing')))
        if a['expect'] == 'paused' and a.get('playing') is not False: bad.append((k,'playing-in-paused', a.get('playing')))
        if a.get('dataFrame') != a.get('frame'): bad.append((k,'frame!=dataFrame', a.get('frame'), a.get('dataFrame')))
        if a.get('speed') != 1: bad.append((k,'speed',a.get('speed')))
    print('  stateAudit entries:', len(sa), 'bad:', bad[:10])
    print('  playing flags before shot:', {k: a.get('playing') for k, a in sorted(sa.items()) if a['expect']=='playing'})
