#!/usr/bin/env python3
"""W5-R18 baseline aggregation: per-run rows, per-arm medians (n=3/2, all ITT), long memory trajectory.
Writes results/summary.json + results/tables.md. Reads only work dir files."""
import json, os, re, statistics as st
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')

def load(name):
    p = os.path.join(RES, name + '.json')
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)

def rnd(x, n=2):
    return None if x is None else round(float(x), n)

def med(vals):
    vals = [v for v in vals if v is not None]
    return rnd(st.median(vals)) if vals else None

def rng(vals):
    vals = [v for v in vals if v is not None]
    return None if not vals else [rnd(min(vals)), rnd(max(vals))]

def main_renderer(cp):
    rs = [p for p in (cp.get('rss', {}).get('procs') or []) if p.get('type') == 'renderer']
    if not rs:
        return None, None
    m = max(rs, key=lambda p: p.get('rssMB', 0))
    return m, sum(p.get('rssMB', 0) for p in rs if p is not m)

def cp_map(r):
    return {c['name']: c for c in (r.get('memory', {}).get('checkpoints') or [])}

def row_of(label, r):
    p = r.get('perf') or {}
    raf = p.get('raf') or {}
    it = p.get('interp') or {}
    ren = r.get('render') or {}
    cc = (r.get('processCpuPlayWindow') or {}).get('coresByType') or {}
    cps = cp_map(r)
    def cp_rss(name):
        c = cps.get(name)
        return None if not c else c.get('rss', {}).get('totalRssMB')
    def cp_main(name):
        c = cps.get(name)
        return None if not c else (main_renderer(c)[0] or {}).get('rssMB')
    def cp_heap(name):
        c = cps.get(name)
        return None if not c else (c.get('cdp', {}).get('heapUsage') or {}).get('usedMB')
    def cp_dom(name):
        c = cps.get(name)
        return None if not c else (c.get('cdp', {}).get('perf') or {}).get('Nodes')
    fs = r.get('gpu', {}).get('featureStatus', {}) if r.get('gpu') else {}
    return {
        'label': label, 'arm': re.sub(r'-r\d+$', '', label),
        'generated_at': r.get('generated_at'), 'finishedAt': r.get('finishedAt'),
        'fatal': r.get('fatal'),
        'mode': r.get('inputs', {}).get('mode'), 'disableGpu': r.get('inputs', {}).get('disableGpu'),
        'envKind': 'headless=new' if r.get('inputs', {}).get('mode') == 'headless' else 'headful', 'source': 'live-prod-url' if r.get('live') else 'frozen-snapshot',
        'consoleErrors': r.get('consoleErrors'), 'errorsState': ((r.get('before') or {}).get('errors')), 'visibility': (r.get('windowMetrics') or {}).get('visibility'), 'hasFocus': (r.get('windowMetrics') or {}).get('hasFocus'), 'inner': (r.get('windowMetrics') or {}).get('inner'),
        'liveAssetsError': r.get('liveAssetsError'),
        'extraFlags': r.get('inputs', {}).get('extraFlags'), 'url': r.get('url'), 'live': bool(r.get('live')),
        'load1Start': rnd((r.get('loadavgAtStart') or [None])[0]), 'load1End': rnd((r.get('loadavgAtEnd') or [None])[0]),
        'loadavgEnd': r.get('loadavgAtEnd'), 'hostCpuPctWindow': r.get('hostCpuPercentWindow'),
        'windowMs': r.get('windowMs'), 'pageWindowMs': p.get('pageWindowMs'),
        'rafN': raf.get('intervals', {}).get('n') if raf.get('intervals') else None,
        'rafP50': raf.get('intervals', {}).get('p50') if raf.get('intervals') else None,
        'rafP90': raf.get('intervals', {}).get('p90') if raf.get('intervals') else None,
        'rafP99': raf.get('intervals', {}).get('p99') if raf.get('intervals') else None,
        'rafMax': raf.get('intervals', {}).get('max') if raf.get('intervals') else None,
        'rafMean': raf.get('intervals', {}).get('mean') if raf.get('intervals') else None,
        'rafOver50': raf.get('intervals', {}).get('over50') if raf.get('intervals') else None,
        'rafOver100': raf.get('intervals', {}).get('over100') if raf.get('intervals') else None,
        'rafOver250': raf.get('intervals', {}).get('over250') if raf.get('intervals') else None,
        'steadyN': raf.get('steadyIntervals', {}).get('n') if raf.get('steadyIntervals') else None,
        'steadyP50': raf.get('steadyIntervals', {}).get('p50') if raf.get('steadyIntervals') else None,
        'steadyP90': raf.get('steadyIntervals', {}).get('p90') if raf.get('steadyIntervals') else None,
        'steadyMax': raf.get('steadyIntervals', {}).get('max') if raf.get('steadyIntervals') else None,
        'fpsOverall': raf.get('observedFpsOverall'), 'fpsSteady': raf.get('observedFpsSteady'),
        'activeRafRate': raf.get('activeRafRate'), 'buckets': raf.get('buckets'),
        'traceN': it.get('traceN'), 'playingDraws': it.get('playingDraws'), 'activeDraws': it.get('activeDraws'),
        'activePaintRate': it.get('activePaintRate'), 'fallbackReasons': it.get('fallbackReasons'),
        'frameBefore': (p.get('frames') or {}).get('before'), 'frameAtPause': (p.get('frames') or {}).get('atPause'),
        'frameAdvance': (p.get('frames') or {}).get('advance'), 'contentAdvanceMs': (p.get('frames') or {}).get('contentAdvanceMs'),
        'draws': ren.get('drawsInWindow'), 'drawsPerSec': ren.get('drawsPerSec'),
        'trueDrawMsPerDraw': ren.get('trueDrawMsPerDraw'), 'trueDrawMsInWindow': ren.get('trueDrawMsInWindow'),
        'legacyMsPerDraw': ren.get('legacyPreMinimapMsPerDraw'), 'minimapMsPerDraw': ren.get('minimapMsPerDraw'),
        'traceLen': len(p.get('trace') or []),
        'gpuCores': cc.get('GPU'), 'rendererCores': cc.get('renderer'), 'browserCores': cc.get('browser'),
        'coresTotal': rnd(sum(cc.values()), 2) if cc else None,
        'cpuByType': (r.get('processCpuPlayWindow') or {}).get('byType'),
        'rssAfterLoadMB': cp_rss('afterLoad'), 'rssAfterSeekMB': cp_rss('afterSeek'), 'rssPrePlayMB': cp_rss('prePlay'),
        'rssAfterPauseMB': cp_rss('afterPause'), 'rssAfterGcMB': cp_rss('afterGc'),
        'mainRendererAfterSeekMB': cp_main('afterSeek'), 'mainRendererAfterPauseMB': cp_main('afterPause'), 'mainRendererAfterGcMB': cp_main('afterGc'),
        'jsHeapUsedAfterSeekMB': cp_heap('afterSeek'), 'jsHeapUsedAfterPauseMB': cp_heap('afterPause'), 'jsHeapUsedAfterGcMB': cp_heap('afterGc'),
        'domNodesAfterSeek': cp_dom('afterSeek'), 'domNodesAfterPause': cp_dom('afterPause'), 'domNodesAfterGc': cp_dom('afterGc'),
        'shotSha': (r.get('shot') or {}).get('sha256'), 'shotBytes': (r.get('shot') or {}).get('bytes'),
        'gpuDevice': (r.get('gpu') or {}).get('devices', [{}])[0].get('deviceString') if (r.get('gpu') or {}).get('devices') else None,
        'featureStatus': {k: fs.get(k) for k in ('2d_canvas', 'gpu_compositing', 'rasterization', 'webgl', 'multiple_raster_threads', 'skia_graphite')} if fs else None,
        'webglRenderer': (r.get('webgl') or {}).get('unmaskedRenderer') or ('ok=false' if r.get('webgl') is not None else None),
        'windowMetrics': r.get('windowMetrics'), 'chromeVersion': r.get('chromeVersion'),
        'gotoFrameMs': r.get('gotoFrameMs'),
        'chromeGpuTextLen': len(r.get('chromeGpuText') or ''),
        'liveAssets': r.get('liveAssets'),
    }

