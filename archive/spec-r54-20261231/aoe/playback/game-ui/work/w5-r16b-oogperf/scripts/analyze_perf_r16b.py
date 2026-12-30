#!/usr/bin/env python3
"""W5-R16B low-load confirmatory perf analysis (pre-registered; candidate oogfix vs current default c6).
Reads results/perf-preregistration.json (frozen BEFORE any round), results/perf/r16b-{cand,base}-r1..7.json,
and logs/gate-r16b.tsv (pre-launch gate records written by the runner).
ITT: all 7 candidate + all 7 baseline rounds, never dropped. not-quiet = load1 at round start > QUIET OR at end > QUIET
(stays in ITT; quiet subset is diagnostic only). Writes results/perf-analysis.json. Read-only w.r.t. production."""
import json, hashlib, datetime, statistics
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
PREREG = WORK / 'results/perf-preregistration.json'
OUT = WORK / 'results/perf-analysis.json'
TSV = WORK / 'logs/gate-r16b.tsv'
R14_DEFAULT_GOLDEN = '047d63173954723f6a56094aed3a93fa06454cc2175fd37cfb5e76dfb59f047e'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rnd(x, d=4): return round(x, d) if isinstance(x, (int, float)) else x
def med(a):
    a = [x for x in a if isinstance(x, (int, float))]
    return statistics.median(a) if a else None

prereg = json.loads(PREREG.read_text())
N = prereg['design']['N']
labels = {'cand': prereg['design']['labels_candidate'], 'base': prereg['design']['labels_baseline']}
APP_SHA = {'cand': prereg['subject']['candidate']['app_sha256'], 'base': prereg['subject']['baseline']['app_sha256']}
QUIET_START = float(prereg['design']['quiet_threshold_load1_start'])
QUIET_END = float(prereg['design']['quiet_threshold_load1_end'])
GATE = float(prereg['design']['load_gate_threshold_load1'])

# ---- gate TSV ----
gate_rows = {}
if TSV.exists():
    lines = TSV.read_text().strip().split('\n')
    hdr = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip(): continue
        vals = ln.split('\t')
        d = dict(zip(hdr, vals))
        gate_rows[d.get('label')] = d

def num(x):
    try: return float(x)
    except Exception: return None

def read_round(arm, label, idx):
    f = WORK / 'results/perf' / (label + '.json')
    g = gate_rows.get(label, {})
    base = {
        'arm': arm, 'block': idx, 'label': label, 'file': str(f),
        'file_exists': f.exists(), 'file_sha256': sha(f) if f.exists() else None,
        'gate': {
            'wait_started': g.get('wait_started'), 'launch_time': g.get('launch_time'),
            'gate_load1': num(g.get('gate_load1')), 'gate_load5': num(g.get('gate_load5')), 'gate_load15': num(g.get('gate_load15')),
            'waited_seconds': num(g.get('waited_seconds')), 'busy_at_launch': num(g.get('busy_at_launch')),
            'gate_timeout': g.get('gate_timeout') == '1', 'rc': num(g.get('rc')),
            'done_time': g.get('done_time'), 'done_load1': num(g.get('done_load1')),
            'done_load5': num(g.get('done_load5')), 'done_load15': num(g.get('done_load15')),
            'gate_row_present': label in gate_rows,
        },
    }
    if not f.exists():
        base.update({'missing': True})
        return base
    j = json.loads(f.read_text())
    shot = j.get('shot') or {}
    shot_path = Path(shot['file']) if shot.get('file') else None
    shot_exists = bool(shot_path and shot_path.exists())
    disk_sha = sha(shot_path) if shot_exists else None
    r = dict(base)
    r.update({
        'missing': False,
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
        'trueDrawMsInWindow': j.get('render', {}).get('trueDrawMsInWindow'),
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
    })
    r['inputs_ok'] = bool(r['inputs_app_sha256'] == APP_SHA[arm] and r['inputs_query'] == '' and r['inputs_frame'] == 1200
                          and r['inputs_playMs'] == 6000 and r['inputs_disableGpu'] is True)
    r['shot_sha256_equals_disk'] = bool(shot_exists and shot.get('sha256') == disk_sha)
    r['shot_equals_r14_default_golden'] = bool(shot.get('sha256') == R14_DEFAULT_GOLDEN)
    # pre-registered quiet / not-quiet: gate_ok AND load1Start <= QUIET_START AND load1End <= QUIET_END
    r['gate_timeout'] = bool(r['gate'].get('gate_timeout'))
    r['gate_ok'] = bool((not r['gate_timeout']) and (r['gate'].get('busy_at_launch') == 0)
                        and (r['gate'].get('gate_load1') is not None) and (r['gate']['gate_load1'] <= GATE))
    r['not_quiet'] = bool((not r['gate_ok']) or (r['load1Start'] is None) or (r['load1End'] is None)
                          or (r['load1Start'] > QUIET_START) or (r['load1End'] > QUIET_END))
    r['quiet'] = not r['not_quiet']
    r['kept_in_ITT'] = True
    return r

