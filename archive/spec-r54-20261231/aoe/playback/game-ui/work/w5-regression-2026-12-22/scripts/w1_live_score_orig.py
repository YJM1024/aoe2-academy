#!/usr/bin/env python3
"""Score LIVE screenshots captured through the real viewer + ?grade= URL params (official measure_ssim.py)."""
import json, sys, hashlib
from pathlib import Path
import numpy as np
ROOT=Path('/Users/yangjunmin/dsh-workspaces/aoe'); sys.path.insert(0,str(ROOT/'verification/pixel-baseline')); import measure_ssim as ms
W=ROOT/'playback/game-ui/work/w1-gap-2026-12-22'; SH=W/'live-shots'; ROI=(340,100,1530,940); x0,y0,x1,y1=ROI
cams=json.loads((ROOT/'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
def rgb(p): return ms.load_rgb_1920x1080(p)
refs={r['id']:rgb(ROOT/'playback/reference'/r['path']) for r in cams}
dr=json.load(open(W/'grade-ab.json')); off=next(v for v in dr['variants'] if v['id']=='base')['per']
modes=['base','warm','warm86m4']
res={}
for m in modes:
    per=[]
    for r in cams:
        i=r['id']; A=refs[i]; B=rgb(SH/f'{m}-hd-{i}.png')
        yA=ms.rgb_to_luma(A); yB=ms.rgb_to_luma(B)
        per.append(dict(id=i,camera=r['camera'],world=ms.mean_ssim_luma(yA[y0:y1,x0:x1],yB[y0:y1,x0:x1]),full=ms.mean_ssim_luma(yA,yB),
                        mae_luma=float(np.abs(yA[y0:y1,x0:x1]-yB[y0:y1,x0:x1]).mean()),mae_rgb=float(np.abs(A[y0:y1,x0:x1].astype(np.float32)-B[y0:y1,x0:x1]).mean())))
    res[m]=per
summary={}
print('mode       world_mean  dWorld    dMin     n+  full_mean  dFull     mae_luma mae_rgb')
for m in modes:
    per=res[m]; b=res['base']
    wm=float(np.mean([p['world'] for p in per])); fm=float(np.mean([p['full'] for p in per]))
    ds=[p['world']-q['world'] for p,q in zip(per,b)]
    summary[m]=dict(world=wm,full=fm,mae_luma=float(np.mean([p['mae_luma'] for p in per])),mae_rgb=float(np.mean([p['mae_rgb'] for p in per])),delta_world=float(np.mean(ds)) if m!='base' else 0.0,delta_min=float(np.min(ds)) if m!='base' else 0.0,n_pos=int(sum(d>0 for d in ds)) if m!='base' else 0,delta_full=(fm-summary['base']['full']) if m!='base' else 0.0)
    s=summary[m]; print(f"{m:10s} {wm:.6f} {s['delta_world']:+.6f} {s['delta_min']:+.6f} {s['n_pos']:2d}  {fm:.6f} {s['delta_full']:+.6f} {s['mae_luma']:.3f} {s['mae_rgb']:.3f}")
for m in modes[1:]:
    ds=[round(p['world']-q['world'],4) for p,q in zip(res[m],res['base'])]; summary[m]['per_frame_delta_world']=ds
    print(m,'per-frame dWorld:', ' '.join(f"{r['id']}:{d:+.3f}" for r,d in zip(cams,ds)))
# offline vs live (same frames)
print('\nOFFLINE vs LIVE world SSIM (delta = live - offline_grade):')
offmap={m:next(v for v in dr['variants'] if v['id']==(m if m!='base' else 'base')) for m in modes}
for m in modes:
    diffs=[]
    for p in res[m]:
        o=next(q for q in offmap[m]['per'] if q['id']==p['id']); diffs.append(p['world']-o['world'])
    print(f"  {m:10s} offline_mean={np.mean([q['world'] for q in offmap[m]['per']]):.6f} live_mean={summary[m]['world']:.6f} meanDiff={np.mean(diffs):+.6f} range=[{min(diffs):+.4f},{max(diffs):+.4f}]")
# rollback: off must equal base byte-for-byte
print('\nROLLBACK ?grade=off vs base:')
roll={}
for i in ('01','09','18'):
    hb=hashlib.sha256((SH/f'base-hd-{i}.png').read_bytes()).hexdigest(); ho=hashlib.sha256((SH/f'off-hd-{i}.png').read_bytes()).hexdigest()
    A=rgb(SH/f'base-hd-{i}.png'); B=rgb(SH/f'off-hd-{i}.png'); same=bool(np.array_equal(A,B)); roll[i]=dict(same_bytes=hb==ho,same_pixels=same); print(' ',i,'bytes_equal',hb==ho,'pixels_equal',same)
# effect check: warm == clip(g*base+b) on non-DOM pixels; HUD/DOM areas unchanged
print('\nEFFECT check (live screenshots):')
pres={'warm':([1.026,0.953,0.835],0),'warm86m4':([1.03*0.86,0.95*0.86,0.835*0.86],-4)}
eff={}
for m in ('warm','warm86m4'):
    g,b=pres[m]; fr=[]; domsame=[]; changed=[]
    for r in cams:
        i=r['id']; A=rgb(SH/f'base-hd-{i}.png').astype(np.float32); B=rgb(SH/f'{m}-hd-{i}.png').astype(np.float32)
        pred=np.clip(A*np.array(g,np.float32)+b,0,255)
        d=np.abs(B-pred).max(axis=2)
        roi=d[y0:y1,x0:x1]; fr.append(float((roi<=1.01).mean()))
        # DOM HUD strips that a canvas post-pass must NOT change: left resource/widget panel (x<330) and right panel (x>1540) & top bar (y<60)
        strips=[(slice(0,60),slice(0,1920)),(slice(60,1080),slice(0,330)),(slice(60,1080),slice(1540,1920))]
        domsame.append(float(np.mean([ (np.abs(A[s]-B[s]).max()<=0).mean() for s in strips])))
        changed.append(float((np.abs(A-B).max(axis=2)[y0:y1,x0:x1]>0).mean()))
    eff[m]=dict(formula_match_le1_in_world_roi=float(np.mean(fr)),dom_strips_unchanged_fraction=float(np.mean(domsame)),world_roi_changed_fraction=float(np.mean(changed)))
    print(f"  {m}: formula clip(g*base+b) match<=1: {np.mean(fr)*100:.2f}% of world ROI; DOM strips unchanged: {np.mean(domsame)*100:.2f}%; changed px in ROI: {np.mean(changed)*100:.1f}%")
# page errors from live reports
print('\nProbe reports:')
for m in ('base','warm','warm86m4','off'):
    j=json.load(open(W/f'live-{m}-report.json')); errs=[o for o in j['out'] if o.get('pageErrors')]
    print(f"  {m}: shots={len(j['out'])} runtimeErrors={len(j['errors'])} pageErrors={len(errs)}")
out=dict(schema='aoe-w1-world-grade-live-ab/1',url='http://127.0.0.1:54420/',live=True,summary=summary,per_frame=res,rollback=roll,effect=eff,
         note='LIVE screenshots from real viewer with ?grade= param; official measure_ssim.py; app.js sha256 6bd100c8... after opt-in block')
json.dump(out,open(W/'live-ab.json','w'),ensure_ascii=False,indent=1)
print('wrote live-ab.json')
