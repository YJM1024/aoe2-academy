#!/usr/bin/env python3
"""W5-R19 fog gate: pair analysis over results/gate-r<N>-<arm>-<kind>.json (N=1..5, arm=A|B, kind=base|cand).
Writes results/summary.json and results/summary.md and prints a compact table."""
import json, os, sys, statistics as st

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(W, 'results')
N = 5
ARMS = ['A', 'B']
KINDS = ['base', 'cand']
SHORT = {'base': 'c6b32502', 'cand': 'd8baf5bb'}


def g(d, *ks, default=None):
    for k in ks:
        if not isinstance(d, dict):
            return default
        d = d.get(k)
    return default if d is None else d


def extract(label, arm, kind):
    p = os.path.join(R, label + '.json')
    if not os.path.exists(p):
        return None
    r = json.load(open(p))
    rf = r.get('perf', {}).get('raf', {})
    pd = r.get('probeDerived', {}) or {}
    fd = r.get('fogDelta', {}) or {}
    ms = r.get('memorySummary', {}) or {}
    cpu = r.get('processCpuPlayWindow', {}) or {}
    cb = cpu.get('coresByType', {}) or {}
    bt = cpu.get('byType', {}) or {}
    draws = g(r, 'render', 'drawsInWindow', default=0)
    m = {
        'label': label, 'arm': arm, 'kind': kind,
        'app_sha_ok': g(r, 'inputs', 'appSha256', default='').startswith('c6b32502' if kind == 'base' else 'd8baf5bb'),
        'arm_arg': g(r, 'inputs', 'arm'), 'mode': g(r, 'inputs', 'mode'),
        'frame': g(r, 'inputs', 'frame'), 'playMs': g(r, 'inputs', 'playMs'), 'sampleMs': g(r, 'inputs', 'sampleMs'),
        'camera': g(r, 'inputs', 'camera'),
        'headlessArg': '--headless=new' in (g(r, 'inputs', 'chromeArgs', default=[]) or []),
        'load1_start': round((g(r, 'loadavgAtStart', default=[0]) or [0])[0], 2),
        'load1_play': round((g(r, 'loadavgBeforePlay', default=[0]) or [0])[0], 2),
        'load1_end': round((g(r, 'loadavgAtEnd', default=[0]) or [0])[0], 2),
        'readyMs': g(r, 'readyWait', 'ms'),
        'glRenderer': g(r, 'gpu', 'auxAttributes', 'glRenderer', default=''),
        'gpuDevice': (g(r, 'gpu', 'devices', default=[{}]) or [{}])[0].get('deviceString', '') if isinstance((g(r, 'gpu', 'devices', default=[{}]) or [{}])[0], dict) else '',
        'fpsSteady': g(rf, 'observedFpsSteady'),
        'rafSteadyP50': g(rf, 'steadyIntervals', 'p50'), 'rafSteadyP90': g(rf, 'steadyIntervals', 'p90'),
        'rafAllP50': g(rf, 'intervals', 'p50'), 'rafAllP90': g(rf, 'intervals', 'p90'),
        'draws': draws, 'drawsPerSec': g(r, 'render', 'drawsPerSec'),
        'trueDrawPerDraw': g(r, 'render', 'trueDrawMsPerDraw'),
        'probeSteadyP50': g(pd, 'perDrawMsIntervalSteady', 'p50'), 'probeSteadyP90': g(pd, 'perDrawMsIntervalSteady', 'p90'),
        'probeSteadyP99': g(pd, 'perDrawMsIntervalSteady', 'p99'), 'probeSteadyMean': g(pd, 'perDrawMsIntervalSteady', 'mean'),
        'probeAllP50': g(pd, 'perDrawMsInterval', 'p50'), 'probeAllP90': g(pd, 'perDrawMsInterval', 'p90'),
        'probeSamples': g(pd, 'samples'), 'probeSteadyN': g(pd, 'perDrawMsIntervalSteady', 'n'),
        'gpuMs': round((bt.get('GPU', 0) or 0) * 1000, 1), 'rendererMs': round((bt.get('renderer', 0) or 0) * 1000, 1),
        'browserMs': round((bt.get('browser', 0) or 0) * 1000, 1),
        'netMs': round((bt.get('network.mojom.NetworkService', 0) or 0) * 1000, 1),
        'gpuCores': cb.get('GPU'), 'rendererCores': cb.get('renderer'),
        'winSec': cpu.get('windowSec'),
        'hostCpuPct': g(r, 'hostCpuPercentWindow'),
        'rssAfterLoadMB': ms.get('rssAfterLoadMB'), 'rssAfterSeekMB': ms.get('rssAfterSeekMB'),
        'rssAfterPauseMB': ms.get('rssAfterPauseMB'), 'rssAfterGcMB': ms.get('rssAfterGcMB'),
        'peakRssMB': ms.get('peakWholeTreeRssDuringPlayMB'), 'lightPeakRssMB': ms.get('lightPeakRssMB'),
        'rendererAfterSeekMB': ms.get('rendererRssAfterSeekMB'), 'rendererAfterPauseMB': ms.get('rendererRssAfterPauseMB'),
        'rendererAfterGcMB': ms.get('rendererRssAfterGcMB'),
        'lightPeakRendererMB': ms.get('lightPeakRendererRssMB'),
        'gpuAfterSeekMB': ms.get('gpuRssAfterSeekMB'), 'gpuAfterPauseMB': ms.get('gpuRssAfterPauseMB'),
        'gpuAfterGcMB': ms.get('gpuRssAfterGcMB'), 'lightPeakGpuMB': ms.get('lightPeakGpuRssMB'),
        'heapAfterGcMB': ms.get('heapUsageAfterGcMB'), 'heapAfterPauseMB': ms.get('heapUsageAfterPauseMB'),
        'nodesAfterGc': ms.get('nodesAfterGc'),
        'fogApplies': fd.get('applies'), 'fogAppliesPerDraw': round((fd.get('applies') or 0) / draws, 4) if draws else None,
        'fastLayersBuilt': fd.get('fastLayersBuilt'), 'fogFetched': fd.get('fetched'), 'fogErrors': fd.get('fetchErrors'),
        'fogEvictions': fd.get('evictions'), 'applyMsTotal': fd.get('applyMsTotal'), 'fastBuildMsTotal': fd.get('fastBuildMsTotal'),
        'applyMsPerApply': fd.get('applyMsPerApply'), 'fastBuildMsPerLayer': fd.get('fastBuildMsPerLayer'),
        'interpActiveRate': g(r, 'perf', 'interp', 'activePaintRate'),
        'interpNoLook': g(r, 'perf', 'interp', 'fallbackReasons', 'noLook'),
        'frameAdvance': g(r, 'perf', 'frames', 'advance'),
        'consoleErrors': len(r.get('consoleErrors') or []),
        'stateErrors': g(r, 'after', 'errors'), 'beforeErrors': g(r, 'before', 'errors'),
        'gzRawMB': round((g(r, 'proxyGzip', 'rawBytes', default=0) or 0) / 1048576, 1),
        'gzOutMB': round((g(r, 'proxyGzip', 'gzBytes', default=0) or 0) / 1048576, 2),
        'brReq': g(r, 'proxyGzip', 'brRequests', default=0),
        'loadAtStartRaw': g(r, 'loadavgAtStart'), 'finishedAt': r.get('finishedAt'), 'startedAt': r.get('generated_at'),
    }
    return m


