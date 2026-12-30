#!/usr/bin/env python3
import json, glob, os, statistics as st, hashlib, time
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OLD_DIR = os.path.join(OUT, '..', 'w5-perf', 'results')

def load(p):
    with open(p) as f: return json.load(f)

def m(run):
    tr = run['interp']['trace']
    pauseMs = run['pause']['pauseMs']
    play = [x for x in tr if x['ms'] <= pauseMs]
    first = play[0]['ms'] if play else None
    last = play[-1]['ms'] if play else None
    l = run.get('liveness') or {}
    bf = l.get('frameBefore', run['before']['frame']); af = l.get('frameAfter', run['after']['frame'])
    return {
        'run': run['label'],
        'windowMs': run.get('windowMs'),
        'pageClockPlayWindowMs': round(pauseMs - first, 1) if first is not None else None,
        'gotoFrameMs': run.get('gotoFrameMs'),
        'draws': run['render']['drawCountInWindow'],
        'playingDraws': len(play),
        'activeDraws': run['interp']['activeDraws'],
        'activePaintRate': run['interp']['activePaintRate'],
        'activeRafRate': run['raf']['activeRafRate'],
        'frameBefore': bf, 'frameAfter': af, 'frameAdvance': af - bf,
        'traceSpanMs': round(last - first, 1) if first is not None else None,
        'rafN': run['raf']['intervalsMs']['n'],
        'rafP50Ms': run['raf']['intervalsMs']['p50'],
        'rafP90Ms': run['raf']['intervalsMs']['p90'],
        'rafMeanMs': run['raf']['intervalsMs']['mean'],
        'rafMaxMs': run['raf']['intervalsMs']['max'],
        'rafPlayingFrames': run['raf']['playingFrames'],
        'rafActiveFrames': run['raf']['activeFrames'],
        'trueDrawMsPerDraw': run['render']['trueDrawMsPerDraw'],
        'trueDrawMsInWindow': run['render']['trueDrawMsInWindow'],
        'legacyRenderMsPerDraw': run['render']['legacyRenderMsPerDraw'],
        'minimapMsPerDraw': run['render']['minimapMsPerDraw'],
        'tintCalls': run['tintWindow']['calls'],
        'tintMs': run['tintWindow']['ms'],
        'shotSha256': run['shot']['sha256'] if run.get('shot') else None,
        'consoleErrors': len(run.get('consoleErrors', [])),
        'fatal': run.get('fatal'),
        'fontDecodeMsBefore': (run.get('fonts', {}).get('before') or {}).get('stats', {}).get('pageDecodeMs'),
        'fontsLoadedBefore': (run.get('fonts', {}).get('before') or {}).get('loaded'),
        'fontsDrawsAfter': (run.get('fonts', {}).get('after') or {}).get('stats', {}).get('draws'),
        'loadavgAtStart': run.get('loadavgAtStart'),
        'loadavgAtEnd': run.get('loadavgAtEnd'),
    }

def series(paths):
    rows = [m(load(p)) for p in sorted(paths)]
    keys = ['draws','playingDraws','activeDraws','frameAdvance','pageClockPlayWindowMs','traceSpanMs','trueDrawMsPerDraw','rafP50Ms','rafP90Ms','minimapMsPerDraw','tintCalls']
    med = {k: st.median([r[k] for r in rows if r[k] is not None]) for k in keys}
    med['activePaintRate'] = (sum(r['activeDraws'] for r in rows) / sum(r['playingDraws'] for r in rows)) if rows else None
    med['rAFHz_from_p50'] = round(1000.0 / med['rafP50Ms'], 2) if med['rafP50Ms'] else None
    med['playingDrawsPerSec_from_median'] = round(med['playingDraws'] / (med['pageClockPlayWindowMs'] / 1000.0), 2) if med['pageClockPlayWindowMs'] else None
    med['timelineFramesPerSec_from_median'] = round(med['frameAdvance'] / (med['pageClockPlayWindowMs'] / 1000.0), 2) if med['pageClockPlayWindowMs'] else None
    return rows, med

new_v2, med_v2 = series(glob.glob(os.path.join(OUT, 'results/perf/final-8907-v2-r*.json')))
new_v1, med_v1 = series(glob.glob(os.path.join(OUT, 'results/perf/final-8907-r[1-5].json')))
old, med_old = series(glob.glob(os.path.join(OLD_DIR, 'p2-prefetch200-r*.json')))

hashes = load(os.path.join(OUT, 'results/hashes.json'))
score = load(os.path.join(OUT, 'results/stats-score.json'))['final']
live = load(os.path.join(OUT, 'tmp/final-live.json'))
smoke = load(os.path.join(OUT, 'results/basic-smoke.json'))