def main():
    files = sorted(f for f in os.listdir(RES) if f.endswith('.json'))
    arms_order = ['hq-gpu', 'hl-gpu', 'hn-gpu', 'hn-sw', 'hl-sw', 'hf-gpu', 'hf-sw', 'hf-gpu-no2dcanvas']
    rows, smokes, probes, longr = [], [], [], None
    for f in files:
        label = f[:-5]
        r = load(label)
        if not isinstance(r, dict):
            continue
        sch = r.get('schema', '')
        if sch.startswith('aoe-w5-r18-probe'):
            probes.append({'label': label, 'r': r}); continue
        if sch != 'aoe-w5-r18-gpu-mem-baseline/1':
            continue
        if label.startswith('smoke-'):
            smokes.append(row_of(label, r)); continue
        if label.endswith('-long'):
            longr = (label, r); continue
        if re.match(r'^(hf-gpu|hf-sw|hl-gpu|hl-sw|hf-gpu-no2dcanvas|hn-gpu|hn-sw|hq-gpu)-r\d+$', label) or label.endswith('-live-r1'):
            rows.append(row_of(label, r))
    rows.sort(key=lambda x: (arms_order.index(x['arm']) if x['arm'] in arms_order else 99, x['label']))
    arm_summary = {}
    for arm in arms_order:
        a = [r for r in rows if r['arm'] == arm and not r.get('fatal')]
        if not a:
            continue
        keys = ['rafN', 'rafP50', 'rafP90', 'rafP99', 'rafMax', 'rafOver50', 'rafOver100', 'rafOver250', 'steadyP50', 'steadyP90', 'steadyMax',
                'fpsOverall', 'fpsSteady', 'draws', 'drawsPerSec', 'activePaintRate', 'activeRafRate', 'trueDrawMsPerDraw', 'legacyMsPerDraw', 'minimapMsPerDraw',
                'gpuCores', 'rendererCores', 'browserCores', 'coresTotal', 'load1Start', 'load1End', 'hostCpuPctWindow',
                'rssAfterLoadMB', 'rssAfterSeekMB', 'rssAfterPauseMB', 'rssAfterGcMB', 'mainRendererAfterSeekMB', 'mainRendererAfterPauseMB', 'mainRendererAfterGcMB',
                'jsHeapUsedAfterSeekMB', 'jsHeapUsedAfterPauseMB', 'jsHeapUsedAfterGcMB', 'domNodesAfterSeek', 'domNodesAfterPause', 'domNodesAfterGc', 'frameAdvance']
        arm_summary[arm] = {'n': len(a), 'labels': [x['label'] for x in a],
                            'median': {k: med([x.get(k) for x in a]) for k in keys},
                            'range': {k: rng([x.get(k) for x in a]) for k in keys}}
    pooled = {}
    for pname, pred in {'headless_gpu_all': lambda r: r['envKind'] == 'headless=new' and r['arm'] in ('hl-gpu', 'hn-gpu', 'hq-gpu'), 'headless_sw_all': lambda r: r['envKind'] == 'headless=new' and r['arm'] in ('hl-sw', 'hn-sw'), 'headful_gpu_control': lambda r: r['envKind'] == 'headful' and r['arm'] in ('hf-gpu',), 'headful_sw_control': lambda r: r['envKind'] == 'headful' and r['arm'] in ('hf-sw',)}.items():
        a = [r for r in rows if pred(r) and not r.get('fatal')]
        keys = ['rafN', 'rafP50', 'rafP90', 'rafP99', 'rafMax', 'steadyP50', 'steadyP90', 'steadyMax', 'fpsOverall', 'fpsSteady', 'draws', 'drawsPerSec', 'activePaintRate', 'activeRafRate', 'trueDrawMsPerDraw', 'legacyMsPerDraw', 'minimapMsPerDraw', 'gpuCores', 'rendererCores', 'coresTotal', 'load1Start', 'load1End', 'hostCpuPctWindow', 'rssAfterLoadMB', 'rssAfterSeekMB', 'rssAfterPauseMB', 'rssAfterGcMB', 'mainRendererAfterSeekMB', 'mainRendererAfterPauseMB', 'mainRendererAfterGcMB', 'jsHeapUsedAfterSeekMB', 'jsHeapUsedAfterPauseMB', 'jsHeapUsedAfterGcMB', 'domNodesAfterSeek', 'domNodesAfterPause', 'domNodesAfterGc', 'frameAdvance']
        pooled[pname] = {'n': len(a), 'labels': [x['label'] for x in a], 'median': {k: med([x.get(k) for x in a]) for k in keys}, 'range': {k: rng([x.get(k) for x in a]) for k in keys}}
    out = {'generated_at': datetime.now().isoformat(), 'arms': arm_summary, 'pooled': pooled,
           'loadavg_now': os.getloadavg(),
           'rows': rows, 'smokes': smokes, 'hf_gpu_live': [r for r in rows if r['label'] == 'hf-gpu-live-r1'],
           'probes': [{'label': p['label'], 'webgl': p['r'].get('webgl'), 'raf': p['r'].get('raf'), 'systemInfoDevices': (p['r'].get('systemInfo') or {}).get('gpu', {}).get('devices'), 'featureStatus': (p['r'].get('systemInfo') or {}).get('gpu', {}).get('featureStatus'), 'shot': p['r'].get('screenshot'), 'before': p['r'].get('stateBefore'), 'after': p['r'].get('stateAfter'), 'processInfoBefore': p['r'].get('processInfoBefore'), 'processInfoAfter': p['r'].get('processInfoAfter')} for p in probes]}

    long_summary = None
    if longr:
        label, r = longr
        cps = r.get('memory', {}).get('checkpoints') or []
        t0 = cps[0]['wall'] if cps else 0
        tplay = None
        for c in cps:
            if c['name'] == 'prePlay': tplay = c['wall']
        lt = []
        for c in cps:
            mr, others = main_renderer(c)
            bt = c.get('rss', {}).get('byType') or {}
            utility = sum(v.get('rssMB', 0) for k, v in bt.items() if k.startswith('utility:'))
            perf = c.get('cdp', {}).get('perf') or {}
            hu = c.get('cdp', {}).get('heapUsage') or {}
            app = c.get('app') or {}
            ap = app.get('ap') or {}
            lt.append({
                'name': c['name'], 'wallSFromFirst': rnd((c['wall'] - t0) / 1000, 1),
                'playS': rnd((c['wall'] - tplay) / 1000, 1) if tplay else None,
                'totalRssMB': c.get('rss', {}).get('totalRssMB'), 'procCount': c.get('rss', {}).get('count'),
                'browserMB': bt.get('browser', {}).get('rssMB'), 'gpuMB': bt.get('gpu', {}).get('rssMB'),
                'mainRendererMB': mr.get('rssMB') if mr else None, 'mainRendererPid': mr.get('pid') if mr else None,
                'otherRenderersMB': rnd(others, 1), 'utilityMB': rnd(utility, 1),
                'byType': {k: v for k, v in bt.items()},
                'jsHeapUsedCDP_MB': hu.get('usedMB'), 'jsHeapTotalCDP_MB': hu.get('totalMB'), 'embedderUsedMB': hu.get('embedderUsedMB'), 'backingStorageMB': hu.get('backingStorageMB'),
                'perfJSHeapUsedMB': perf.get('JSHeapUsedMB'), 'perfJSHeapTotalMB': perf.get('JSHeapTotalMB'),
                'nodes': perf.get('Nodes'), 'documents': perf.get('Documents'), 'listeners': perf.get('JSEventListeners'),
                'domCounters': c.get('cdp', {}).get('dom'),
                'appHeapMB': rnd((app.get('heap') or {}).get('usedJSHeapSize', 0) / 1048576, 1) if app.get('heap') else None,
                'appHeapTotalMB': rnd((app.get('heap') or {}).get('totalJSHeapSize', 0) / 1048576, 1) if app.get('heap') else None,
                'frame': app.get('frame'), 'rows': app.get('rows'), 'renders': app.get('renders'),
                'apLoadedImgs': ap.get('loadedImgs'), 'apPixelsMB': ap.get('pixelsMB'), 'apPeakPixelsMB': ap.get('peakPixelsMB'), 'apEvicted': ap.get('evicted'), 'apFailedImgs': ap.get('failedImgs'),
                'apBaseUsable': ap.get('baseUsable'), 'apLiteUsable': ap.get('liteUsable'), 'apLitePixelsMB': ap.get('litePixelsMB'),
                'chat': app.get('chat'), 'logEntries': app.get('logEntries'),
                'load1': rnd((c.get('host') or {}).get('loadavg', [None])[0]), 'swap': (c.get('host') or {}).get('swap'),
                'jumpMs': c.get('jumpMs'), 'waitAssetsOk': c.get('waitAssetsOk'),
            })
        long_summary = {'label': label, 'perf': row_of(label, r), 'checkpoints': lt, 'jumps': r.get('jumps'), 'postJumpPlay': r.get('postJumpPlay'),
                        'inputs': r.get('inputs'), 'windowMetrics': r.get('windowMetrics'), 'fatal': r.get('fatal'),
                        'processCpuPlayWindow': r.get('processCpuPlayWindow'), 'shot': r.get('shot')}
        out['long'] = long_summary
        out['arms']['LONG'] = {'n': 1, 'labels': [label], 'median': {'rafP50': long_summary['perf']['rafP50'], 'rafP90': long_summary['perf']['rafP90'], 'steadyP50': long_summary['perf']['steadyP50'], 'steadyP90': long_summary['perf']['steadyP90'], 'fpsSteady': long_summary['perf']['fpsSteady'], 'draws': long_summary['perf']['draws'], 'drawsPerSec': long_summary['perf']['drawsPerSec'], 'activePaintRate': long_summary['perf']['activePaintRate'], 'trueDrawMsPerDraw': long_summary['perf']['trueDrawMsPerDraw'], 'minimapMsPerDraw': long_summary['perf']['minimapMsPerDraw'], 'gpuCores': long_summary['perf']['gpuCores'], 'rendererCores': long_summary['perf']['rendererCores']}, 'range': {}}

    with open(os.path.join(RES, 'summary.json'), 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)

    # markdown tables
    L = []
    def tbl(headers, rows):
        L.append('| ' + ' | '.join(headers) + ' |')
        L.append('|' + '|'.join(['---'] * len(headers)) + '|')
        for r in rows:
            L.append('| ' + ' | '.join('' if v is None else str(v) for v in r) + ' |')
        L.append('')
    if rows:
        L.append('### Per-run (main arms)\n')
        tbl(['label', 'env', 'source', 'start', 'load1 s→e', 'hostCPU%', 'winMs', 'raf n', 'p50', 'p90', 'p99', 'max', '>50/>100/>250', 'steady n', 'steady p50', 'steady p90', 'steady max', 'fps steady', 'draws', 'draws/s', 'activePaint', 'trueDraw ms', 'minimap ms', 'GPU cores', 'render cores', 'rss seek', 'rss pause', 'mainR seek', 'mainR pause', 'JSHeap seek', 'JSHeap pause', 'shot sha8'],
            [[r['label'], r['envKind'], r['source'], (r['generated_at'] or '')[11:19], f"{r['load1Start']}→{r['load1End']}", r['hostCpuPctWindow'], r['windowMs'], r['rafN'], r['rafP50'], r['rafP90'], r['rafP99'], r['rafMax'], f"{r['rafOver50']}/{r['rafOver100']}/{r['rafOver250']}", r['steadyN'], r['steadyP50'], r['steadyP90'], r['steadyMax'], r['fpsSteady'], r['draws'], r['drawsPerSec'], r['activePaintRate'], r['trueDrawMsPerDraw'], r['minimapMsPerDraw'], r['gpuCores'], r['rendererCores'], r['rssAfterSeekMB'], r['rssAfterPauseMB'], r['mainRendererAfterSeekMB'], r['mainRendererAfterPauseMB'], r['jsHeapUsedAfterSeekMB'], r['jsHeapUsedAfterPauseMB'], (r['shotSha'] or '')[:8]] for r in rows])
        L.append('### Per-arm medians (all runs ITT)\n')
        tbl(['arm', 'n', 'hostCPU% med [range]', 'load1 start med [range]', 'raf p50 med [range]', 'raf p90 med [range]', 'steady p50 med [range]', 'steady p90 med [range]', 'fps steady med [range]', 'draws/s med [range]', 'activePaint med [range]', 'trueDraw ms/draw med [range]', 'minimap ms med [range]', 'GPU cores med [range]', 'renderer cores med [range]', 'rss afterSeek med [range] MB', 'rss afterPause med [range] MB', 'main renderer afterSeek→afterPause med MB'],
            [[arm, s['n'], f"{s['median'].get('hostCpuPctWindow')} {s['range'].get('hostCpuPctWindow')}", f"{s['median'].get('load1Start')} {s['range'].get('load1Start')}",
              f"{s['median'].get('rafP50')} {s['range'].get('rafP50')}", f"{s['median'].get('rafP90')} {s['range'].get('rafP90')}",
              f"{s['median'].get('steadyP50')} {s['range'].get('steadyP50')}", f"{s['median'].get('steadyP90')} {s['range'].get('steadyP90')}",
              f"{s['median'].get('fpsSteady')} {s['range'].get('fpsSteady')}", f"{s['median'].get('drawsPerSec')} {s['range'].get('drawsPerSec')}",
              f"{s['median'].get('activePaintRate')} {s['range'].get('activePaintRate')}", f"{s['median'].get('trueDrawMsPerDraw')} {s['range'].get('trueDrawMsPerDraw')}",
              f"{s['median'].get('minimapMsPerDraw')} {s['range'].get('minimapMsPerDraw')}",
              f"{s['median'].get('gpuCores')} {s['range'].get('gpuCores')}", f"{s['median'].get('rendererCores')} {s['range'].get('rendererCores')}",
              f"{s['median'].get('rssAfterSeekMB')} {s['range'].get('rssAfterSeekMB')}", f"{s['median'].get('rssAfterPauseMB')} {s['range'].get('rssAfterPauseMB')}",
              f"{s['median'].get('mainRendererAfterSeekMB')} → {s['median'].get('mainRendererAfterPauseMB')}"] for arm, s in arm_summary.items() if arm != 'LONG'])
        L.append('### Pooled strata (all runs ITT; sensitivity only, not a substitute for the primary hq arm)\n')
        tbl(['stratum', 'n', 'raf p50 med [range]', 'raf p90 med [range]', 'steady fps med [range]', 'draws/s med [range]', 'activePaint med [range]', 'trueDraw ms med [range]', 'GPU cores med [range]', 'renderer cores med [range]', 'rss afterSeek med [range]', 'rss afterPause med [range]', 'load1 start range'],
            [[pn, pv['n'], f"{pv['median'].get('rafP50')} {pv['range'].get('rafP50')}", f"{pv['median'].get('rafP90')} {pv['range'].get('rafP90')}", f"{pv['median'].get('fpsSteady')} {pv['range'].get('fpsSteady')}", f"{pv['median'].get('drawsPerSec')} {pv['range'].get('drawsPerSec')}", f"{pv['median'].get('activePaintRate')} {pv['range'].get('activePaintRate')}", f"{pv['median'].get('trueDrawMsPerDraw')} {pv['range'].get('trueDrawMsPerDraw')}", f"{pv['median'].get('gpuCores')} {pv['range'].get('gpuCores')}", f"{pv['median'].get('rendererCores')} {pv['range'].get('rendererCores')}", f"{pv['median'].get('rssAfterSeekMB')} {pv['range'].get('rssAfterSeekMB')}", f"{pv['median'].get('rssAfterPauseMB')} {pv['range'].get('rssAfterPauseMB')}", str(pv['range'].get('load1Start'))] for pn, pv in pooled.items()])
        L.append('### GPU facts per arm\n')
        tbl(['arm/run', 'deviceString', 'webgl', 'feature 2d_canvas/gpu_compositing/rasterization/webgl/multi_raster/skia_graphite', 'chromeGpuTextLen'],
            [[r['label'], r['gpuDevice'], r['webglRenderer'], '/'.join(str((r['featureStatus'] or {}).get(k)) for k in ('2d_canvas', 'gpu_compositing', 'rasterization', 'webgl', 'multiple_raster_threads', 'skia_graphite')), r['chromeGpuTextLen']] for r in rows])
        live = [r for r in rows if r['label'].endswith('-live-r1')]
        if live:
            L.append('### Live production :54420 parity (single run each; read-only; separate from snapshot arms)\n')
            tbl(['label', 'mode', 'raf n', 'p50', 'p90', 'steady p50', 'steady p90', 'fps steady', 'draws', 'draws/s', 'activePaint', 'trueDraw ms', 'GPU cores', 'render cores', 'liveAssets', 'shot sha256', 'load1 s→e'],
                [[r['label'], r['envKind'], r['rafN'], r['rafP50'], r['rafP90'], r['steadyP50'], r['steadyP90'], r['fpsSteady'], r['draws'], r['drawsPerSec'], r['activePaintRate'], r['trueDrawMsPerDraw'], r['gpuCores'], r['rendererCores'], json.dumps(r['liveAssets']), (r['shotSha'] or '')[:16], f"{r['load1Start']}→{r['load1End']}"] for r in live])
    if smokes:
        L.append('### Smoke runs (harness validation only, NOT in sample)\n')
        tbl(['label', 'mode', 'disableGpu', 'extra', 'gpu device', 'raf n', 'p50', 'p90', 'steady p50', 'steady p90', 'fps steady', 'draws', 'draws/s', 'activePaint', 'trueDraw ms', 'minimap ms', 'GPU cores', 'render cores', 'rss seek', 'rss pause', 'shot sha8'],
            [[r['label'], r['mode'], r['disableGpu'], ' '.join(r['extraFlags'] or []), (r['gpuDevice'] or 'NONE'), r['rafN'], r['rafP50'], r['rafP90'], r['steadyP50'], r['steadyP90'], r['fpsSteady'], r['draws'], r['drawsPerSec'], r['activePaintRate'], r['trueDrawMsPerDraw'], r['minimapMsPerDraw'], r['gpuCores'], r['rendererCores'], r['rssAfterSeekMB'], r['rssAfterPauseMB'], (r['shotSha'] or '')[:8]] for r in smokes])
    if long_summary:
        lt = long_summary['checkpoints']; pr = long_summary['perf']
        L.append('### Long memory run (`hf-gpu-long`): 300 s play + GC + jumps + 30 s post-jump play\n')
        L.append(f"perf: raf n={pr['rafN']} p50={pr['rafP50']} p90={pr['rafP90']} max={pr['rafMax']} steady p50={pr['steadyP50']} steady p90={pr['steadyP90']} fpsSteady={pr['fpsSteady']} draws={pr['draws']} draws/s={pr['drawsPerSec']} activePaint={pr['activePaintRate']} trueDraw={pr['trueDrawMsPerDraw']}ms minimap={pr['minimapMsPerDraw']}ms GPUcores={pr['gpuCores']} rendererCores={pr['rendererCores']} load1 {pr['load1Start']}→{pr['load1End']} windowMs={pr['windowMs']} pageWindowMs={pr['pageWindowMs']} frames {pr['frameBefore']}→{pr['frameAtPause']}\n")
        tbl(['checkpoint', 'wall s', 'play s', 'total RSS', 'browser', 'gpu', 'main renderer', 'other renderers', 'utility all', 'CDP JS used', 'embedder', 'backing', 'perf JSHeap', 'nodes', 'listeners', 'app.heap', 'ap loadedImgs', 'ap pixelsMB', 'peakPixelsMB', 'evicted', 'frame', 'rows', 'load1'],
            [[c['name'], c['wallSFromFirst'], c['playS'], c['totalRssMB'], c['browserMB'], c['gpuMB'], c['mainRendererMB'], c['otherRenderersMB'], c['utilityMB'], c['jsHeapUsedCDP_MB'], c['embedderUsedMB'], c['backingStorageMB'], c['perfJSHeapUsedMB'], c['nodes'], c['listeners'], c['appHeapMB'], c['apLoadedImgs'], c['apPixelsMB'], c['apPeakPixelsMB'], c['apEvicted'], c['frame'], c['rows'], c['load1']] for c in lt])
        L.append('jumps: ' + json.dumps(long_summary.get('jumps'), ensure_ascii=False)[:1500] + '\n')
        L.append('postJumpPlay: ' + json.dumps(long_summary.get('postJumpPlay'), ensure_ascii=False)[:800] + '\n')
        L.append('long perf row: ' + json.dumps({k: v for k, v in pr.items() if k not in ('buckets', 'traceLen')}, ensure_ascii=False)[:2500] + '\n')
    L.append('### Consistency / functionality checks (all baseline rows)\n')
    tbl(['label', 'consoleErrors', 'stateErrors', 'frame before→atPause', 'contentAdvanceMs', 'shot sha8', 'visibility', 'hasFocus', 'inner'],
        [[r['label'], len(r['consoleErrors'] or []), r['errorsState'], f"{r['frameBefore']}→{r['frameAtPause']}", r['contentAdvanceMs'], (r['shotSha'] or '')[:8], r['visibility'], r['hasFocus'], r['inner']] for r in rows + smokes])
    with open(os.path.join(RES, 'tables.md'), 'w') as f:
        f.write('\n'.join(L))
    print('wrote', os.path.join(RES, 'summary.json'), 'and tables.md;', len(rows), 'main rows,', len(smokes), 'smoke,', len(probes), 'probe, long:', bool(long_summary))

if __name__ == '__main__':
    main()