rounds = {'cand': [], 'base': []}
for arm in ('cand', 'base'):
    for i, label in enumerate(labels[arm], 1):
        rounds[arm].append(read_round(arm, label, i))

METRICS = ['drawCountInWindow', 'draws_rAF_playing_interp', 'draws_rAF_active_interp', 'activePaintRate', 'rafActiveRate',
           'rafPlayingFrames', 'p50', 'p90', 'p99', 'max', 'mean', 'trueDrawMsPerDraw', 'legacyRenderMsPerDraw',
           'minimapMsPerDraw', 'windowMs', 'tintMs', 'load1Start', 'load1End']

def stats(rows):
    o = {'n': len(rows), 'labels': [r['label'] for r in rows]}
    for m in METRICS:
        vals = [r.get(m) for r in rows if isinstance(r.get(m), (int, float))]
        if vals:
            o[m] = {'median': rnd(med(vals), 4), 'min': rnd(min(vals), 4), 'max': rnd(max(vals), 4),
                    'values_in_label_order': [r.get(m) for r in rows]}
    o['total_consoleErrors'] = sum((r.get('consoleErrors') or 0) for r in rows)
    o['fatal_count'] = sum(1 for r in rows if r.get('fatal'))
    o['missing_count'] = sum(1 for r in rows if r.get('missing'))
    o['shot_sha_values'] = sorted(set((r.get('shot') or {}).get('sha256') for r in rows if not r.get('missing')))
    o['inputs_ok_count'] = sum(1 for r in rows if r.get('inputs_ok'))
    o['quiet_count'] = sum(1 for r in rows if r.get('quiet'))
    o['not_quiet_labels'] = [r['label'] for r in rows if not r.get('quiet')]
    return o

