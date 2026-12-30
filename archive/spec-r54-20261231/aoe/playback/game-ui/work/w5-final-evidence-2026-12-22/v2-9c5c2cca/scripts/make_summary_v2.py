#!/usr/bin/env python3
"""Aggregate v2 evidence for final default app 9c5c2cca (fog live union).
Reads only files under this v2 dir + historical evidence; writes results/summary-final-9c5c2cca.json."""
import os, json, glob, statistics, hashlib, datetime
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.dirname(V2)
GUI = os.path.abspath(os.path.join(EV, '..', '..'))
def load(p, default=None):
    return json.load(open(p)) if os.path.exists(p) else default
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def med(a):
    a = [x for x in a if isinstance(x, (int, float))]
    return round(statistics.median(a), 3) if a else None
def rng(a):
    a = [x for x in a if isinstance(x, (int, float))]
    return [min(a), max(a)] if a else None
def medrow(rows, keys):
    out = {}
    for k in keys:
        vals = [r.get(k) for r in rows if isinstance(r.get(k), (int, float))]
        if vals: out[k] = {'median': round(statistics.median(vals), 3), 'min': min(vals), 'max': max(vals)}
    return out

def series(paths):
    rows = []
    for p in sorted(paths):
        r = load(p)
        tr = r.get('interp', {}).get('trace', [])
        pause = r.get('pause', {})
        win = round(pause.get('pauseMs', 0) - tr[0]['ms'], 1) if tr else None
        raf = r.get('raf', {}); iv = raf.get('intervalsMs') or {}
        rd = r.get('render', {}); it = r.get('interp', {}); tw = r.get('tintWindow', {})
        fo = r.get('fog', {}); fd = fo.get('delta') or {}
        fb = (fo.get('before') or {}); fa = (fo.get('after') or {})
        row = {
            'run': r.get('label'), 'windowMs': r.get('windowMs'), 'pageClockPlayWindowMs': win,
            'gotoFrameMs': r.get('gotoFrameMs'), 'draws': rd.get('drawCountInWindow'),
            'playingDraws': it.get('playingDraws'), 'activeDraws': it.get('activeDraws'),
            'activePaintRate': it.get('activePaintRate'), 'activeRafRate': raf.get('activeRafRate'),
            'frameBefore': (r.get('liveness') or {}).get('frameBefore', (r.get('before') or {}).get('frame')),
            'frameAfter': (r.get('liveness') or {}).get('frameAfter', (r.get('after') or {}).get('frame')),
            'frameAdvance': (r.get('liveness') or {}).get('frameAdvance', ((r.get('after') or {}).get('frame') - (r.get('before') or {}).get('frame')) if (r.get('after') or {}).get('frame') is not None and (r.get('before') or {}).get('frame') is not None else None),
            'traceSpanMs': round(tr[-1]['ms'] - tr[0]['ms'], 1) if tr else None,
            'rafN': iv.get('n'), 'rafP50Ms': iv.get('p50'), 'rafP90Ms': iv.get('p90'), 'rafMeanMs': iv.get('mean'), 'rafMaxMs': iv.get('max'),
            'rafPlayingFrames': raf.get('playingFrames'), 'rafActiveFrames': raf.get('activeFrames'),
            'trueDrawMsPerDraw': rd.get('trueDrawMsPerDraw'), 'trueDrawMsInWindow': rd.get('trueDrawMsInWindow'),
            'legacyRenderMsPerDraw': rd.get('legacyRenderMsPerDraw'), 'minimapMsPerDraw': rd.get('minimapMsPerDraw'),
            'tintCalls': tw.get('calls'), 'tintMs': tw.get('ms'),
            'shotSha256': (r.get('shot') or {}).get('sha256'), 'consoleErrors': len(r.get('consoleErrors', [])), 'fatal': r.get('fatal'),
            'fontDecodeMsBefore': ((r.get('fonts') or {}).get('before') or {}).get('stats', {}).get('pageDecodeMs'),
            'fontsLoadedBefore': ((r.get('fonts') or {}).get('before') or {}).get('loaded'),
            'fontsDrawsAfter': ((r.get('fonts') or {}).get('after') or {}).get('stats', {}).get('draws'),
            'loadavgAtStart': r.get('loadavgAtStart'), 'loadavgAtEnd': r.get('loadavgAtEnd'),
        }
        if win and row.get('frameAdvance') is not None:
            row['drawsPerSec'] = round(row['draws'] / (win / 1000), 2)
            row['playingDrawsPerSec'] = round(row['playingDraws'] / (win / 1000), 2)
            row['timelineFramesPerSec'] = round(row['frameAdvance'] / (win / 1000), 2)
        if fo:
            row['fog'] = {
                'before': {k: fb.get(k) for k in ['mode', 'defaultMode', 'requestedFog', 'normalizedFog', 'fallback', 'live', 'policy', 'fieldKind', 'engineRule', 'currentCached', 'currentFrame', 'cacheSize', 'pending', 'fetchErrors', 'failed', 'applies', 'applyMsTotal', 'fetched', 'bytes']},
                'after': {k: fa.get(k) for k in ['mode', 'policy', 'currentCached', 'currentFrame', 'cacheSize', 'pending', 'fetchErrors', 'failed', 'applies', 'applyMsTotal', 'fetched', 'bytes']},
                'delta': {k: fd.get(k) for k in ['fetched', 'bytes', 'applies', 'applyMsTotal', 'fetchErrors', 'failed', 'evictions', 'applyMsPerApply', 'appliesPerDraw']},
            }
            row['fogApplyMsTotal'] = fd.get('applyMsTotal'); row['fogApplies'] = fd.get('applies'); row['fogApplyMsPerApply'] = fd.get('applyMsPerApply')
            row['fogFetched'] = fd.get('fetched'); row['fogFetchErrors'] = fd.get('fetchErrors'); row['fogFailed'] = fd.get('failed')
            row['fogApplyMsPerDraw'] = round(fd.get('applyMsTotal', 0) / row['draws'], 3) if fd and row.get('draws') else None
        rows.append(row)
    return rows

