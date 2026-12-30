#!/usr/bin/env python3
"""R31 perf analysis: read results/r31-gpu-r*.json, print medians + ranges, write results/summary.json, compare with r29 baseline."""
import json, glob, statistics, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(os.path.join(HERE, 'results', 'r31-gpu-r*.json')))
rows = []
for f in files:
    d = json.load(open(f))
    raf = d.get('perf', {}).get('raf', {})
    iv = raf.get('intervals') or {}
    it = d.get('perf', {}).get('interp', {})
    rd = d.get('render', {})
    cps = {c.get('name'): c for c in d.get('memory', {}).get('checkpoints', [])}
    ck = lambda n, key: (cps.get(n, {}).get(key) if isinstance(cps.get(n), dict) else None)
    au = (cps.get('afterGc') or {}).get('audio') or {}
    rows.append({
        'label': d.get('label'), 'file': os.path.basename(f),
        'gpuRenderer': (d.get('gpu') or {}).get('devices', [{}])[0].get('deviceString'),
        'fpsSteady': raf.get('observedFpsSteady'), 'fpsOverall': raf.get('observedFpsOverall'),
        'raf_p50': iv.get('p50'), 'raf_p90': iv.get('p90'), 'raf_p99': iv.get('p99'), 'raf_n': iv.get('n'),
        'playingDraws': it.get('playingDraws'), 'traceN': it.get('traceN'),
        'activePaintRate': it.get('activePaintRate'),
        'drawsPerSec': rd.get('drawsPerSec'), 'trueDrawMsPerDraw': rd.get('trueDrawMsPerDraw'),
        'minimapMsPerDraw': rd.get('minimapMsPerDraw'), 'renderMsAvgAtPause': rd.get('renderMsAvgAtPause'),
        'windowMs': d.get('windowMs'), 'loadavgStart1': (d.get('loadavgAtStart') or [None])[0],
        'loadavgEnd1': (d.get('loadavgAtEnd') or [None])[0],
        'hostCpuPercentWindow': d.get('hostCpuPercentWindow'),
        'consoleErrors': len(d.get('consoleErrors') or []),
        'consoleWarnings': len(d.get('consoleWarnings') or []),
        'rssAfterGcMB': ck('afterGc', 'rss', 'totalRssMB') if False else (cps.get('afterGc') or {}).get('rss', {}).get('totalRssMB'),
        'heapAfterGcMB': ((cps.get('afterGc') or {}).get('cdp') or {}).get('heapUsage', {}).get('usedMB'),
        'audioSfx': au.get('sfx'), 'audioMusicApi': au.get('musicApi'), 'audioVoice': au.get('voice'),
        'musicError': ((cps.get('afterGc') or {}).get('audio', {}).get('music') or {}).get('error'),
        'musicEnabled': ((cps.get('afterGc') or {}).get('audio', {}).get('music') or {}).get('enabled'),
        'shot': (d.get('shot') or {}).get('sha256') if isinstance(d.get('shot'), dict) else d.get('shot'),
    })
def med(key):
    v = [r[key] for r in rows if isinstance(r.get(key), (int, float))]
    if not v: return None
    return {'n': len(v), 'median': statistics.median(v), 'min': min(v), 'max': max(v), 'values': v}
keys = ['fpsSteady','fpsOverall','raf_p50','raf_p90','raf_p99','playingDraws','traceN','activePaintRate','drawsPerSec','trueDrawMsPerDraw','minimapMsPerDraw','renderMsAvgAtPause','hostCpuPercentWindow','loadavgStart1','rssAfterGcMB','heapAfterGcMB']
out = {'schema': 'aoe-r31-gpu-summary/1', 'n': len(rows), 'rows': rows,
       'stats': {k: med(k) for k in keys},
       'gpuRenderer': next((r['gpuRenderer'] for r in rows if r['gpuRenderer']), None)}
json.dump(out, open(os.path.join(HERE, 'results', 'summary.json'), 'w'), indent=2, ensure_ascii=False)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'values'} for k, v in out['stats'].items() if v}, indent=1))
for r in rows: print(r['label'], r['fpsSteady'], r['trueDrawMsPerDraw'], r['playingDraws'], r['consoleErrors'], r['consoleWarnings'], r['loadavgStart1'])
