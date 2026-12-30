#!/usr/bin/env python3
"""W5-R21 partial full-tour rollup from the resumable journal (stdlib only).

The 9487-frame sequential traversal was stopped at Lead's decision (2026-12-22T23:40:51Z)
after production was already rolled back to stock c6, so it is explicitly PARTIAL: the
journal is the authoritative per-frame record, full-tour.json was never finalized.
"""
import json, os, datetime, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
J = os.path.join(RES, 'journal')
EXPECTED = 9487


def pct(vals, p):
    if not vals:
        return None
    s = sorted(vals)
    k = (len(s) - 1) * p
    f = int(k); c = min(f + 1, len(s) - 1)
    return round(s[f] + (s[c] - s[f]) * (k - f), 2)


recs = []
with open(os.path.join(J, 'frames.jsonl')) as f:
    for line in f:
        line = line.strip()
        if line:
            recs.append(json.loads(line))
idx = [r['i'] for r in recs]
covered = len(recs)
first_i, last_i = (idx[0], idx[-1]) if idx else (None, None)
contig = idx == list(range(first_i, first_i + len(idx))) if idx else False
missing = sorted(set(range(EXPECTED)) - set(idx))
bad = [r['i'] for r in recs if not r.get('ok')]
ms = [r['ms'] for r in recs]
fetch = [r.get('fetch', 0) for r in recs]

# per-segment stats from the journal records themselves
segs = []
for s in sorted(set(r.get('seg') for r in recs), key=lambda x: (x is None, x)):
    rs = [r for r in recs if r.get('seg') == s]
    ms_s = [r['ms'] for r in rs]; fe_s = [r.get('fetch', 0) for r in rs]
    segs.append({'seg': s, 'records': len(rs), 'firstIndex': rs[0]['i'], 'lastIndex': rs[-1]['i'],
                 'firstTs': rs[0]['ts'], 'lastTs': rs[-1]['ts'],
                 'ok': sum(1 for r in rs if r.get('ok')), 'bad': sum(1 for r in rs if not r.get('ok')),
                 'msAvg': round(statistics.mean(ms_s), 1), 'msMedian': round(statistics.median(ms_s), 1),
                 'msP90': pct(ms_s, 0.9), 'msMax': max(ms_s), 'fetchAvg': round(statistics.mean(fe_s), 1)})

seg_log = []
try:
    for line in open(os.path.join(J, 'segments.jsonl')):
        line = line.strip()
        if line:
            e = json.loads(line)
            seg_log.append({k: e.get(k) for k in ('seg', 'phase', 'startIndex', 'startedAt', 'at', 'endIndex', 'attempted', 'limit', 'covered') if k in e})
except FileNotFoundError:
    pass

started = [e for e in seg_log if e.get('phase') == 'started']
for e in started:
    end_ev = [x for x in seg_log if x.get('seg') == e.get('seg') and x.get('phase') in ('ended', 'complete', 'finalized')]
    e['hasEndEvent'] = bool(end_ev)

attempts = []
try:
    for line in open(os.path.join(ROOT, 'logs', 'tour-node.log')):
        if 'invoking node segment' in line or 'node exited rc=' in line or 'SEGMENT' in line and 'START' in line:
            attempts.append(line.strip()[:200])
except FileNotFoundError:
    pass

max_ms_frame = recs[max(range(len(recs)), key=lambda k: recs[k]['ms'])]['i'] if recs else None
max_fetch_frame = recs[max(range(len(recs)), key=lambda k: recs[k].get('fetch', 0))]['i'] if recs else None