MED_KEYS = ['windowMs', 'pageClockPlayWindowMs', 'gotoFrameMs', 'draws', 'playingDraws', 'activeDraws', 'activePaintRate', 'activeRafRate', 'frameAdvance', 'rafP50Ms', 'rafP90Ms', 'rafMeanMs', 'rafMaxMs', 'trueDrawMsPerDraw', 'minimapMsPerDraw', 'tintCalls', 'drawsPerSec', 'playingDrawsPerSec', 'timelineFramesPerSec', 'fogApplyMsTotal', 'fogApplies', 'fogApplyMsPerApply', 'fogApplyMsPerDraw', 'fogFetched']

out = {'schema': 'aoe-w5-final-evidence-v2/1', 'generated_at': datetime.datetime.now().astimezone().isoformat(), 'subject': '9c5c2cca5d767a61584397068f89647ffb61c344729ae64dfc54fcc9481894be'}
hashes = load(os.path.join(V2, 'results/hashes.json'), {})
out['subject_hashes'] = hashes
# ---- stats ----
score = load(os.path.join(V2, 'results/stats-score.json'), {})
live = load(os.path.join(V2, 'tmp/final-live.json'), {})
reg = os.path.join(EV, '..', 'w5-regression-2026-12-22', 'shots')
old_shots = os.path.join(EV, 'shots')
v2_shots = os.path.join(V2, 'shots')
tabs = []
for t in live.get('tabs', []):
    n = t['tab']; fn = f'final-tab{n}.png'
    tabs.append({'tab': n, 'loaded': t['state'].get('loaded'), 'error': t['state'].get('error'), 'err': t['state'].get('err'), 'drawMs': t['state'].get('drawMs'), 'draws': t['state'].get('draws'),
                 'shot_sha256': t['shot']['sha256'], 'bytes': t['shot']['bytes'],
                 'same_as_8907_shot': os.path.exists(os.path.join(old_shots, fn)) and sha(os.path.join(v2_shots, fn)) == sha(os.path.join(old_shots, fn)),
                 'same_as_d3536477_regression_shot': os.path.exists(os.path.join(reg, fn)) and sha(os.path.join(v2_shots, fn)) == sha(os.path.join(reg, fn))})
