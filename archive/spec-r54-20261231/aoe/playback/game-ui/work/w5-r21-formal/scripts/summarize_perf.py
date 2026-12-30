#!/usr/bin/env python3
"""W5-R21 perf aggregation: reads results/r21-{prod,stock}-{1..6}.json (interleaved pairs) and writes
results/perf-r21-summary.json. Pure stdlib. Run with system python3."""
import json, os, statistics as st, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
REF = os.path.join(ROOT, '..', 'w5-r19-fps', 'results')


def load(p):
    try:
        return json.load(open(p))
    except Exception as e:
        return None


def num(x, nd=3):
    if x is None: return None
    if isinstance(x, bool): return x
    if isinstance(x, (int, float)):
        return round(x, nd) if isinstance(x, float) else x
    return x


def summarize_run(label, d):
    raf = d['perf']['raf']; si = raf.get('steadyIntervals') or {}
    render = d.get('render') or {}
    mem = {c['name']: {'at': c['at'], 'rssMB': num(c.get('rss', {}).get('totalRssMB'), 1), 'rendererRssMB': num((c.get('rss', {}).get('byType', {}) or {}).get('renderer', {}).get('rssMB'), 1), 'gpuRssMB': num((c.get('rss', {}).get('byType', {}) or {}).get('gpu', {}).get('rssMB'), 1), 'heapUsedMB': num((c.get('cdp', {}).get('heapUsage') or {}).get('usedMB'), 2), 'loadavg': [num(x, 2) for x in c.get('host', {}).get('loadavg', [])]} for c in d.get('memory', {}).get('checkpoints', [])}
    out = {
        'label': label, 'variant': 'prod85' if 'prod' in label else 'stockc6', 'pair': int(label.rsplit('-', 1)[1]),
        'appSha256': d['inputs'].get('appSha256'), 'app': d['inputs'].get('app'),
        'generatedAt': d.get('generated_at'), 'finishedAt': d.get('finishedAt'),
        'chromeVersion': d.get('chromeVersion'),
        'gpu': {'model': d.get('gpu', {}).get('modelName'), 'deviceId': d.get('gpu', {}).get('deviceId'), 'webglUnmaskedRenderer': d.get('webgl', {}).get('unmaskedRenderer')},
        'mode': d['inputs'].get('mode'), 'headless': d['inputs'].get('headless'), 'disableGpu': d['inputs'].get('disableGpu'), 'extraFlags': d['inputs'].get('extraFlags'),
        'viewport': d['inputs'].get('viewport'), 'query': d['inputs'].get('query'), 'frame': d['inputs'].get('frame'),
        'playMs': d['inputs'].get('playMs'), 'steadySkipMs': d['inputs'].get('steadySkipMs'), 'sampleMs': d['inputs'].get('sampleMs'),
        'fontWait': {k: d.get('fontWait', {}).get(k) for k in ('waitedMs', 'pages', 'decodes')},
        'gotoFrameMs': d.get('gotoFrameMs'), 'windowMs': d.get('windowMs'), 'pageWindowMs': num(d['perf'].get('pageWindowMs'), 1),
        'raf': {'callbacksInWindow': raf.get('callbacksInWindow'), 'playingCallbacks': raf.get('playingCallbacks'), 'n': si.get('n'),
                'min': si.get('min'), 'p50': si.get('p50'), 'p90': si.get('p90'), 'p99': si.get('p99'), 'max': si.get('max'), 'mean': si.get('mean'), 'sd': si.get('sd'),
                'over50': si.get('over50'), 'over100': si.get('over100'), 'over250': si.get('over250'),
                'observedFpsOverall': raf.get('observedFpsOverall'), 'observedFpsSteady': raf.get('observedFpsSteady'), 'steadyFpsFromP50': raf.get('steadyFpsFromP50'),
                'intervalsAll_n': (raf.get('intervals') or {}).get('n')},
        'drawsInWindow': render.get('drawsInWindow'), 'drawsPerSec': render.get('drawsPerSec'),
        'trueDrawMsPerDraw': render.get('trueDrawMsPerDraw'), 'minimapMsPerDraw': render.get('minimapMsPerDraw'), 'renderTotalMsAvgAtPause': render.get('renderTotalMsAvgAtPause'),
        'rendersBefore': render.get('rendersBefore'), 'rendersAtPause': render.get('rendersAtPause'),
        'hostCpuPercentWindow': d.get('hostCpuPercentWindow'), 'processCpuPlayWindow': d.get('processCpuPlayWindow'),
        'loadavgAtStart': [num(x, 2) for x in d.get('loadavgAtStart', [])], 'loadavgBeforePlay': [num(x, 2) for x in d.get('loadavgBeforePlay', [])], 'loadavgAtEnd': [num(x, 2) for x in d.get('loadavgAtEnd', [])],
        'memory': mem,
        'rssAfterGcMB': (mem.get('afterGc') or {}).get('rssMB'), 'rssPlay10sMB': (mem.get('play_10s') or {}).get('rssMB'), 'rssPlay20sMB': (mem.get('play_20s') or {}).get('rssMB'), 'rssAfterPauseMB': (mem.get('afterPause') or {}).get('rssMB'), 'rssAfterLoadMB': (mem.get('afterLoad') or {}).get('rssMB'), 'rssPrePlayMB': (mem.get('prePlay') or {}).get('rssMB'),
        'heapAfterGcMB': (mem.get('afterGc') or {}).get('heapUsedMB'),
        'consoleErrors': len(d.get('consoleErrors') or []), 'gcError': d.get('gcError'),
        'pixels': [{'frame': p.get('frame'), 'shotSha256': p.get('shotSha256'), 'mapHash': p.get('mapHash'), 'miniHash': p.get('miniHash')} for p in d.get('pixels', [])] if d.get('pixels') is not None else None,
        'transport': d.get('transport'),
        'file': os.path.relpath(os.path.join(RES, label + '.json'), ROOT),
    }
    return out