def eval_criteria(rows, n_expected, arm):
    """C1..C9 gates + C10 informational, evaluated on the given rows for one arm."""
    s = stats(rows)
    ev = []
    c1 = bool(s['n'] == n_expected and s['missing_count'] == 0 and s['total_consoleErrors'] == 0 and s['fatal_count'] == 0)
    ev.append({'id': 'C1', 'rule': '%d/%d rounds present, consoleErrors empty, fatal null' % (n_expected, n_expected),
               'actual': 'n=%d missing=%d consoleErrors=%d fatal=%d' % (s['n'], s['missing_count'], s['total_consoleErrors'], s['fatal_count']),
               'pass': c1})
    shas = s['shot_sha_values']
    file_ok = bool(rows) and all((not r.get('missing')) and r.get('shot') and r['shot'].get('sha256') and r.get('shot_sha256_equals_disk')
                                 and r['shot'].get('width') == 1920 and r['shot'].get('height') == 1080 and (r['shot'].get('bytes') or 0) > 0 for r in rows)
    c2 = bool(s['n'] == n_expected and len(shas) == 1 and shas[0] and file_ok)
    ev.append({'id': 'C2', 'rule': '%d/%d shot PNG 1920x1080 non-empty and on-disk sha matches JSON; one unique sha across all %d' % (n_expected, n_expected, n_expected),
               'actual': '%d unique sha: %s; file_ok=%s' % (len(shas), shas, file_ok), 'pass': c2})
    ev.append({'id': 'C3', 'rule': '%d/%d inputs: app %s…, query "", frame 1200, playMs 6000, disableGpu true' % (n_expected, n_expected, APP_SHA[arm][:8]),
               'actual': '%d/%d' % (s['inputs_ok_count'], s['n']), 'pass': s['inputs_ok_count'] == n_expected})
    pp = s.get('draws_rAF_playing_interp', {}).get('median')
    ev.append({'id': 'C4', 'rule': 'median playingDraws >= 65', 'actual': pp, 'pass': pp is not None and pp >= 65})
    p50 = s.get('p50', {}).get('median'); ev.append({'id': 'C5', 'rule': 'median raf p50 <= 83.5 ms', 'actual': p50, 'pass': p50 is not None and p50 <= 83.5})
    p90 = s.get('p90', {}).get('median'); ev.append({'id': 'C6', 'rule': 'median raf p90 <= 100.2 ms', 'actual': p90, 'pass': p90 is not None and p90 <= 100.2})
    ap = s.get('activePaintRate', {}).get('median'); ev.append({'id': 'C7', 'rule': 'median activePaintRate >= 0.999', 'actual': ap, 'pass': ap is not None and ap >= 0.999})
    ra = s.get('rafActiveRate', {}).get('median'); ev.append({'id': 'C8', 'rule': 'median rafActiveRate >= 0.98', 'actual': ra, 'pass': ra is not None and ra >= 0.98})
    td = s.get('trueDrawMsPerDraw', {}).get('median')
    ev.append({'id': 'C9', 'rule': 'median trueDraw within [10.27, 11.35] ms (R10 10.81 ±5%; >11.35 = perf regression)', 'actual': td,
               'pass': td is not None and 10.27 <= td <= 11.35})
    c10 = bool(c2 and any(r.get('shot_equals_r14_default_golden') for r in rows) is False)
    ev.append({'id': 'C10', 'rule': '(informational, not a gate) shot differs from R14 HUD-NEXT baseline golden 047d6317…',
               'actual': 'equals_r14_default_golden=%s' % any(r.get('shot_equals_r14_default_golden') for r in rows), 'pass': c10, 'informational': True})
    return ev, s

def verdict_of(evs):
    g = [e for e in evs if not e.get('informational')]
    failed = [e['id'] for e in g if not e['pass']]
    return ('MET all %d/%d gates' % (sum(1 for e in g if e['pass']), len(g))) if not failed else ('FAILED: ' + ', '.join(failed))

# magnitude outliers relative to the arm's all-N medians (recorded only, never dropped)
all_s = {}
outliers = []
for arm in ('cand', 'base'):
    all_s[arm] = stats(rounds[arm])
    md = all_s[arm].get('draws_rAF_playing_interp', {}).get('median')
    mt = all_s[arm].get('trueDrawMsPerDraw', {}).get('median')
    for r in rounds[arm]:
        if r.get('missing'): continue
        rel_d = (r['draws_rAF_playing_interp'] - md) / md * 100 if md else None
        rel_t = (r['trueDrawMsPerDraw'] - mt) / mt * 100 if mt else None
        mag = bool((rel_d is not None and abs(rel_d) > 10) or (rel_t is not None and abs(rel_t) > 20))
        r['outlier_by_magnitude'] = mag
        r['rel_playingDraws_vs_arm_median_pct'] = rnd(rel_d, 2)
        r['rel_trueDraw_vs_arm_median_pct'] = rnd(rel_t, 2)
        outliers.append({'arm': arm, 'label': r['label'], 'is_outlier_by_magnitude': mag,
                         'playingDraws_rel_pct': rnd(rel_d, 2), 'trueDraw_rel_pct': rnd(rel_t, 2), 'kept_in_ITT': True})

