#!/usr/bin/env python3
"""W5-R19 APMB64 GATE — bench2 paired analysis (frozen definitions from prereg/PREREG.md).
Reads results/bench2-r{1..6}-{base,cand}.json; prints per-arm stats, paired deltas, bootstrap 90% CI (seed 20261222, 10000).
NOTE: environment/network timings (readyObservedMs, appLoadMsAtReady, gotoFrameMs) are same-env only under loopback incident."""
import json, os, random, statistics as st, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
N = 6; SEED = 20261222; B = 10000

def load(label):
    p = os.path.join(RES, label + '.json')
    if not os.path.exists(p): return None
    return json.load(open(p))

def cps(r): return {c['name']: c for c in r['memory']['checkpoints']}

def metrics(r):
    c = cps(r); ap = (c['afterSeek'].get('app') or {}).get('ap') or {}; apPause = (c['afterPause'].get('app') or {}).get('ap') or {}
    heap = lambda cp: (cp.get('cdp', {}).get('heapUsage') or {}).get('usedMB')
    rp = r.get('rssPoll') or {}; ph = rp.get('phases') or {}
    return {
        'steadyFps': r['perf']['raf']['observedFpsSteady'],
        'rafP50': r['perf']['raf']['steadyIntervals']['p50'] if r['perf']['raf'].get('steadyIntervals') else None,
        'rafP90': r['perf']['raf']['steadyIntervals']['p90'] if r['perf']['raf'].get('steadyIntervals') else None,
        'rafMax': r['perf']['raf']['steadyIntervals']['max'] if r['perf']['raf'].get('steadyIntervals') else None,
        'over50': r['perf']['raf']['steadyIntervals'].get('over50') if r['perf']['raf'].get('steadyIntervals') else None,
        'trueDrawMs': r['render']['trueDrawMsPerDraw'],
        'drawsPerSec': r['render']['drawsPerSec'],
        'draws': r['render']['drawsInWindow'],
        'gotoFrameMs': r['gotoFrameMs'],
        'loadMs': r['loadTiming']['appLoadMsAtReady'],
        'readyObservedMs': r['loadTiming']['readyObservedMs'],
        'peakPixelsMB': ap.get('peakPixelsMB'), 'peakCommittedMB': ap.get('peakCommittedMB'), 'peakTotalMB': ap.get('peakTotalMB'),
        'peakPixelsAfterPause': apPause.get('peakPixelsMB'),
        'loadedImgsAfterSeek': ap.get('loadedImgs'), 'loadedImgsAfterPause': apPause.get('loadedImgs'),
        'selectedEffectiveBytesMB': (ap.get('scheduler') or {}).get('selectedEffectiveBytesMB') if isinstance(ap.get('scheduler'), dict) else None,
        'selectedPages': (ap.get('scheduler') or {}).get('selectedPages') if isinstance(ap.get('scheduler'), dict) else None,
        'selectedImages': (ap.get('scheduler') or {}).get('selectedImages') if isinstance(ap.get('scheduler'), dict) else None,
        'admissionViolations': ap.get('admissionViolations'), 'failedImgs': ap.get('failedImgs'), 'errorsAtSeek': (c['afterSeek'].get('app') or {}).get('error'),
        'rssAfterLoad': c['afterLoad']['rss']['totalRssMB'],
        'rssAfterSeek': c['afterSeek']['rss']['totalRssMB'],
        'rssAfterPause': c['afterPause']['rss']['totalRssMB'],
        'rssAfterGc': c['afterGc']['rss']['totalRssMB'],
        'rssPlayPeak': (ph.get('play') or {}).get('maxMB'),
        'rssSeekPeak': (ph.get('seek') or {}).get('maxMB'),
        'rssAllPeak': max([s['rssMB'] for s in (rp.get('samples') or [])], default=None),
        'heapAfterSeek': heap(c['afterSeek']), 'heapAfterPause': heap(c['afterPause']), 'heapAfterGc': heap(c['afterGc']),
        'heapPeakCheckpoint': max([heap(v) or 0 for v in c.values()]),
        'fatal': bool(r.get('fatal')), 'exploratory': r.get('exploratory'),
        'load1Start': r['quiet']['load1AtStart'], 'hostCpuStart1s': r['quiet'].get('hostCpuPercentStart1s'),
        'hostCpuWindow': r.get('hostCpuPercentWindow'), 'loadavgBeforePlay': r.get('loadavgBeforePlay'),
        'gpu': (r['quiet'].get('gpuRenderer') or ''),
        'budgetMB': r['armCheck']['budgetMB'], 'expectBudget': r['armCheck']['expectBudgetMB'],
        'frames': r['perf']['frames'], 'frameCount': (c['afterSeek'].get('app') or {}).get('frameCount'),
    }

