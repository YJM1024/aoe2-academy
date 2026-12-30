#!/usr/bin/env python3
"""R10: post-run analysis of PRE-REGISTERED quiet-window default (d5d68549) perf rounds.
Reads results/perf-clean-preregistration.json + results/perf/r10-d5-clean-r1..9.json.
Writes results/perf-clean-analysis.json (all raw rounds, medians/min/max, clean subsets, outliers, prereg criteria).
No production files are read or written; only own results.
"""
import json, hashlib, datetime, statistics, sys
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
PREREG = WORK / 'results/perf-clean-preregistration.json'
OUT = WORK / 'results/perf-clean-analysis.json'
prereg = json.loads(PREREG.read_text())
labels = prereg['design']['labels']
expected_golden = prereg['expected_golden']['shot_sha256']

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def med(a):
    s = sorted(a); n = len(s)
    return s[(n-1)//2] if n % 2 else (s[n//2 - 1] + s[n//2]) / 2
def rnd(x, d=4):
    return round(x, d) if isinstance(x, (int, float)) else x

rounds = []
for i, label in enumerate(labels, 1):
    f = WORK / 'results/perf' / (label + '.json')
    if not f.exists():
        print('MISSING', f); rounds.append(None); continue
    j = json.loads(f.read_text())
    shot = j.get('shot') or {}
    shot_file = shot.get('file')
    shot_path = Path(shot_file) if shot_file else None
    if shot_path and not shot_path.is_absolute():
        shot_path = WORK / shot_path
    shot_exists = bool(shot_path and shot_path.exists())
    rounds.append({
        'idx': i, 'label': label, 'file': str(f), 'file_sha256': sha(f),
        'generated_at': j.get('generated_at'), 'finished_at': j.get('finishedAt'),
        'inputs_app_sha256': j.get('inputs', {}).get('appSha256'),
        'inputs_query': j.get('inputs', {}).get('query'), 'inputs_frame': j.get('inputs', {}).get('frame'),
        'inputs_playMs': j.get('inputs', {}).get('playMs'), 'inputs_disableGpu': j.get('inputs', {}).get('disableGpu'),
        'windowMs': j.get('windowMs'),
        'draws_rAF_playing_interp': j.get('interp', {}).get('playingDraws'),
        'draws_rAF_active_interp': j.get('interp', {}).get('activeDraws'),
        'drawCountInWindow': j.get('render', {}).get('drawCountInWindow'),
        'activePaintRate': j.get('interp', {}).get('activePaintRate'),
        'rafActiveRate': j.get('raf', {}).get('activeRafRate'),
        'rafPlayingFrames': j.get('raf', {}).get('playingFrames'),
        'rafActiveFrames': j.get('raf', {}).get('activeFrames'),
        'raf_totalFrames': j.get('raf', {}).get('totalFrames'),
        'p50': rnd(j.get('raf', {}).get('intervalsMs', {}).get('p50'), 2),
        'p90': rnd(j.get('raf', {}).get('intervalsMs', {}).get('p90'), 2),
        'p99': rnd(j.get('raf', {}).get('intervalsMs', {}).get('p99'), 2),
        'max': rnd(j.get('raf', {}).get('intervalsMs', {}).get('max'), 2),
        'mean': rnd(j.get('raf', {}).get('intervalsMs', {}).get('mean'), 2),
        'trueDrawMsPerDraw': j.get('render', {}).get('trueDrawMsPerDraw'),
        'legacyRenderMsPerDraw': j.get('render', {}).get('legacyRenderMsPerDraw'),
        'minimapMsPerDraw': j.get('render', {}).get('minimapMsPerDraw'),
        'tintMs': j.get('tintWindow', {}).get('ms'),
        'loadStart': [rnd(x, 2) for x in (j.get('loadavgAtStart') or [])],
        'loadEnd': [rnd(x, 2) for x in (j.get('loadavgAtEnd') or [])],
        'load1Start': rnd((j.get('loadavgAtStart') or [None])[0], 2),
        'load1End': rnd((j.get('loadavgAtEnd') or [None])[0], 2),
        'consoleErrors': len(j.get('consoleErrors') or []),
        'consoleErrorList': j.get('consoleErrors') or [],
        'fatal': j.get('fatal') or None,
        'shot': ({'sha256': shot.get('sha256'), 'bytes': shot.get('bytes'), 'width': shot.get('width'), 'height': shot.get('height'),
                  'file': shot_file, 'exists': shot_exists, 'sha256_on_disk': sha(shot_path) if shot_exists else None} if shot else None),
        'shot_is_expected_golden': bool(shot and shot.get('sha256') == expected_golden),
        'shot_sha256_equals_disk': bool(shot and shot_exists and shot.get('sha256') == sha(shot_path)),
        'inputs_ok': (j.get('inputs', {}).get('appSha256') == prereg['artifact']['app_sha256'] and j.get('inputs', {}).get('query') == ''
                      and j.get('inputs', {}).get('frame') == 1200 and j.get('inputs', {}).get('playMs') == 6000 and j.get('inputs', {}).get('disableGpu') is True),
    })

rounds = [r for r in rounds if r]
crit = prereg['design']['clean_subset_criteria_same_as_R7']
for r in rounds:
    r['meets_clean_subset_criteria'] = (r['p50'] is not None and r['p90'] is not None and r['rafActiveRate'] is not None and r['draws_rAF_playing_interp'] is not None
        and r['p50'] <= crit['raf_p50_ms_le'] and r['p90'] <= crit['raf_p90_ms_le'] and r['rafActiveRate'] >= crit['activeRafRate_ge'] and r['draws_rAF_playing_interp'] >= crit['playingDraws_ge'])
    r['meets_strict_clean_plus_paint_1'] = bool(r['meets_clean_subset_criteria'] and r['activePaintRate'] >= 0.999)
    r['meets_w1_style_clean_rule_for_reference'] = bool(r['windowMs'] is not None and 6300 <= r['windowMs'] <= 6600 and (r['minimapMsPerDraw'] or 9) < 1.0)

metrics = ['drawCountInWindow','draws_rAF_playing_interp','draws_rAF_active_interp','activePaintRate','rafActiveRate','rafPlayingFrames','p50','p90','p99','max','mean','trueDrawMsPerDraw','legacyRenderMsPerDraw','minimapMsPerDraw','windowMs','tintMs','load1Start','load1End']
def stats(rows, prefix=''):
    o = {'n': len(rows), 'labels': [r['label'].replace(prefix, '') for r in rows]}
    for m in metrics:
        vals = [r[m] for r in rows if isinstance(r.get(m), (int, float))]
        if vals:
            o[m] = {'median': rnd(med(vals), 4), 'min': rnd(min(vals), 4), 'max': rnd(max(vals), 4), 'values_in_label_order': [r.get(m) for r in rows]}
    o['total_consoleErrors'] = sum(r['consoleErrors'] for r in rows)
    o['fatal_count'] = sum(1 for r in rows if r['fatal'])
    o['golden_shot_count'] = sum(1 for r in rows if r['shot_is_expected_golden'])
    o['shot_sha_values'] = sorted(set((r['shot'] or {}).get('sha256') for r in rows))
    o['inputs_ok_count'] = sum(1 for r in rows if r['inputs_ok'])
    o['meets_clean_count'] = sum(1 for r in rows if r['meets_clean_subset_criteria'])
    o['meets_strict_clean_count'] = sum(1 for r in rows if r['meets_strict_clean_plus_paint_1'])
    return o

all_s = stats(rounds, 'r10-d5-clean-')
clean_rows = [r for r in rounds if r['meets_clean_subset_criteria']]
strict_rows = [r for r in rounds if r['meets_strict_clean_plus_paint_1']]
w1_rows = [r for r in rounds if r['meets_w1_style_clean_rule_for_reference']]
clean_s = stats(clean_rows, 'r10-d5-clean-')
strict_s = stats(strict_rows, 'r10-d5-clean-')
w1_s = stats(w1_rows, 'r10-d5-clean-')

# outliers: relative to all-N medians (same rule as R7)
outliers = []
for r in rounds:
    md = all_s['draws_rAF_playing_interp']['median']; mt = all_s['trueDrawMsPerDraw']['median']
    rel_d = (r['draws_rAF_playing_interp'] - md) / md * 100 if md else None
    rel_t = (r['trueDrawMsPerDraw'] - mt) / mt * 100 if mt else None
    mag = bool((rel_d is not None and abs(rel_d) > 10) or (rel_t is not None and abs(rel_t) > 20))
    reasons = []
    if rel_d is not None and abs(rel_d) > 10: reasons.append('playingDraws %s vs median %s (%+.1f%% >10%%)' % (r['draws_rAF_playing_interp'], md, rel_d))
    if rel_t is not None and abs(rel_t) > 20: reasons.append('trueDraw %s vs median %s (%+.1f%% >20%%)' % (r['trueDrawMsPerDraw'], mt, rel_t))
    if not r['meets_clean_subset_criteria']: reasons.append('fails clean-subset criteria')
    if not r['shot_is_expected_golden']: reasons.append('shot sha != expected golden')
    outliers.append({'label': r['label'], 'is_outlier_by_magnitude': mag, 'is_outlier_any_rule': bool(mag or reasons),
                     'playingDraws_rel_pct': rnd(rel_d, 2), 'trueDraw_rel_pct': rnd(rel_t, 2), 'reasons': reasons})

def crit_eval(rows, a):
    ev = []
    ev.append({'id': 'no_fatal_no_consoleErrors_all', 'rule': '0 errors/fatal on %d/%d' % (len(labels), len(labels)),
               'actual': '%d consoleErrors, %d fatal over %d' % (a['total_consoleErrors'], a['fatal_count'], a['n']),
               'pass': a['total_consoleErrors'] == 0 and a['fatal_count'] == 0 and a['n'] == len(labels)})
    ev.append({'id': 'golden_shot_all', 'rule': 'shot sha == %s on %d/%d (file hash verified)' % (expected_golden, len(labels), len(labels)),
               'actual': '%d/%d; unique shas=%s' % (a['golden_shot_count'], a['n'], a['shot_sha_values']),
               'pass': a['golden_shot_count'] == len(labels)})
    ev.append({'id': 'inputs_ok_all', 'rule': 'app sha d5d68549…, query empty, frame 1200, playMs 6000, disableGpu true on all',
               'actual': '%d/%d' % (a['inputs_ok_count'], a['n']), 'pass': a['inputs_ok_count'] == len(labels)})
    pp = a.get('draws_rAF_playing_interp', {}).get('median')
    ev.append({'id': 'median_playingDraws_W1_expected_65_69', 'rule': 'median interp.playingDraws in [65,69] (W1 expected 67 ±2)',
               'actual': pp, 'pass': pp is not None and 65 <= pp <= 69})
    p50 = a.get('p50', {}).get('median'); ev.append({'id': 'median_p50_le_83_5', 'rule': 'median raf p50 <= 83.5 ms', 'actual': p50, 'pass': p50 is not None and p50 <= 83.5})
    p90 = a.get('p90', {}).get('median'); ev.append({'id': 'median_p90_le_100_2', 'rule': 'median raf p90 <= 100.2 ms', 'actual': p90, 'pass': p90 is not None and p90 <= 100.2})
    ap = a.get('activePaintRate', {}).get('median'); ev.append({'id': 'median_activePaintRate_ge_0_999', 'rule': 'median interp.activePaintRate >= 0.999 (W1 expected 1.0)', 'actual': ap, 'pass': ap is not None and ap >= 0.999})
    ra = a.get('rafActiveRate', {}).get('median'); ev.append({'id': 'median_rafActiveRate_ge_0_98', 'rule': 'median raf.activeRafRate >= 0.98', 'actual': ra, 'pass': ra is not None and ra >= 0.98})
    td = a.get('trueDrawMsPerDraw', {}).get('median'); ev.append({'id': 'median_trueDraw_in_10_31_11_31', 'rule': 'median trueDrawMsPerDraw in [10.31,11.31] ms (W1 expected ~10.81 ±0.5; R9 fogfold 10.93 inside)', 'actual': td, 'pass': td is not None and 10.31 <= td <= 11.31})
    return ev

ev = crit_eval(rounds, all_s)
out = {
    'schema': 'aoe-w5-r10-clean-perf-analysis/1',
    'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    'prereg_file': str(PREREG), 'prereg_sha256': sha(PREREG),
    'expected_golden_shot_sha256': expected_golden,
    'note_on_endpoint_names': prereg['endpoints'],
    'w1_expected_reference': prereg['w1_expected_reference'],
    'rounds': rounds,
    'all_n': all_s, 'clean_subset': clean_s, 'strict_clean_paint1_subset': strict_s,
    'w1_style_clean_subset_for_reference_only': {'rule': '6300 <= windowMs <= 6600 AND minimapMsPerDraw < 1.0', **w1_s},
    'outliers': outliers,
    'prereg_criteria_eval': ev,
    'prereg_criteria_passed': sum(1 for e in ev if e['pass']), 'prereg_criteria_total': len(ev),
    'prereg_success_rule_met_all': all(e['pass'] for e in ev),
    'counts': {'rounds': len(rounds), 'clean_subset': len(clean_rows), 'strict_clean': len(strict_rows), 'outliers_by_magnitude': sum(1 for o in outliers if o['is_outlier_by_magnitude'])},
    'golden_note': ('run1 shot matches pre-registered W1/R9 fogfold golden ' + expected_golden if any(r['shot_is_expected_golden'] for r in rounds) else
                    'MISMATCH vs pre-registered expected golden; actual unique shot shas=' + str(all_s['shot_sha_values'])),
    'w1_verdict': ('MET all %d/%d prereg criteria' % (sum(1 for e in ev if e['pass']), len(ev))) if all(e['pass'] for e in ev) else ('PARTIAL %d/%d: ' % (sum(1 for e in ev if e['pass']), len(ev)) + ', '.join(e['id'] for e in ev if not e['pass'])),
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
print('rounds', len(rounds), 'clean', len(clean_rows), 'strict', len(strict_rows), 'outlierMag', out['counts']['outliers_by_magnitude'])
print('golden_note', out['golden_note'])
for r in rounds:
    print(' %-16s plays %2s dcw %2s p50 %s p90 %s active %s raf %s true %s load %s->%s shot %s err %s' % (
        r['label'], r['draws_rAF_playing_interp'], r['drawCountInWindow'], r['p50'], r['p90'], r['activePaintRate'], r['rafActiveRate'], r['trueDrawMsPerDraw'],
        r['load1Start'], r['load1End'], (r['shot'] or {}).get('sha256', '')[:12], r['consoleErrors']))
for name, s in [('ALL_N', all_s), ('CLEAN', clean_s), ('STRICT', strict_s), ('W1STYLE', w1_s)]:
    print(name, 'n', s['n'], {k: s.get(k, {}).get('median') for k in ['draws_rAF_playing_interp','drawCountInWindow','p50','p90','activePaintRate','rafActiveRate','trueDrawMsPerDraw','windowMs']})
print('CRITERIA')
for e in ev: print(' ', 'PASS' if e['pass'] else 'FAIL', e['id'], 'actual=', e['actual'])
print('VERDICT', out['w1_verdict'])