ev_cand, _ = eval_criteria(rounds['cand'], N, 'cand')
ev_base, _ = eval_criteria(rounds['base'], N, 'base')
cand_gates = [e for e in ev_cand if not e.get('informational')]
cand_all_gates_pass = all(e['pass'] for e in cand_gates)
cand_quiet_count = sum(1 for r in rounds['cand'] if r.get('quiet') and not r.get('missing'))
cand_all_quiet = cand_quiet_count == N
cand_gate_ok_count = sum(1 for r in rounds['cand'] if r.get('gate_ok'))
cand_timeout_count = sum(1 for r in rounds['cand'] if r.get('gate_timeout'))
base_quiet_count = sum(1 for r in rounds['base'] if r.get('quiet') and not r.get('missing'))
base_all_quiet = base_quiet_count == N

# pre-registered verdict
if not cand_all_gates_pass:
    verdict = 'FAIL'
    promote = False
    verdict_text = 'FAIL — candidate ITT N=%d gate failed (%s) → do NOT promote; default remains c6b32502…' % (N, verdict_of(ev_cand))
elif not cand_all_quiet:
    verdict = 'INCONCLUSIVE'
    promote = False
    verdict_text = ('INCONCLUSIVE — candidate C1..C9 passed on ITT N=%d but only %d/%d candidate rounds are quiet '
                    '(gate_ok, load1Start <= %.2f and load1End <= %.2f), so the pre-registered clean-low-load condition is not met → do NOT promote on this evidence' % (N, cand_quiet_count, N, QUIET_START, QUIET_END))
else:
    verdict = 'PROMOTE'
    promote = True
    verdict_text = 'PROMOTE — candidate C1..C9 all passed on ITT N=%d and all %d candidate rounds quiet (gate_ok, load1Start <= %.2f, load1End <= %.2f) → recommend PROMOTE' % (N, N, QUIET_START, QUIET_END)

# quiet-subset diagnostics per arm (never replace ITT)
diag = {}
for arm in ('cand', 'base'):
    qr = [r for r in rounds[arm] if r.get('quiet') and not r.get('missing')]
    diag[arm] = {'quiet_n': len(qr), 'quiet_labels': [r['label'] for r in qr], 'quiet_stats': stats(qr) if qr else None}
    if qr:
        diag[arm]['quiet_criteria'] = eval_criteria(qr, len(qr), arm)[0]

# paired contrast (diagnostic): cand - base per block, trueDraw and playingDraws
paired = []
for i in range(N):
    c = rounds['cand'][i]; b = rounds['base'][i]
    if c.get('missing') or b.get('missing'): continue
    paired.append({'block': i + 1, 'cand_label': c['label'], 'base_label': b['label'],
                   'cand_trueDraw': c['trueDrawMsPerDraw'], 'base_trueDraw': b['trueDrawMsPerDraw'],
                   'delta_trueDraw_cand_minus_base': rnd(c['trueDrawMsPerDraw'] - b['trueDrawMsPerDraw'], 4) if isinstance(c.get('trueDrawMsPerDraw'), (int, float)) and isinstance(b.get('trueDrawMsPerDraw'), (int, float)) else None,
                   'cand_playingDraws': c['draws_rAF_playing_interp'], 'base_playingDraws': b['draws_rAF_playing_interp'],
                   'delta_playingDraws_cand_minus_base': (c['draws_rAF_playing_interp'] - b['draws_rAF_playing_interp']) if isinstance(c.get('draws_rAF_playing_interp'), (int, float)) and isinstance(b.get('draws_rAF_playing_interp'), (int, float)) else None})
paired_summary = {
    'n_blocks': len(paired),
    'median_delta_trueDraw_cand_minus_base_ms': rnd(med([p['delta_trueDraw_cand_minus_base'] for p in paired]), 4),
    'median_delta_playingDraws_cand_minus_base': rnd(med([p['delta_playingDraws_cand_minus_base'] for p in paired]), 4),
    'note': 'diagnostic only; does not enter the pre-registered gate',
}