def boot_ci(vals, n=B, seed=SEED):
    rnd = random.Random(seed); out = []
    for _ in range(n):
        s = [vals[rnd.randrange(len(vals))] for _ in vals]; out.append(st.median(s))
    out.sort(); return out[int(0.05 * n)], out[int(0.95 * n)]

def main():
    pairs = []
    rows = {}
    for i in range(1, N + 1):
        b = load(f'bench2-r{i}-base'); c = load(f'bench2-r{i}-cand')
        rows[i] = (b, c)
        if b and c: pairs.append((i, metrics(b), metrics(c)))
    out = {'schema': 'aoe-w5-r19-apmb64-gate-analysis/1', 'seed': SEED, 'bootstrap': B, 'pairs': []}
    keys = None
    for i, mb, mc in pairs:
        if keys is None: keys = [k for k in mb.keys() if isinstance(mb[k], (int, float)) and k not in ('budgetMB', 'expectBudget', 'load1Start', 'hostCpuStart1s', 'hostCpuWindow', 'loadavgBeforePlay')]
        out['pairs'].append({'round': i, 'base': {k: mb[k] for k in keys if k in mb}, 'cand': {k: mc[k] for k in keys if k in mc}})
    table = {}
    for k in keys:
        b = [mb[k] for _, mb, mc in pairs if isinstance(mb.get(k), (int, float)) and isinstance(mc.get(k), (int, float))]
        c = [mc[k] for _, mb, mc in pairs if isinstance(mb.get(k), (int, float)) and isinstance(mc.get(k), (int, float))]
        if len(b) < 2: continue
        d = [cc - bb for bb, cc in zip(b, c)]
        lo, hi = boot_ci(d) if len(d) >= 2 else (None, None)
        table[k] = {'baseMedian': st.median(b), 'baseMin': min(b), 'baseMax': max(b), 'candMedian': st.median(c), 'candMin': min(c), 'candMax': max(c),
                    'deltas': [round(x, 4) for x in d], 'deltaMedian': st.median(d), 'deltaMin': min(d), 'deltaMax': max(d), 'ci90': [lo, hi],
                    'nPositive': sum(1 for x in d if x > 0), 'n': len(d),
                    'baseRatio': (st.median(c) / st.median(b)) if st.median(b) else None}
    out['table'] = table
    out['validity'] = [{'round': i, 'baseLoadedImgs': metrics(b)['loadedImgsAfterSeek'] if b else None, 'candLoadedImgs': metrics(c)['loadedImgsAfterSeek'] if c else None,
                        'basePeakPixelsMB': metrics(b)['peakPixelsMB'] if b else None, 'candPeakPixelsMB': metrics(c)['peakPixelsMB'] if c else None,
                        'baseExploratory': b.get('exploratory') if b else None, 'candExploratory': c.get('exploratory') if c else None,
                        'baseLoad1': b['quiet']['load1AtStart'] if b else None, 'candLoad1': c['quiet']['load1AtStart'] if c else None,
                        'baseHostCpu': b.get('hostCpuPercentWindow') if b else None, 'candHostCpu': c.get('hostCpuPercentWindow') if c else None,
                        'baseReadyMs': b['loadTiming']['readyObservedMs'] if b else None, 'candReadyMs': c['loadTiming']['readyObservedMs'] if c else None} for i,(b,c) in rows.items()]
    json.dump(out, open(os.path.join(RES, 'bench2-analysis.json'), 'w'), indent=1)
    print('pairs loaded:', len(pairs), 'of', N)
    print('\n== per-arm median [min,max] and paired delta (cand-base) ==')
    for k, v in table.items():
        print('%-26s base=%9.3f [%9.3f,%9.3f]  cand=%9.3f [%9.3f,%9.3f]  dMed=%9.3f CI90=[%s,%s] pos=%d/%d' % (
            k, v['baseMedian'], v['baseMin'], v['baseMax'], v['candMedian'], v['candMin'], v['candMax'], v['deltaMedian'],
            ('%.3f' % v['ci90'][0]) if v['ci90'][0] is not None else 'NA', ('%.3f' % v['ci90'][1]) if v['ci90'][1] is not None else 'NA', v['nPositive'], v['n']))
    print('\n== validity ==')
    for v in out['validity']: print(v)

if __name__ == '__main__':
    main()
