#!/usr/bin/env python3
"""Read-only analysis of a diag-replay trace (hat: aoe-w5-r15-tourdiag-replay/1).

Usage: analyze-trace.py <trace.json> [out.json]

Everything is derived from the unmodified app's in-page trace arrays:
  dump.probes       one record per seekFrame() probe (r0/t0/t1/drawDelta/fetch/renderMs/...)
  dump.drawStarts   in-page fillRect hook (start of each draw)
  dump.rendersLog   emitted at the END of each draw: {at, renders, frame, dataFrame, lastRenderMs}
  dump.rafSched / dump.rafFired  rAF scheduling/completion trace
A draw "completes in probe window" iff its rendersLog entry has renders in (r0, r0+drawDelta].
A draw is "data-current" iff at completion frame==i and dataFrame==i.
Staleness is judged at draw START (drawStarts entry just before this rendersLog entry).
All times are ms since page origin (performance.now()-origin).
"""
import json, sys, statistics as st, collections

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
T = json.load(open(src))
D = T['dump']
probes = D['probes']
renders_log = D['rendersLog']
draw_starts = D['drawStarts']
raf_fired = D['rafFired']
# map renders value -> rendersLog entry (renders increments by 1 per completed draw)
rl_by_renders = {e['renders']: e for e in renders_log}
ds_by_rendersBefore = {}
for e in draw_starts:
    ds_by_rendersBefore.setdefault(e['rendersBefore'], []).append(e)

rows = []
for p in probes:
    i = p['i']; r0 = p['r0']; t0 = p['t0']; t1 = p['t1']; dd = p['drawDelta']
    inwin = [rl_by_renders[r] for r in range(r0 + 1, r0 + dd + 1) if r in rl_by_renders]
    good = any(e['frame'] == i and e['dataFrame'] == i for e in inwin)
    last = inwin[-1] if inwin else None
    # staleness: find drawStarts entry with rendersBefore == renders-1 and at <= completion at
    stale = 0
    for e in inwin:
        cands = [s for s in ds_by_rendersBefore.get(e['renders'] - 1, []) if s['at'] <= e['at'] + 0.5]
        s = max(cands, key=lambda x: x['at']) if cands else None
        if s is not None and not (s['frame'] == i and s['dataFrame'] == i):
            stale += 1
        elif s is None and (e['frame'] != i or e['dataFrame'] != i):
            stale += 1
    rows.append({
        'i': i, 't0': round(t0, 1), 't1': round(t1, 1), 'ms': p['ms'], 'fetch': p['fetch'],
        'drawDelta': dd, 'r0': r0, 'renderMs': p.get('renderMs'),
        'frames': [[e['frame'], e['dataFrame']] for e in inwin],
        'good_in_window': good, 'stale_in_window': stale,
        'last_inwin_done_at_from_t0': round(last['at'] - t0, 1) if last else None,
        'read_at_from_t0': round(t1 - t0, 1),
        'margin_read_minus_last_draw': round(t1 - last['at'], 1) if last else None,
        'data_current_done_at_from_t0': (round(min([e['at'] - t0 for e in inwin if e['frame'] == i and e['dataFrame'] == i]), 1) if good else None),
    })

n = len(rows)
dd_dist = dict(sorted(collections.Counter(r['drawDelta'] for r in rows).items()))
ms = [r['ms'] for r in rows]; fetch = [r['fetch'] for r in rows]
fast = [r for r in rows if r['fetch'] <= 20]
slow = [r for r in rows if r['fetch'] > 20]
g = [r for r in rows if r['good_in_window']]
gctt = [r['data_current_done_at_from_t0'] for r in g if r['data_current_done_at_from_t0'] is not None]
marg = [r['margin_read_minus_last_draw'] for r in rows if r['margin_read_minus_last_draw'] is not None]


def sim(cut):
    """Retrospective: what would drawDelta be if the probe had read t1 at t0+cut (same start, faster read)?"""
    zero = [r['i'] for r in rows if r['last_inwin_done_at_from_t0'] is None or r['last_inwin_done_at_from_t0'] > cut]
    nogood = [r['i'] for r in rows if r['data_current_done_at_from_t0'] is None or r['data_current_done_at_from_t0'] > cut]
    return {'cut_ms': cut, 'would_be_zero_drawDelta': len(zero), 'would_have_no_data_current_draw_by_cut': len(nogood),
            'zero_examples': zero[:12], 'nogood_examples': nogood[:12]}


by_i = {r['i']: r for r in rows}
summary = {
    'source': src, 'tag': T.get('tag'), 'startIndex': T.get('startIndex'), 'endIndex': T.get('endIndex'),
    'segWallMs': T.get('segWallMs'), 'n': n, 'drawDelta_dist': dd_dist, 'drawDelta_sum': sum(r['drawDelta'] for r in rows),
    'zero_drawDelta': [r['i'] for r in rows if r['drawDelta'] == 0],
    'ms': {'min': min(ms), 'median': round(st.median(ms), 1), 'max': max(ms), 'sum': round(sum(ms), 1)},
    'fetch_le20_n': len(fast),
    'in_window_draws': sum(r['drawDelta'] for r in rows),
    'probes_with_data_current_draw_in_window': len(g),
    'probes_without_data_current_draw_in_window': n - len(g),
    'probes_with_any_stale_draw_in_window': sum(1 for r in rows if r['stale_in_window'] > 0),
    'stale_draws_in_window_total': sum(r['stale_in_window'] for r in rows),
    'data_current_done_at_from_t0': {'n': len(gctt), 'min': min(gctt), 'median': round(st.median(gctt), 1), 'max': max(gctt)},
    'margin_read_minus_last_draw_ms': {'n': len(marg), 'min': min(marg), 'median': round(st.median(marg), 1), 'max': max(marg)},
    'fast_fetch_le20': {'n': len(fast), 'has_good': sum(1 for r in fast if r['good_in_window']),
                        'has_stale': sum(1 for r in fast if r['stale_in_window'] > 0),
                        'good_done_at_from_t0': sorted(r['data_current_done_at_from_t0'] for r in fast if r['data_current_done_at_from_t0'] is not None),
                        'margins': sorted(r['margin_read_minus_last_draw'] for r in fast if r['margin_read_minus_last_draw'] is not None)},
    'slow_fetch_gt20': {'n': len(slow), 'has_good': sum(1 for r in slow if r['good_in_window']),
                        'has_stale': sum(1 for r in slow if r['stale_in_window'] > 0)},
    'sim_read_cut': [sim(137.9), sim(150.0), sim(175.0)],
    'i9163': by_i.get(9163), 'i9162': by_i.get(9162), 'i9164': by_i.get(9164),
    'trace_errors': D.get('errors'), 'end': D.get('end'), 'initial': T.get('initial'),
    'inputsAtStart_problems': T.get('inputsAtStart', {}).get('problems'), 'inputsAtEnd_problems': T.get('inputsAtEnd', {}).get('problems'),
}
print(json.dumps(summary, ensure_ascii=False, indent=1))
if out:
    open(out, 'w').write(json.dumps(summary, ensure_ascii=False, indent=1) + '\n')