# compare stats shots against d3536477 regression shots (if present)
reg_dir = os.path.join(OUT, '..', 'w5-regression-2026-12-22', 'shots')
reg_same = {}
for t in range(1, 6):
    p = os.path.join(OUT, 'shots', f'final-tab{t}.png')
    rp = os.path.join(reg_dir, f'final-tab{t}.png')
    a = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    b = hashlib.sha256(open(rp, 'rb').read()).hexdigest() if os.path.exists(rp) else None
    reg_same[str(t)] = {'candidate_sha256': a, 'd3536477_regression_sha256': b, 'byte_identical': a == b}

gates = {
    'stats_5pages_all_ge_0.98': all(v['ssim'] >= 0.98 for v in score.values()),
    'smoke_27_of_27': smoke.get('ok') is True and sum(1 for c in smoke['checks'] if c['ok']) == len(smoke['checks']) == 27,
    'perf_draws_per_6s_median_ge_60': med_v2['draws'] >= 60,
    'perf_true_js_draw_median_le_16.7ms': med_v2['trueDrawMsPerDraw'] <= 16.7,
    'perf_raf_p50_median_le_100ms_response_gate': med_v2['rafP50Ms'] <= 100,
    'perf_active_paint_rate_ge_0.5': med_v2['activePaintRate'] >= 0.5,
    'perf_frame1200_screenshot_sha_equals_pre_p1_baseline': all(r['shotSha256'] == 'a710706354a1deb3de6a9f1b827ade315b51027e6d3571bfdb34e0a173e58a7d' for r in new_v2),
    'perf_no_console_errors': all(r['consoleErrors'] == 0 for r in new_v2),
    'sixty_fps_target_raf_p50_le_16.7ms': med_v2['rafP50Ms'] <= 16.7,
    'gpu_enabled_tested': False,
    'real_device_tested': False,
    'multi_browser_tested': False,
}

summary = {
    'schema': 'aoe-w5-final-app-evidence/1',
    'generated_at': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
    'tree': 'tree-3cf60c217ffc85d8',
    'subject_hashes': hashes,
    'stats_5pages': {
        'json': score, 'tabs': [{'tab': t['tab'], **t['state'], 'shot': t['shot']} for t in live['tabs']],
        'regression_d3536477_byte_compare': reg_same,
        'exceptions': live['exceptions'], 'consoleErrors': live['console'], 'log': live['log'],
        'fonts': json.loads(live['fonts']),
    },
    'smoke': {
        'ok': smoke['ok'], 'passed': sum(1 for c in smoke['checks'] if c['ok']), 'total': len(smoke['checks']),
        'app_sha256': smoke['hashes']['public/app.js']['sha256'],
        'key_measurements': {k: smoke['measurements'].get(k) for k in ['initial','fonts','playback','pause']},
        'exceptions': len(smoke['exceptions']), 'consoleErrors': len(smoke['consoleErrors']),
        'loadavgAtStart': smoke.get('loadavgAtStart'), 'loadavgAtEnd': smoke.get('loadavgAtEnd'),
    },
    'perf': {
        'harness': 'scripts/bench-final.mjs (w5-perf/bench.mjs adapted: all current public assets incl index.html with ui-fonts.js and ui-fonts.js frozen/served from snapshot; otherwise same CDP probe, frame 1200, trace 2959, 6s play, 1x, headless --disable-gpu 1920x1080 DPR1, fresh server + fresh Chrome per run)',
        'environment': {'node': 'v26.13.1', 'chrome': '159.0.8154.108', 'os': 'macOS 27.3 (Darwin 10 cores / 32GB)'},
        'final_app_8907_canonical_n5': {'runs': new_v2, 'median': med_v2},
        'old_snapshot_67945546_n5': {'runs': old, 'median': med_old},
        'final_app_8907_preliminary_discarded_n5': {
            'note': 'first 5-run attempt at 05:01-05:03 CST: host/Node timer stalls made the play window non-comparable (windowMs 8961-14155; page-clock playback spans only 499-5696ms). Not used as the performance snapshot; kept raw for transparency.',
            'runs': new_v1, 'median': med_v1,
        },
        'gates': gates,
    },
}
outp = os.path.join(OUT, 'results', 'summary-final-8907.json')
json.dump(summary, open(outp, 'w'), indent=1, ensure_ascii=False)
print('wrote', outp)
print('gates', json.dumps(gates, indent=1))
print('NEW med', json.dumps(med_v2, indent=1))
print('OLD med', json.dumps(med_old, indent=1))
