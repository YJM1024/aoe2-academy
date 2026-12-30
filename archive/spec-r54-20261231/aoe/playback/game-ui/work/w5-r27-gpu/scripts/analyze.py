#!/usr/bin/env python3
"""W5-R27 GPU N=9 analysis: read results/r27-gpu-r*.json, print medians + ranges, write results/summary.json"""
import json, glob, statistics, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(os.path.join(HERE, 'results', 'r27-gpu-r*.json')))
rows = []
for f in files:
    d = json.load(open(f))
    raf = d.get('perf', {}).get('raf', {})
    iv = raf.get('intervals') or {}
    it = d.get('perf', {}).get('interp', {})
    rd = d.get('render', {})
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
        'consoleErrors': len(d.get('consoleErrors') or []),
        'shot': (d.get('shot') or {}).get('sha256') if isinstance(d.get('shot'), dict) else d.get('shot'),
    })
def med(key):
    v = [r[key] for r in rows if isinstance(r.get(key), (int, float))]
    if not v: return None
    return {'n': len(v), 'median': statistics.median(v), 'min': min(v), 'max': max(v), 'values': v}
keys = ['fpsSteady', 'fpsOverall', 'raf_p50', 'raf_p90', 'raf_p99', 'playingDraws', 'traceN', 'activePaintRate', 'drawsPerSec', 'trueDrawMsPerDraw', 'minimapMsPerDraw', 'renderMsAvgPause']
out = {'schema': 'aoe-w5-r27-gpu-summary/1', 'n': len(rows), 'rows': rows,
       'stats': {k: med(k) for k in ['fpsSteady','fpsOverall','raf_p50','raf_p90','raf_p99','playingDraws','traceN','activePaintRate','drawsPerSec','trueDrawMsPerDraw','minimapMsPerDraw']},
       'gpuRenderer': next((r['gpuRenderer'] for r in rows if r['gpuRenderer']), None)}
json.dump(out, open(os.path.join(HERE, 'results', 'summary.json'), 'w'), indent=2, ensure_ascii=False)
print(json.dumps(out['stats'], indent=1))
for r in rows: print(r['label'], r['raf_p50'], r['raf_p90'], r['fpsSteady'], r['playingDraws'], r['trueDrawMsPerDraw'], r['gpuRenderer'][:60] if r['gpuRenderer'] else None)
