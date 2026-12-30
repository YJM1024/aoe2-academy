#!/usr/bin/env python3
"""W1-FOG-SINGLEPASS N-run matrix summary from results/perf/<arm>-<i>.json (arms oldoff / olddefault / default).
Mechanical environment-disturbance flag (pre-declared before looking at round 6-10): a run is CLEAN iff
  6300 <= windowMs <= 6600  AND  minimapMsPerDraw < 1.0
(windowMs is the measured bench window, normally ~6.45 s; a stretched window = timer/host stall. minimapMsPerDraw is the
per-draw cost of drawMinimap(), normally 0.13-0.22 ms; isolated 6.6-6.8 ms spikes inflate trueDrawMsPerDraw only).
Writes results/matrix-summary.json and results/perf-table.md; prints the tables."""
import json, statistics as st
from pathlib import Path
W = Path(__file__).resolve().parent.parent
ARMS = ['oldoff', 'olddefault', 'default']
TITLE = {'oldoff': 'oldoff (production 8907, fog off)', 'olddefault': 'olddefault (19cefd45 two-pass drawImage, default on)', 'default': 'singlepass (538edfd4 single multiply, default on)'}
def med(v): return float(st.median(v)) if v else None
def getf(r, path):
    x = r
    for k in path: x = (x or {}).get(k) if isinstance(x, dict) else None
    return x if x is not None else 0
M = [('trueDrawMsPerDraw', ('render','trueDrawMsPerDraw')), ('legacyDrawMsPerDraw_exclMinimap', ('render','legacyRenderMsPerDraw')), ('minimapMsPerDraw', ('render','minimapMsPerDraw')),
     ('draws_playing', ('interp','playingDraws')), ('activeDraws', ('interp','activeDraws')), ('activePaintRate', ('interp','activePaintRate')), ('rafActiveRate', ('raf','activeRafRate')),
     ('rafN', ('raf','intervalsMs','n')), ('rafP50', ('raf','intervalsMs','p50')), ('rafP90', ('raf','intervalsMs','p90')),
     ('fogApplies', ('fogAfter','applies')), ('fogFetched', ('fogAfter','fetched')), ('fogFetchErrors', ('fogAfter','fetchErrors')), ('fogFailed', ('fogAfter','failed')), ('fastLayersBuilt', ('fogAfter','fastLayersBuilt')),
     ('applyMsTotal', ('fogAfter','applyMsTotal')), ('fastBuildMsTotal', ('fogAfter','fastBuildMsTotal')), ('windowMs', ('windowMs',)), ('pauseMs', ('pause','pauseMs')), ('load1', ('loadavgAtStart', 0))]
rows = {}; summary = {}
for arm in ARMS:
    rs = []
    for i in range(1, 11):
        p = W / 'results/perf' / f'{arm}-{i}.json'
        if not p.exists(): break
        r = json.load(open(p)); row = dict(label=r['label'], run=i, **{k: getf(r, pth) for k, pth in M}, consoleErrors=r.get('consoleErrors') or [], fatal=r.get('fatal'), compositor=(r.get('fogAfter') or {}).get('compositor'))
        row['clean'] = bool(6300 <= row['windowMs'] <= 6600 and row['minimapMsPerDraw'] < 1.0)
        row['flag'] = '' if row['clean'] else (';'.join([x for x, c in [('windowStretched', not (6300 <= row['windowMs'] <= 6600)), ('minimapOutlier', row['minimapMsPerDraw'] >= 1.0)] if c]))
        rs.append(row)
    rows[arm] = rs
    def agg(key, which):
        v = [r[key] for r in rs if (which == 'all' or r['clean'])]
        return dict(n=len(v), median=med(v), min=min(v), max=max(v), values=v)
    summary[arm] = {k: dict(all=agg(k, 'all'), clean=agg(k, 'clean')) for k, _ in M}
    summary[arm]['cleanLabels'] = [r['label'] for r in rs if r['clean']]; summary[arm]['excludedLabels'] = [r['label'] for r in rs if not r['clean']]
(W / 'results/matrix-summary.json').write_text(json.dumps(dict(arms=ARMS, cleanRule='6300<=windowMs<=6600 and minimapMsPerDraw<1.0', rows=rows, summary=summary), indent=1))

L = []
L.append('### 逐次运行（N=10，交替顺序 oldoff → olddefault → default；headless --disable-gpu，1920x1080，frame 1200 动画段）\n')
L.append('| run | arm | windowMs | pauseMs | trueDraw ms | legacyDraw ms(excl minimap) | minimap ms | draws | active | rAF n | rAF p50 | rAF p90 | fog applies | fetched | fetchErrors | clean |')
L.append('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
for arm in ARMS:
    for r in rows[arm]:
        L.append(f"| {r['run']} | {arm} | {r['windowMs']:.0f} | {r['pauseMs']:.0f} | {r['trueDrawMsPerDraw']:.2f} | {r['legacyDrawMsPerDraw_exclMinimap']:.2f} | {r['minimapMsPerDraw']:.2f} | {r['draws_playing']} | {r['activeDraws']}/{r['draws_playing']} ({r['activePaintRate']:.3f}) | {r['rafN']} | {r['rafP50']:.1f} | {r['rafP90']:.1f} | {r['fogApplies']} | {r['fogFetched']} | {r['fogFetchErrors']} | {'yes' if r['clean'] else 'NO (' + r['flag'] + ')'} |")
L.append('')
L.append('### 中位数（全部 N=10 / 仅 clean 子集）\n')
L.append('| 指标 | oldoff all | olddefault all | singlepass all | oldoff clean | olddefault clean | singlepass clean |')
L.append('|---|---:|---:|---:|---:|---:|---:|')
for k, _ in M:
    if k in ('rafActiveRate', 'fogFetched', 'fogFailed', 'applyMsTotal', 'fastBuildMsTotal', 'load1'): continue
    s = summary
    def f(a, w, nd=2):
        v = s[a][k][w]['median']; return ('{:.%df}' % nd).format(v)
    L.append(f"| {k} | {f('oldoff','all')} | {f('olddefault','all')} | {f('default','all')} | {f('oldoff','clean')} | {f('olddefault','clean')} | {f('default','clean')} |")
L.append('')
L.append('clean 子集: oldoff = ' + ', '.join(summary['oldoff']['cleanLabels']) + f" (n={summary['oldoff']['cleanLabels'].__len__()}); olddefault = " + ', '.join(summary['olddefault']['cleanLabels']) + f" (n={summary['olddefault']['cleanLabels'].__len__()}); default = " + ', '.join(summary['default']['cleanLabels']) + f" (n={summary['default']['cleanLabels'].__len__()}).")
L.append('excluded: oldoff = ' + ', '.join(summary['oldoff']['excludedLabels']) + '; olddefault = ' + ', '.join(summary['olddefault']['excludedLabels']) + '; default = ' + ', '.join(summary['default']['excludedLabels']) + '.')
(W / 'results/perf-table.md').write_text('\n'.join(L) + '\n')
print('\n'.join(L))