stat = {'json': score.get('final'), 'tabs': tabs, 'all_ge_0.98': bool(score.get('final')) and all(v['ssim'] >= 0.98 for v in score['final'].values()),
        'byte_identical_to_8907_all': all(x['same_as_8907_shot'] for x in tabs), 'byte_identical_to_d3536477_all': all(x['same_as_d3536477_regression_shot'] for x in tabs),
        'exceptions': live.get('exceptions'), 'consoleErrors': live.get('console'), 'log': live.get('log'), 'fonts': live.get('fonts'), 'bootMs': live.get('bootMs')}
out['stats_5pages'] = stat
# ---- smoke ----
sm = load(os.path.join(V2, 'results/basic-smoke.json'), {})
old_sm = load(os.path.join(EV, 'results/basic-smoke.json'), {})
def vis_stats(d):
    vis = [r for r in d.get('resources', []) if 'visibility' in str(r.get('url', ''))]
    return {'responses': len(vis), 'statuses': sorted(set(r.get('status') for r in vis)), 'policy_union': sum(1 for r in vis if 'policy=union' in str(r.get('url', ''))), 'sample': vis[0]['url'] if vis else None}
out['smoke'] = {'ok': sm.get('ok'), 'passed': sum(1 for c in sm.get('checks', []) if c.get('ok')), 'total': len(sm.get('checks', [])), 'app_sha256': (sm.get('hashes', {}).get('public/app.js') or {}).get('sha256'),
                'failed_checks': [c for c in sm.get('checks', []) if not c.get('ok')], 'exceptions': len(sm.get('exceptions', [])), 'consoleErrors': len(sm.get('consoleErrors', [])),
                'logEntries': sm.get('logEntries', []), 'old_8907_logEntries': old_sm.get('logEntries', []), 'networkFailures': len(sm.get('networkFailures', [])), 'old_8907_networkFailures': len(old_sm.get('networkFailures', [])),
                'httpErrors': sm.get('httpErrors', []), 'visibility': vis_stats(sm), 'old_8907_resources': len(old_sm.get('resources', [])), 'resources': len(sm.get('resources', [])),
                'initial': sm.get('measurements', {}).get('initial'), 'playback': sm.get('measurements', {}).get('playback'), 'fonts': sm.get('measurements', {}).get('fonts'),
                'loadavgAtStart': sm.get('loadavgAtStart'), 'loadavgAtEnd': sm.get('loadavgAtEnd')}
# ---- perf ----
def perf_block(paths, extra=None):
    rows = series(paths)
    b = {'runs': rows, 'n': len(rows), 'medians': medrow(rows, MED_KEYS) if rows else {}}
    if extra: b.update(extra)
    return b
