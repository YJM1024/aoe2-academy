#!/usr/bin/env python3
"""R14 SECOND series: post-run analysis of PRE-REGISTERED post-tour low-load perf rounds of the promoted DEFAULT HUD-NEXT path
(no query -> __HUD_FIX__ all on + __HUD_NEXT__ on; app c6b32502…). Adapted from analyze_clean_perf_r12.py.
Reads results/perf-clean-preregistration.json + results/perf/r14-hudnext-clean-r1..9.json. Writes results/perf-quiet-analysis.json (SECOND post-tour low-load series; labels from prereg).
Only own results; production untouched."""
import json, hashlib, datetime
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
PREREG = WORK / 'results/perf-quiet-preregistration.json'
OUT = WORK / 'results/perf-quiet-analysis.json'
prereg = json.loads(PREREG.read_text())
labels = prereg['design']['labels']
APP_SHA = prereg['subject']['app_sha256']
OFF_GOLDEN = 'd4f3dcd4182972ee0ef272f5eb92a97bcc36e1acc7f6e1881c7ed441e0682a66'
R12_DEFAULT_GOLDEN = '825393222706209e48aeeb612f1ff875675247fdf7d5dd28f910a6b0d32b4937'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def med(a):
    s = sorted(a); n = len(s)
    return s[(n-1)//2] if n % 2 else (s[n//2 - 1] + s[n//2]) / 2
def rnd(x, d=4): return round(x, d) if isinstance(x, (int, float)) else x

rounds = []
for i, label in enumerate(labels, 1):
    f = WORK / 'results/perf' / (label + '.json')
    if not f.exists():
        print('MISSING', f); continue
    j = json.loads(f.read_text())
    shot = j.get('shot') or {}
    shot_path = Path(shot.get('file', '')) if shot.get('file') else None
    if shot_path and not shot_path.is_absolute(): shot_path = WORK / shot_path
    shot_exists = bool(shot_path and shot_path.exists())
    disk_sha = sha(shot_path) if shot_exists else None
    r = {
        'idx': i, 'label': label, 'file': str(f), 'file_sha256': sha(f),
        'generated_at': j.get('generated_at'), 'finished_at': j.get('finishedAt'),
        'inputs_app_sha256': j.get('inputs', {}).get('appSha256'), 'inputs_query': j.get('inputs', {}).get('query'),
        'inputs_frame': j.get('inputs', {}).get('frame'), 'inputs_playMs': j.get('inputs', {}).get('playMs'),
        'inputs_disableGpu': j.get('inputs', {}).get('disableGpu'), 'url': j.get('url'),
        'windowMs': j.get('windowMs'),
        'draws_rAF_playing_interp': j.get('interp', {}).get('playingDraws'),
        'draws_rAF_active_interp': j.get('interp', {}).get('activeDraws'),
        'drawCountInWindow': j.get('render', {}).get('drawCountInWindow'),
        'activePaintRate': j.get('interp', {}).get('activePaintRate'),
        'rafActiveRate': j.get('raf', {}).get('activeRafRate'),
        'rafPlayingFrames': j.get('raf', {}).get('playingFrames'), 'rafActiveFrames': j.get('raf', {}).get('activeFrames'),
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
        'consoleErrors': len(j.get('consoleErrors') or []), 'consoleErrorList': j.get('consoleErrors') or [],
        'fatal': j.get('fatal') or None,
        'shot': {'sha256': shot.get('sha256'), 'bytes': shot.get('bytes'), 'width': shot.get('width'), 'height': shot.get('height'),
                 'file': shot.get('file'), 'exists': shot_exists, 'sha256_on_disk': disk_sha},
        'shot_sha256_equals_disk': bool(shot_exists and shot.get('sha256') == disk_sha),
        'shot_equals_r12_default_golden': bool(shot.get('sha256') == R12_DEFAULT_GOLDEN),
        'shot_equals_off_golden': bool(shot.get('sha256') == OFF_GOLDEN),
    }
    r['inputs_ok'] = bool(r['inputs_app_sha256'] == APP_SHA and r['inputs_query'] == '' and r['inputs_frame'] == 1200 and r['inputs_playMs'] == 6000 and r['inputs_disableGpu'] is True)
    rounds.append(r)

metrics = ['drawCountInWindow','draws_rAF_playing_interp','draws_rAF_active_interp','activePaintRate','rafActiveRate','rafPlayingFrames','p50','p90','p99','max','mean','trueDrawMsPerDraw','legacyRenderMsPerDraw','minimapMsPerDraw','windowMs','tintMs','load1Start','load1End']
def stats(rows):
    o = {'n': len(rows), 'labels': [r['label'] for r in rows]}
    for m in metrics:
        vals = [r[m] for r in rows if isinstance(r.get(m), (int, float))]
        if vals:
            o[m] = {'median': rnd(med(vals), 4), 'min': rnd(min(vals), 4), 'max': rnd(max(vals), 4), 'values_in_label_order': [r.get(m) for r in rows]}
    o['total_consoleErrors'] = sum(r['consoleErrors'] for r in rows)
    o['fatal_count'] = sum(1 for r in rows if r['fatal'])
    o['shot_sha_values'] = sorted(set((r['shot'] or {}).get('sha256') for r in rows))
    o['inputs_ok_count'] = sum(1 for r in rows if r['inputs_ok'])
    return o

# clean-subset criteria (same shape as R10: p50<=83.5, p90<=100.2, rafActive>=0.98, draws>=65, paint>=0.999)
for r in rounds:
    r['meets_clean_subset_criteria'] = bool(r['p50'] is not None and r['p50'] <= 83.5 and r['p90'] is not None and r['p90'] <= 100.2
        and (r['rafActiveRate'] or 0) >= 0.98 and (r['draws_rAF_playing_interp'] or 0) >= 65 and (r['activePaintRate'] or 0) >= 0.999)

all_s = stats(rounds)
# magnitude outliers relative to all-N medians (prereg rule)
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
    r['outlier_by_magnitude'] = mag
    outliers.append({'label': r['label'], 'is_outlier_by_magnitude': mag, 'playingDraws_rel_pct': rnd(rel_d, 2), 'trueDraw_rel_pct': rnd(rel_t, 2),
                     'reasons': reasons, 'kept_in_ITT': True})

clean_rows = [r for r in rounds if not r['outlier_by_magnitude'] and r['meets_clean_subset_criteria']]
clean_s = stats(clean_rows)

# criterion evaluation (prereg criteria C1..C10)
ev = []
ev.append({'id': 'C1', 'rule': '9/9 rounds: consoleErrors empty, fatal null', 'actual': '%d consoleErrors, %d fatal over %d' % (all_s['total_consoleErrors'], all_s['fatal_count'], all_s['n']),
           'pass': all_s['total_consoleErrors'] == 0 and all_s['fatal_count'] == 0 and all_s['n'] == len(labels)})
shas = all_s['shot_sha_values']
file_ok = all(r['shot_sha256_equals_disk'] and r['shot'] and r['shot']['width'] == 1920 and r['shot']['height'] == 1080 and (r['shot']['bytes'] or 0) > 0 for r in rounds)
c2 = bool(all_s['n'] == len(labels) and len(shas) == 1 and shas[0] and file_ok)
ev.append({'id': 'C2', 'rule': '9/9 shot PNG 1920x1080 non-empty, sha identical across all 9 = round1 (new-default golden, reproducible 9/9)', 'actual': '%d unique sha: %s; file_ok=%s; equals_r12_default_golden=%s' % (len(shas), shas, file_ok, any(r['shot_equals_r12_default_golden'] for r in rounds)), 'pass': c2})
ev.append({'id': 'C3', 'rule': '9/9 inputs: app c6b32502…, query "", frame 1200, playMs 6000, disableGpu true', 'actual': '%d/%d' % (all_s['inputs_ok_count'], all_s['n']), 'pass': all_s['inputs_ok_count'] == len(labels)})
pp = all_s.get('draws_rAF_playing_interp', {}).get('median')
ev.append({'id': 'C4', 'rule': 'median playingDraws >= 65', 'actual': pp, 'pass': pp is not None and pp >= 65})
p50 = all_s.get('p50', {}).get('median'); ev.append({'id': 'C5', 'rule': 'median raf p50 <= 83.5 ms', 'actual': p50, 'pass': p50 is not None and p50 <= 83.5})
p90 = all_s.get('p90', {}).get('median'); ev.append({'id': 'C6', 'rule': 'median raf p90 <= 100.2 ms', 'actual': p90, 'pass': p90 is not None and p90 <= 100.2})
ap = all_s.get('activePaintRate', {}).get('median'); ev.append({'id': 'C7', 'rule': 'median activePaintRate >= 0.999', 'actual': ap, 'pass': ap is not None and ap >= 0.999})
ra = all_s.get('rafActiveRate', {}).get('median'); ev.append({'id': 'C8', 'rule': 'median rafActiveRate >= 0.98', 'actual': ra, 'pass': ra is not None and ra >= 0.98})
td = all_s.get('trueDrawMsPerDraw', {}).get('median'); ev.append({'id': 'C9', 'rule': 'median trueDraw within [10.27,11.35] ms (R10 10.81 ±5%); >11.35 = perf regression', 'actual': td, 'pass': td is not None and 10.27 <= td <= 11.35})
c10 = any(r['shot_equals_r12_default_golden'] for r in rounds) is False and c2
ev.append({'id': 'C10', 'rule': '(informational) default frame1200 shot != R12 default golden 825393… i.e. HUDNEXT changed pixels on default route', 'actual': 'equals_r12_default_golden=%s' % any(r['shot_equals_r12_default_golden'] for r in rounds), 'pass': bool(c10), 'informational': True})

gates = [e for e in ev if not e.get('informational')]
out = {
    'schema': 'aoe-w5-r14-quiet-perf-analysis/1',
    'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    'prereg_file': str(PREREG), 'prereg_sha256': sha(PREREG),
    'app_sha256': APP_SHA, 'r12_default_golden_825393': R12_DEFAULT_GOLDEN, 'off_golden_d4f3': OFF_GOLDEN,
    'r10_reference_itt': prereg['r10_reference_itt'],
    'rounds': rounds, 'all_n_ITT': all_s, 'clean_subset': clean_s, 'outliers': outliers,
    'prereg_criteria_eval': ev, 'prereg_criteria_passed': sum(1 for e in gates if e['pass']), 'prereg_criteria_total_gates': len(gates),
    'all_gates_pass': all(e['pass'] for e in gates),
    'verdict': ('MET all %d/%d gates' % (sum(1 for e in gates if e['pass']), len(gates))) if all(e['pass'] for e in gates) else ('FAILED: ' + ', '.join(e['id'] for e in gates if not e['pass'])),
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
print('rounds', len(rounds), 'clean', len(clean_rows), 'outlierMag', sum(1 for o in outliers if o['is_outlier_by_magnitude']))
for r in rounds:
    print(' %-16s plays %2s dcw %2s p50 %s p90 %s active %s raf %s true %s load %s->%s shot %s err %s' % (
        r['label'], r['draws_rAF_playing_interp'], r['drawCountInWindow'], r['p50'], r['p90'], r['activePaintRate'], r['rafActiveRate'], r['trueDrawMsPerDraw'],
        r['load1Start'], r['load1End'], (r['shot'] or {}).get('sha256', '')[:12], r['consoleErrors']))
for name, s in [('ALL_N', all_s), ('CLEAN', clean_s)]:
    print(name, 'n', s['n'], {k: s.get(k, {}).get('median') for k in ['draws_rAF_playing_interp','drawCountInWindow','p50','p90','activePaintRate','rafActiveRate','trueDrawMsPerDraw','windowMs']})
print('CRITERIA')
for e in ev: print(' ', 'PASS' if e['pass'] else 'FAIL', e['id'], 'actual=', e['actual'])
print('VERDICT', out['verdict'])