labels = []
for i in range(1, 7):
    labels += ['r21-prod-%d' % i, 'r21-stock-%d' % i]
runs = []
for lb in labels:
    d = load(os.path.join(RES, lb + '.json'))
    if d is None:
        continue
    runs.append(summarize_run(lb, d))

def agg(key, variant):
    vals = []
    for r in runs:
        if r['variant'] != variant: continue
        v = r
        for k in key.split('.'):
            v = (v or {}).get(k) if isinstance(v, dict) else None
        if isinstance(v, (int, float)) and not isinstance(v, bool): vals.append(v)
    if not vals: return None
    return {'n': len(vals), 'values': vals, 'median': round(st.median(vals), 3), 'mean': round(st.mean(vals), 3), 'min': min(vals), 'max': max(vals), 'sd': round(st.stdev(vals), 3) if len(vals) > 1 else None}

metrics = {
    'raf.n': 'raf.n', 'raf.p50': 'raf.p50', 'raf.p90': 'raf.p90', 'raf.p99': 'raf.p99', 'raf.max': 'raf.max', 'raf.mean': 'raf.mean', 'raf.sd': 'raf.sd', 'raf.over50': 'raf.over50', 'raf.over100': 'raf.over100', 'raf.over250': 'raf.over250',
    'raf.callbacksInWindow': 'raf.callbacksInWindow', 'raf.observedFpsSteady': 'raf.observedFpsSteady',
    'drawsInWindow': 'drawsInWindow', 'drawsPerSec': 'drawsPerSec', 'trueDrawMsPerDraw': 'trueDrawMsPerDraw', 'minimapMsPerDraw': 'minimapMsPerDraw',
    'windowMs': 'windowMs', 'gotoFrameMs': 'gotoFrameMs', 'hostCpuPercentWindow': 'hostCpuPercentWindow',
    'rssAfterLoadMB': 'rssAfterLoadMB', 'rssPrePlayMB': 'rssPrePlayMB', 'rssPlay10sMB': 'rssPlay10sMB', 'rssPlay20sMB': 'rssPlay20sMB', 'rssAfterPauseMB': 'rssAfterPauseMB', 'rssAfterGcMB': 'rssAfterGcMB', 'heapAfterGcMB': 'heapAfterGcMB',
}
by_variant = {}
for variant in ('prod85', 'stockc6'):
    by_variant[variant] = {name: agg(key, variant) for name, key in metrics.items()}
    by_variant[variant]['loadavgBeforePlay'] = [r['loadavgBeforePlay'] for r in runs if r['variant'] == variant]
    by_variant[variant]['loadavgAtEnd'] = [r['loadavgAtEnd'] for r in runs if r['variant'] == variant]
    by_variant[variant]['fontWaitMs'] = [r['fontWait'].get('waitedMs') for r in runs if r['variant'] == variant]