out = {
    'schema': 'aoe-w5-r16b-oogperf-analysis/1',
    'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    'prereg_file': str(PREREG), 'prereg_sha256': sha(PREREG),
    'candidate_app_sha256': APP_SHA['cand'], 'baseline_app_sha256': APP_SHA['base'],
    'r14_default_golden_047d6317': R14_DEFAULT_GOLDEN,
    'design': {'N': N, 'quiet_threshold_load1_start': QUIET_START, 'quiet_threshold_load1_end': QUIET_END, 'load_gate_threshold_load1': GATE,
               'labels_candidate': labels['cand'], 'labels_baseline': labels['base']},
    'rounds_cand_ITT': rounds['cand'], 'rounds_base_ITT': rounds['base'],
    'cand_all_n_ITT': all_s['cand'], 'base_all_n_ITT': all_s['base'],
    'cand_quiet_count': cand_quiet_count, 'cand_all_quiet': cand_all_quiet,
    'cand_gate_ok_count': cand_gate_ok_count, 'cand_gate_timeout_count': cand_timeout_count,
    'base_quiet_count': base_quiet_count, 'base_all_quiet': base_all_quiet,
    'outliers': outliers,
    'prereg_criteria_eval_candidate_ITT': ev_cand,
    'cand_criteria_passed_ITT': sum(1 for e in cand_gates if e['pass']), 'cand_criteria_total_gates': len(cand_gates),
    'cand_itt_all_gates_pass': cand_all_gates_pass,
    'cand_itt_verdict': verdict_of(ev_cand),
    'prereg_criteria_eval_baseline_ITT_diagnostic': ev_base,
    'baseline_itt_verdict': verdict_of(ev_base),
    'quiet_subset_diagnostic': diag,
    'paired_contrast_diagnostic': paired_summary, 'paired_blocks': paired,
    'verdict': verdict, 'promote_recommended': promote, 'verdict_text': verdict_text,
    'verdict_rule': prereg['verdict_rule'],
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')

print('N=%d QUIET start<=%.2f end<=%.2f GATE<=%.2f' % (N, QUIET_START, QUIET_END, GATE))
for arm in ('cand', 'base'):
    print('== %s (ITT N=%d, quiet %d/%d, gate_ok %d/%d)' % (arm, len(rounds[arm]), sum(1 for r in rounds[arm] if r.get('quiet')), N,
          sum(1 for r in rounds[arm] if r.get('gate_ok')), N))
    for r in rounds[arm]:
        if r.get('missing'):
            print('  %-16s MISSING' % r['label']); continue
        print('  %-16s plays %2s dcw %2s p50 %s p90 %s active %s raf %s true %6s load %s->%s quiet=%s gate_ok=%s outlier=%s shot %s err %s' % (
            r['label'], r['draws_rAF_playing_interp'], r['drawCountInWindow'], r['p50'], r['p90'], r['activePaintRate'], r['rafActiveRate'],
            r['trueDrawMsPerDraw'], r['load1Start'], r['load1End'], r.get('quiet'), r.get('gate_ok'), r.get('outlier_by_magnitude'),
            (r.get('shot') or {}).get('sha256', '')[:12], r.get('consoleErrors')))
    s = all_s[arm]
    print('  median:', {k: s.get(k, {}).get('median') for k in ['draws_rAF_playing_interp', 'drawCountInWindow', 'p50', 'p90', 'activePaintRate', 'rafActiveRate', 'trueDrawMsPerDraw', 'windowMs', 'tintMs']})
print('CANDIDATE CRITERIA (ITT N=%d)' % N)
for e in ev_cand:
    print(' ', 'PASS' if e['pass'] else 'FAIL', e['id'], 'actual=', e['actual'], '(informational)' if e.get('informational') else '')
print('CAND ITT VERDICT:', out['cand_itt_verdict'])
print('BASELINE CRITERIA (ITT N=%d, diagnostic)' % N)
for e in ev_base:
    print(' ', 'PASS' if e['pass'] else 'FAIL', e['id'], 'actual=', e['actual'], '(informational)' if e.get('informational') else '')
print('BASE ITT VERDICT:', out['baseline_itt_verdict'])
print('PAIRED (diagnostic):', paired_summary)
print('VERDICT:', verdict)
print(verdict_text)