new_paths = glob.glob(os.path.join(V2, 'results/perf/final-9c5c2cca-v2-r*.json'))
old8907_paths = glob.glob(os.path.join(EV, 'results/perf/final-8907-v2-r*.json'))
old679_paths = glob.glob(os.path.join(EV, '..', 'w5-perf', 'results', 'p2-prefetch200-r*.json'))
off_paths = glob.glob(os.path.join(V2, 'results/perf/final-9c5c2cca-fogoff-r*.json'))
driver = load(os.path.join(V2, 'results/perf/_driver_log.json'), {})
new = perf_block(new_paths)
old8907 = perf_block(old8907_paths)
old679 = perf_block(old679_paths)
off = perf_block(off_paths) if off_paths else None
# gate evaluation on new default
m = new['medians']
def mv(k): return (m.get(k) or {}).get('median')
gates = {
 'stats_5pages_all_ge_0.98': stat['all_ge_0.98'],
 'smoke_27_of_27': out['smoke']['ok'] is True and out['smoke']['passed'] == 27,
 'perf_n5_complete': new['n'] >= 5,
 'perf_draws_per_6s_median_ge_60': mv('draws') is not None and mv('draws') >= 60,
 'perf_true_js_draw_median_le_16.7ms': mv('trueDrawMsPerDraw') is not None and mv('trueDrawMsPerDraw') <= 16.7,
 'perf_raf_p50_median_le_100ms_response_gate': mv('rafP50Ms') is not None and mv('rafP50Ms') <= 100,
 'perf_active_paint_rate_ge_0.5': mv('activePaintRate') is not None and mv('activePaintRate') >= 0.5,
 'perf_no_console_errors': new['n'] > 0 and all(r['consoleErrors'] == 0 and not r['fatal'] for r in new['runs']),
 'sixty_fps_target_raf_p50_le_16.7ms': mv('rafP50Ms') is not None and mv('rafP50Ms') <= 16.7,
 'fog_default_live_union_engaged_all_runs': new['n'] > 0 and all(((r.get('fog') or {}).get('before') or {}).get('mode') == 'live' and ((r.get('fog') or {}).get('before') or {}).get('policy') == 'union' and ((r.get('fog') or {}).get('delta') or {}).get('fetchErrors') == 0 and ((r.get('fog') or {}).get('delta') or {}).get('failed') == 0 for r in new['runs']),
 'frame1200_screenshot_same_as_8907_baseline': new['n'] > 0 and all(r['shotSha256'] == 'a710706354a1deb3de6a9f1b827ade315b51027e6d3571bfdb34e0a173e58a7d' for r in new['runs']),
 'gpu_enabled_tested': False, 'real_device_tested': False, 'multi_browser_tested': False,
}
# delta table (new - old8907 median, old679 median)
delta = {}
for k in ['draws', 'playingDraws', 'activeDraws', 'activePaintRate', 'frameAdvance', 'rafP50Ms', 'rafP90Ms', 'trueDrawMsPerDraw', 'minimapMsPerDraw', 'tintCalls', 'drawsPerSec', 'playingDrawsPerSec', 'timelineFramesPerSec']:
    nv = mv(k); ov = (old8907['medians'].get(k) or {}).get('median'); o679 = (old679['medians'].get(k) or {}).get('median')
    delta[k] = {'new': nv, 'old_8907': ov, 'old_67945546': o679,
                'delta_vs_8907': round(nv - ov, 3) if isinstance(nv, (int, float)) and isinstance(ov, (int, float)) else None,
                'pct_vs_8907': round((nv - ov) / ov * 100, 1) if isinstance(nv, (int, float)) and isinstance(ov, (int, float)) and ov else None}
out['perf'] = {'harness': {'what': 'same bench-final harness as 8907 run (fresh upstream server.mjs --port 0, proxy serves v2 frozen snapshot app/index/css/ui-fonts, fresh headless Chrome --disable-gpu 1920x1080 DPR1, frame 1200, trace 2959, 6s 1x, paused), plus read-only getFogState before/after and derived fog delta', 'v2_script': os.path.join(V2, 'scripts/bench-final.mjs'), 'snapshot': os.path.join(V2, 'snapshot'), 'changes_vs_8907_bench': 'GUI depth fixed to 4 levels; read-only api.getFogState() before/after play; added fog delta + fog-apply ms fields'},
                'new_default_9c5c2cca_n5': new, 'old_8907_default_no_fog_n5': old8907, 'old_67945546_n5': old679,
                'fog_off_control_on_9c5c2cca': off, 'discarded_or_invalid_attempts': driver.get('attempts', []), 'gates': gates, 'delta': delta,
                'shot_sha256_new': sorted(set(r['shotSha256'] for r in new['runs'])), 'shot_sha256_old_8907': sorted(set(r['shotSha256'] for r in old8907['runs'])),
                'loadavg_all': [x for r in new['runs'] for x in ([r.get('loadavgAtStart'), r.get('loadavgAtEnd')] if r.get('loadavgAtStart') else [])]}
outp = os.path.join(V2, 'results', 'summary-final-9c5c2cca.json')
json.dump(out, open(outp, 'w'), indent=1)
print('wrote', outp)
print('new n', new['n'], 'old8907 n', old8907['n'], 'old679 n', old679['n'], 'off n', (off or {}).get('n'))
for k in ['draws','playingDraws','activeDraws','activePaintRate','rafP50Ms','rafP90Ms','trueDrawMsPerDraw','frameAdvance','minimapMsPerDraw','tintCalls','drawsPerSec','timelineFramesPerSec','fogApplyMsTotal','fogApplyMsPerApply','fogApplyMsPerDraw','fogApplies','fogFetched']:
    print(k, m.get(k), '| delta', delta.get(k))
print('gates', json.dumps(gates))