# per-pair comparisons (interleaved pairs)
pairs = []
for i in range(1, 7):
    p = next((r for r in runs if r['variant'] == 'prod85' and r['pair'] == i), None)
    s = next((r for r in runs if r['variant'] == 'stockc6' and r['pair'] == i), None)
    pc = [r['label'] for r in runs if r['pair'] == i]
    row = {'pair': i, 'runOrder': pc}
    if p and s:
        row.update({
            'prod_drawsPerSec': p['drawsPerSec'], 'stock_drawsPerSec': s['drawsPerSec'],
            'prod_rafP50': p['raf']['p50'], 'stock_rafP50': s['raf']['p50'], 'prod_rafP90': p['raf']['p90'], 'stock_rafP90': s['raf']['p90'],
            'prod_trueDrawMsPerDraw': p['trueDrawMsPerDraw'], 'stock_trueDrawMsPerDraw': s['trueDrawMsPerDraw'],
            'prod_rssAfterGcMB': p['rssAfterGcMB'], 'stock_rssAfterGcMB': s['rssAfterGcMB'],
        })
    pairs.append(row)

# references: R20 (single prod run 85) and R19 clean runs
refs = {}
for name, fn in [('r20_default_clean', 'r20-default-clean.json'), ('r19_base_clean_stock', 'r19-base-clean.json'), ('r19_opt2_clean', 'r19-opt2-clean.json')]:
    d = load(os.path.join(REF, fn))
    if not d: continue
    raf = d['perf']['raf']; si = raf.get('steadyIntervals') or {}
    refs[name] = {'file': os.path.join('..', 'w5-r19-fps', 'results', fn), 'appSha256': (d.get('inputs') or {}).get('appSha256'),
                  'rafSteady': {k: si.get(k) for k in ('n', 'p50', 'p90', 'p99', 'max', 'over50')}, 'callbacksInWindow': raf.get('callbacksInWindow'),
                  'drawsInWindow': (d.get('render') or {}).get('drawsInWindow'), 'drawsPerSec': (d.get('render') or {}).get('drawsPerSec'), 'trueDrawMsPerDraw': (d.get('render') or {}).get('trueDrawMsPerDraw'),
                  'loadavgBeforePlay': d.get('loadavgBeforePlay'), 'gotoFrameMs': d.get('gotoFrameMs'),
                  'pixels': [{'frame': p.get('frame'), 'shotSha256': p.get('shotSha256'), 'mapHash': p.get('mapHash'), 'miniHash': p.get('miniHash')} for p in d.get('pixels', [])] if d.get('pixels') is not None else None}

prod = [r for r in runs if r['variant'] == 'prod85']; stock = [r for r in runs if r['variant'] == 'stockc6']
out = {
    'schema': 'aoe-w5-r21-perf-summary/1',
    'generatedAt': __import__('datetime').datetime.now().astimezone().isoformat(timespec='seconds'),
    'design': {'pairs': 6, 'runsTotal': 12, 'order': 'pair i odd: prod85 then stockc6; even: stockc6 then prod85 (interleaved A/B to control drift)',
               'flags': 'headless=new (forced + asserted in bench-gpu.mjs), GPU on (ANGLE Metal), no --disable-gpu; viewport 1920x1080@1; gotoFrame(1200); play 30s at 1x; steady window skips first 5s; memory sampled every 10s; fresh private upstream server + fresh Chrome profile per run',
               'products': {'prod85': 'playback/game-ui/public/app.js sha256 85d7aa84… (253211 B)', 'stockc6': 'R14/R19 stock bytes sha256 c6b32502… (250927 B) from work/w5-r19-fps/snapshot/app.js'},
               'pixelsNote': 'only r21-prod-1 and r21-stock-1 ran with --pixels 1200,1800 (a post-measurement screenshot step). On this host the first post-pause full-page GPU screenshot took ~5 extra minutes per run; the remaining 10 runs omit it. Perf flags/window are identical. Pixel parity evidence: 18-anchor run + r21-prod-1 pixels == R20 default-clean pixels.'},
    'completed': {'prod85': [r['label'] for r in prod], 'stockc6': [r['label'] for r in stock], 'nProd': len(prod), 'nStock': len(stock), 'nTotal': len(runs)},
    'runs': runs, 'aggregate': by_variant, 'pairs': pairs, 'references': refs,
}
json.dump(out, open(os.path.join(RES, 'perf-r21-summary.json'), 'w'), ensure_ascii=False, indent=1)
print('runs', len(runs), 'prod', len(prod), 'stock', len(stock))
for v in ('prod85', 'stockc6'):
    a = by_variant[v]
    print(v, 'rafSteady', {k: (a['raf.' + k] or {}).get('median') for k in ('n', 'p50', 'p90', 'p99', 'max')}, 'draws/s', (a['drawsPerSec'] or {}).get('median'), 'trueDraw', (a['trueDrawMsPerDraw'] or {}).get('median'), 'rssAfterGc', (a['rssAfterGcMB'] or {}).get('median'))