# metrics for paired ratios: (key, lower_is_better)
PAIR_METRICS = [
    ('trueDrawPerDraw', True), ('probeSteadyP50', True), ('probeSteadyP90', True),
    ('rafSteadyP50', True), ('rafSteadyP90', True), ('fpsSteady', False),
    ('draws', None), ('drawsPerSec', None),
    ('gpuMs', True), ('rendererMs', True), ('browserMs', True),
    ('peakRssMB', True), ('rssAfterPauseMB', True), ('rssAfterGcMB', True),
    ('rendererAfterGcMB', True), ('heapAfterGcMB', True), ('gpuAfterPauseMB', True),
    ('fastLayersBuilt', None), ('fogApplies', None), ('applyMsPerApply', True), ('fastBuildMsPerLayer', True),
]


def main():
    runs = {}
    for arm in ARMS:
        for kind in KINDS:
            for i in range(1, N + 1):
                label = f'gate-r{i}-{arm}-{kind}'
                m = extract(label, arm, kind)
                if m:
                    runs[(arm, kind, i)] = m
    out = {'runs': {f'{k[0]}-{k[1]}-r{k[2]}': v for k, v in runs.items()}}
    lines = []
    lines.append('## Per-run (gate runs)\n')
    hdr = '| label | arm | app | ready s | load1 s/play/end | steady fps | rAF p50/p90 | draws | draw ms/draw (true) | probe steady p50/p90 | GPU ms | renderer ms | GPU cores | renderer cores | peak RSS MB | afterPause RSS | afterGC RSS | renderer GC | heap GC MB | fog applies/draw | fog applies | fastLayers | fetched | interp active | console err |'
    lines.append(hdr); lines.append('|' + '---|' * 26)
    for arm in ARMS:
        for i in range(1, N + 1):
            for kind in KINDS:
                m = runs.get((arm, kind, i))
                if not m:
                    lines.append(f'| gate-r{i}-{arm}-{kind} | MISSING |' + ' |' * 24)
                    continue
                lines.append('| {l} | {a} | {s} | {rd} | {ls}/{lp}/{le} | {fps} | {p50}/{p90} | {dr} | {dd} | {ps50}/{ps90} | {gpu} | {rens} | {gc} | {rc} | {pk} | {ap} | {ag} | {rg} | {h} | {ad} | {fa} | {fl} | {ff} | {ia} | {ce} |'.format(
                    l=m['label'], a=arm, s=SHORT[kind], rd=round(m['readyMs'] / 1000, 1) if m['readyMs'] else None,
                    ls=m['load1_start'], lp=m['load1_play'], le=m['load1_end'], fps=m['fpsSteady'],
                    p50=m['rafSteadyP50'], p90=m['rafSteadyP90'], dr=m['draws'], dd=m['trueDrawPerDraw'],
                    ps50=m['probeSteadyP50'], ps90=m['probeSteadyP90'], gpu=m['gpuMs'], rens=m['rendererMs'],
                    gc=m['gpuCores'], rc=m['rendererCores'], pk=m['peakRssMB'], ap=m['rssAfterPauseMB'],
                    ag=m['rssAfterGcMB'], rg=m['rendererAfterGcMB'], h=m['heapAfterGcMB'],
                    ad=m['fogAppliesPerDraw'], fa=m['fogApplies'], fl=m['fastLayersBuilt'], ff=m['fogFetched'],
                    ia=m['interpActiveRate'], ce=m['consoleErrors']))
    # paired analysis
    med = lambda xs: round(st.median(xs), 4) if xs else None
    pair_out = {}
    for arm in ARMS:
        lines.append(f'\n## Paired ratios (candidate/base, arm {arm})\n')
        lines.append('| metric | ' + ' | '.join(f'r{i}' for i in range(1, N + 1)) + ' | median ratio | cand worse/better/eq | abs base med | abs cand med |')
        lines.append('|' + '---|' * (N + 4))
        pair_out[arm] = {}
        for key, lower in PAIR_METRICS:
            basev, candv, ratios = [], [], []
            for i in range(1, N + 1):
                b = runs.get((arm, 'base', i)); c = runs.get((arm, 'cand', i))
                bv = b.get(key) if b else None; cv = c.get(key) if c else None
                basev.append(bv); candv.append(cv)
                if bv not in (None, 0) and cv is not None:
                    ratios.append(cv / bv)
            medr = med(ratios)
            worse = sum(1 for x in ratios if x > 1.0); better = sum(1 for x in ratios if x < 1.0); eq = len(ratios) - worse - better
            pair_out[arm][key] = {'ratios': [round(x, 4) for x in ratios], 'medianRatio': medr, 'worse': worse, 'better': better, 'equal': eq,
                                  'baseValues': basev, 'candValues': candv, 'baseMedian': med([x for x in basev if x is not None]), 'candMedian': med([x for x in candv if x is not None]),
                                  'lowerIsBetter': lower}
            lines.append(f'| {key} | ' + ' | '.join(f'{x:.3f}' if x is not None else 'NA' for x in ratios) + f' | {medr if medr is not None else "NA"} | {worse}/{better}/{eq} | {pair_out[arm][key]["baseMedian"]} | {pair_out[arm][key]["candMedian"]} |')
    out['pairs'] = pair_out
    md = '\n'.join(lines) + '\n'
    open(os.path.join(R, 'summary.md'), 'w').write(md)
    json.dump(out, open(os.path.join(R, 'summary.json'), 'w'), indent=1)
    print(md)


if __name__ == '__main__':
    main()