out = {
    'schema': 'aoe-w5-r21-partial-tour/1',
    'generatedAt': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    'status': 'PARTIAL',
    'statusNote': ('9487-frame sequential traversal NOT completed: stopped at Lead decision 2026-12-22T23:40:51Z after production '
                   'was rolled back to stock c6; it is supplementary archiving for the frozen 85d7aa84 opt2 snapshot only. '
                   'full-tour.json / full-tour-perframe.json / final-state.json were NOT produced (finalize-only checks did not run). '
                   'Per-frame ms/fetch are transport-dominated and MUST NOT be used as performance evidence.'),
    'expectedFrames': EXPECTED, 'covered': covered, 'coveragePct': round(100.0 * covered / EXPECTED, 2),
    'firstIndex': first_i, 'lastIndex': last_i, 'contiguousFromZero': contig == True,
    'missingCount': len(missing), 'firstMissingIndex': (missing[0] if missing else None), 'badCount': len(bad), 'badIndices': bad[:50],
    'perFrameMs': {'avg': round(statistics.mean(ms), 1), 'median': round(statistics.median(ms), 1), 'p90': pct(ms, 0.9), 'p95': pct(ms, 0.95), 'p99': pct(ms, 0.99), 'max': max(ms), 'maxFrame': max_ms_frame},
    'fetchMs': {'avg': round(statistics.mean(fetch), 1), 'median': round(statistics.median(fetch), 1), 'p90': pct(fetch, 0.9), 'max': max(fetch), 'maxFrame': max_fetch_frame},
    'firstRecordTs': recs[0]['ts'] if recs else None, 'lastRecordTs': recs[-1]['ts'] if recs else None,
    'calendarElapsedSec': round((datetime.datetime.fromisoformat(recs[-1]['ts'].replace('Z', '+00:00')) - datetime.datetime.fromisoformat(recs[0]['ts'].replace('Z', '+00:00'))).total_seconds(), 1) if recs else None,
    'perSegment': segs,
    'journalSegmentsStarted': started,
    'wrapperInvocationLog': attempts[-12:],
    'transport': {
        'mode': 'loopback-gzip-static-proxy + /api/frame frame-cache (gzip snapshot of pure api.seekFrame(i) responses)',
        'frameCache': {'entries': 9487, 'dir': 'results/frames-cache', 'index': 'results/frames-cache/index.json',
                       'appSha256AtCapture': '85d7aa842841e0106cff9e216fcf30910d533312155aa36afe1463d24b56b97e',
                       'note': 'captured 23:03:09Z–23:23:26Z from a fresh private read-only server.mjs --port 0 (conc 32); rows>0 and rawSha256 recorded per frame in manifest.jsonl'},
        'repairNote': ('first two traversal attempts (seg2 from index 3, plus start of seg3) used a transport build whose gzip test regex was '
                       'double-escaped and never matched, so frame-cache answers were served gunzipped raw (slow single-write path, ~1.7s/frame). '
                       'At 23:36Z transport.mjs was fixed to /\\bgzip\\b/ and to stream the cache bytes in 8KB chunks with event-loop yields '
                       '(same bytes, same content-length/headers, write granularity only). After that per-frame ms dropped to ~330ms (fetch ~240ms). '
                       'No frame data changed; journal records are identical in shape.'),
        'history': 'logs/tour-node.log, logs/frames-cache.log, scripts/transport.mjs',
    },
    'resume': {'firstMissingIndex': (missing[0] if missing else None), 'mechanism': 'journal-based resume: rerun scripts/run_tour_loop.sh; it restarts at the first index without a frames.jsonl record (fresh page/server); --fresh would archive and restart from 0'},
    'checksExecuted': ['per-frame observation: frame/dataFrame===i, rows>0, drawDelta, no page errors; all recorded ok in frames.jsonl'],
    'checksNotRun': ['finalize-only: full coverage 9487/9487', 'end-prompt final-state replay in a fresh page', 'post-run liveness/lock checks', 'final 8-check full-tour.json verdict'],
    'journalFiles': {f: {'bytes': os.path.getsize(os.path.join(J, f))} for f in sorted(os.listdir(J))},
    'evidence': 'results/partial-tour-summary.json (this file); per-frame rows in results/journal/frames.jsonl',
    'leadDecision': 'Lead message 2026-12-22T23:40:51Z: stop after this segment at a natural boundary; do not start a new long traversal; mark full tour PARTIAL; finalize report.',
}
json.dump(out, open(os.path.join(RES, 'partial-tour-summary.json'), 'w'), ensure_ascii=False, indent=1)
print('wrote results/partial-tour-summary.json:', {k: out[k] for k in ('status', 'covered', 'coveragePct', 'lastIndex', 'badCount', 'missingCount', 'firstMissingIndex')})
print('perFrameMs', out['perFrameMs'], 'fetchMs', out['fetchMs'])
print('perSegment', [(s['seg'], s['records'], s['firstIndex'], s['lastIndex'], s['msAvg'], s['fetchAvg']) for s in segs])
