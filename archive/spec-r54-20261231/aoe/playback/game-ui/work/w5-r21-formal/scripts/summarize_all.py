#!/usr/bin/env python3
"""W5-R21 formal re-evaluation rollup → results/r21-summary.json (stdlib only)."""
import json, os, datetime, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
GUI = os.path.abspath(os.path.join(ROOT, '..', '..'))


def load(p):
    try:
        return json.load(open(p))
    except Exception:
        return None


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


now = stamp()
out = {'schema': 'aoe-w5-r21-formal-summary/1', 'generatedAt': now, 'treeId': 'tree-6ea798a7a5b603dd', 'owner': 'w5-r21-formal (subagent of lead)'}

# ---- target / hashes ---------------------------------------------------------
app = os.path.join(GUI, 'public', 'app.js')
snap = os.path.join(ROOT, 'snapshot', 'app.js')
srv = os.path.join(GUI, 'server.mjs')
prod_now_sha = sha256(app)
snap_sha = sha256(snap)
out['target'] = {
    'productionApp': app, 'productionAppAtEvalStartSha256': '85d7aa842841e0106cff9e216fcf30910d533312155aa36afe1463d24b56b97e',
    'productionAppAtEvalStartBytes': 253211,
    'productionAppNowSha256': prod_now_sha, 'productionAppNowBytes': os.path.getsize(app),
    'productionNowIsRolledBackStockC6': prod_now_sha == 'c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b',
    'productionRollbackNote': 'Per Lead message 2026-12-22T23:15:18Z (2026-12-23 07:15 Asia/Shanghai): based on w5-r21-formal interim finding that quiet interleaved stock c6 also locks 60fps and R19/R20 stock baselines were load-confounded, Lead rolled production public/app.js back from 85d7aa84 to stock c6b32502 (backup via /tmp cp, node --check + :54420 response verified by Lead). File mtime of public/app.js on disk: 2026-12-22T23:07:08Z. w5-r21-formal did NOT write production; it only continued measuring its own frozen 85 snapshot.',
    'frozenSnapshot': snap, 'frozenSnapshotSha256': snap_sha, 'frozenSnapshotBytes': os.path.getsize(snap),
    'snapshotEqualsProductionNow': snap_sha == prod_now_sha,
    'expectedAppSha256': '85d7aa842841e0106cff9e216fcf30910d533312155aa36afe1463d24b56b97e', 'expectedBytes': 253211,
    'promotedFromStockSha256': 'c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b',
    'serverMjsSha256': sha256(srv),
    'stockAppUsedForInterleavedPerf': os.path.abspath(os.path.join(ROOT, '..', 'w5-r19-fps', 'snapshot', 'app.js')),
    'stockAppSha256': sha256(os.path.abspath(os.path.join(ROOT, '..', 'w5-r19-fps', 'snapshot', 'app.js'))),
    'note': 'production/public data/server were read-only for this evaluation; nothing under playback/game-ui/public, server.mjs or data was modified by w5-r21-formal.',
}

items = {}

# ---- 1) smoke ------------------------------------------------------------------
s = load(os.path.join(RES, 'basic-smoke.json'))
if s:
    ch = s.get('checks', [])
    nf = s.get('networkFailures', [])
    items['smoke'] = {
        'status': 'PASS-26/27 (1 FAIL: harness check counts browser-canceled requests as network failures; no runtime errors)',
        'source': 'results/basic-smoke.json', 'script': 'scripts/r20-smoke.mjs (R20 WebSocket-hang path adapted: stable WS client w/ explicit timeouts + headless assertion)',
        'checks': len(ch), 'pass': sum(1 for c in ch if c.get('ok')), 'fail': [{'name': c.get('name'), 'detail': c.get('detail')} for c in ch if not c.get('ok')],
        'allChecks': [{'name': c.get('name'), 'ok': c.get('ok')} for c in ch],
        'consoleErrors': len(s.get('consoleErrors', [])), 'exceptions': s.get('exceptions'), 'headless': True,
        'networkFailures': {'total': len(nf), 'canceled': sum(1 for x in nf if x.get('canceled')), 'nonCanceled': sum(1 for x in nf if not x.get('canceled'))},
        'httpErrors': s.get('httpErrors'), 'generatedAt': s.get('generatedAt'),
        'browser': s.get('browser'), 'transportMode': (s.get('transport') or {}).get('mode'),
        'verdict': 'FAIL count is from `report.networkFailures.length === 0`; all ' + str(len(nf)) + ' entries have canceled=true (Chrome aborts prefetched sprite atlas / audio during load & drag), 0 console errors, 0 exceptions; only HTTP errors are the known handled 404 for /ui-afri/civ/incas.png (same in R19/R20). Not a product regression; not claimed as 27/27.',
    }

# ---- 2) run29 behavior ---------------------------------------------------------
r = load(os.path.join(RES, 'run29-hud-verify.json'))
if r:
    ch = r.get('checks', [])
    items['run29'] = {
        'status': '46/49 PASS, 3 FAIL — same three pre-existing FAILs as R14 (no new failure)',
        'source': 'results/run29-hud-verify.json', 'script': 'scripts/run29_mac.mjs (adapted R14 run29 semantics: hash-gated snapshot 85d7aa84, headless assertion, longer waits)',
        'checks': len(ch), 'pass': sum(1 for c in ch if c.get('ok')), 'fail': [{'name': c.get('name'), 'detail': c.get('detail')} for c in ch if not c.get('ok')],
        'ok': r.get('ok'), 'headless': r.get('headless'), 'chromeArgs': r.get('chromeArgs'),
        'consoleErrors': len(r.get('consoleErrors') or []), 'fontWaits': r.get('fontWaits'),
        'cleanup': r.get('cleanup'), 'transportMode': (r.get('transport') or {}).get('mode'), 'run': r.get('run'),
        'preExistingFailsFromR14': [
            'hud-extra.json raw team shape: teams 1-4=1 / 5-8=2 vs check expectation',
            'stats tab4 technology: research % unresolved (— for all)',
            't90: playing across A->B world boundary switches to track B by world time (AbortError)',
        ],
        'rc': 1, 'rcMeaning': 'expected non-zero because ok=false from the 3 FAILs; script ran to completion & cleaned up (remainingRun29Chrome=0, serverExited=true).',
    }

# ---- 3) anchors + pixel ---------------------------------------------------------
a = load(os.path.join(RES, 'r21-anchors-full.json'))
pix = load(os.path.join(RES, 'pixel-summary.json'))
if a:
    items['anchors'] = {
        'status': '18/18 anchors OK, 36 screenshots captured (main + selection per anchor)',
        'source': 'results/r21-anchors-full.json', 'select': a.get('select'), 'okCount': a.get('okCount'), 'n': len(a.get('anchors', [])),
        'frames': [x.get('frame') for x in a.get('anchors', [])],
        'appSha256': (a.get('inputs') or {}).get('appSha256'), 'mode': (a.get('inputs') or {}).get('mode'), 'headless': (a.get('inputs') or {}).get('headless'),
        'chromeVersion': a.get('chromeVersion'), 'gpu': (a.get('webgl') or {}).get('unmaskedRenderer'),
        'fontWait': a.get('fontWait'), 'consoleErrors': len(a.get('consoleErrors') or []),
        'startedAt': a.get('generated_at'), 'finishedAt': a.get('finishedAt'), 'wallMin': 19.2,
        'loadavgAtStart': a.get('loadavgAtStart'), 'loadavgAtEnd': a.get('loadavgAtEnd'),
        'transportMode': (a.get('transport') or {}).get('mode'), 'origin': a.get('origin'),
        'screenshotDir': 'shots/anchors-r21-anchors-full',
        'pixelDiff': pix,
    }

# ---- 4) perf ---------------------------------------------------------------------
pf = load(os.path.join(RES, 'perf-r21-summary.json'))
if pf:
    agg = pf.get('aggregate', {})
    pick = {}
    for k in ('raf.n', 'raf.p50', 'raf.p90', 'raf.p99', 'raf.max', 'raf.over50', 'raf.over100', 'drawsInWindow', 'drawsPerSec', 'trueDrawMsPerDraw', 'minimapMsPerDraw', 'rssAfterLoadMB', 'rssPlay10sMB', 'rssPlay20sMB', 'rssAfterPauseMB', 'rssAfterGcMB', 'heapAfterGcMB', 'hostCpuPercentWindow'):
        pick[k] = {v: (agg.get(v, {}).get(k) or {}).get('median') if isinstance(agg.get(v, {}).get(k), dict) else None for v in ('prod85', 'stockc6')}
        pick[k] = {'prod85': (agg.get('prod85', {}).get(k) or {}), 'stockc6': (agg.get('stockc6', {}).get(k) or {})}
    items['perf'] = {
        'status': pf.get('design', {}).get('designNote', 'N=6 paired interleaved headless-GPU 30s steady window per variant'),
        'source': 'results/perf-r21-summary.json', 'design': pf.get('design'), 'completed': pf.get('completed'),
        'medians': {m: {'prod85': pick[m]['prod85'].get('median'), 'stockc6': pick[m]['stockc6'].get('median'),
                        'prod85_range': [pick[m]['prod85'].get('min'), pick[m]['prod85'].get('max')], 'stockc6_range': [pick[m]['stockc6'].get('min'), pick[m]['stockc6'].get('max')]} for m in pick},
        'pairs': pf.get('pairs'), 'references': pf.get('references'), 'runsFile': 'results/r21-prod-i.json / results/r21-stock-i.json (i=1..6)',
        'rawDir': 'results',
    }

# ---- 5) full tour -----------------------------------------------------------------
ft = load(os.path.join(RES, 'full-tour.json'))
fr = os.path.join(RES, 'journal', 'frames.jsonl')
nrec = 0
bad = 0
try:
    for line in open(fr):
        line = line.strip()
        if not line: continue
        try:
            j = json.loads(line); nrec += 1
            if not j.get('ok'): bad += 1
        except Exception:
            bad += 1
except Exception:
    pass
cache = load(os.path.join(RES, 'frames-cache', 'index.json'))
tour = {'framesJournalRecords': nrec, 'badRecords': bad, 'expectedFrames': 9487, 'fullTourReport': 'results/full-tour.json' if ft else None}
if cache:
    tour['frameCache'] = {'entries': cache.get('entries'), 'totals': cache.get('totals'), 'range': cache.get('range'), 'schema': cache.get('schema'), 'appSha256AtCapture': cache.get('appSha256AtCapture'), 'timelineSha256': cache.get('timelineSha256')}
pts = load(os.path.join(RES, 'partial-tour-summary.json'))
if ft:
    tour.update({'ok': ft.get('ok'), 'coverage': ft.get('coverage'), 'timing': ft.get('timing'), 'liveness': ft.get('liveness'), 'checks': ft.get('checks'), 'badCount': len(ft.get('bad') or []), 'finishedAt': ft.get('finalizedAt'), 'resumability': {k: ft.get('resumability', {}).get(k) for k in ('segmentsStarted', 'segmentsCompleted', 'journalRecords', 'uncleanCount', 'duplicateFrameRecords', 'badJournalLines')}})
    tour['status'] = 'FULL 9487-frame traversal complete' if ft.get('ok') else 'tour finished but checks failed — see checks'
elif pts:
    tour.update({'status': 'PARTIAL — %d/9487 frames (%s%%), indices %s–%s, bad %s, gaps %s; NOT a completed full tour; stopped by Lead decision 2026-12-22T23:40:51Z (production already rolled back to c6); full-tour.json never finalized' % (pts.get('covered'), pts.get('coveragePct'), pts.get('firstIndex'), pts.get('lastIndex'), pts.get('badCount'), pts.get('missingCount')),
                 'partial': {k: pts.get(k) for k in ('covered', 'coveragePct', 'firstIndex', 'lastIndex', 'contiguousFromZero', 'missingCount', 'firstMissingIndex', 'badCount', 'perFrameMs', 'fetchMs', 'firstRecordTs', 'lastRecordTs', 'calendarElapsedSec', 'perSegment', 'statusNote', 'checksExecuted', 'checksNotRun', 'resume')},
                 'source': 'results/partial-tour-summary.json', 'perFrameJournal': 'results/journal/frames.jsonl', 'finalized': False})
elif nrec >= 9487:
    tour['status'] = 'all 9487 journal records present; full-tour.json missing (finalize pending)'
elif nrec > 3:
    tour['status'] = 'partial traversal in progress/completed (%d/9487 records); NOT a completed full tour' % nrec
elif nrec == 3:
    tour['status'] = 'only smoke (3/9487 frames: 0..2) covered; full traversal NOT run/finished — no full-tour claim'
else:
    tour['status'] = 'no tour records'
items['fullTour'] = tour

out['items'] = items
out['deviations'] = [
    'All browsers: Chrome --headless=new with in-script headless assertion (never headed/desktop, never touched user Chrome PID 33812); private throw-away profile + private ephemeral server.mjs --port 0 per run; :54420 never touched.',
    'Transport adapters only (no product/data changes): loopback gzip/static proxy; R21 frame-cache (pre-captured gzip /api/frame JSON for pure function i, served from results/frames-cache; diagnostics-only serverMs field varies, not read by app.js) for the full tour; longer ready/font wait budgets because this host loads/decodes ~15x slower than R14 (font decodes 17–44s vs 3.8s; single-write loopback response ~2s). Per-frame tour ms/fetch is transport cost, NOT performance evidence.',
    'Perf: N=6 paired interleaved prod85 vs stock c6 (order alternates AB/BA), 30s steady play @1x with same headless-GPU flags; each pair on fresh Chrome+private upstream. r21-prod-1/r21-stock-1 included --pixels after the measurement; other 10 runs omitted --pixels because the first post-pause full-page GPU screenshot took ~5 extra min on this host — perf flags/window unchanged.',
]
out['inheritableFromEarlierEvidence'] = [
    'R19/R20 code identity: production app.js sha 85d7aa84… bytes 253211; R21 frozen snapshot = 85d7aa84; anchors state hashes identical to R19 opt2-2 (mapHash/miniHash/hudHash/rows/selectedId/rowPicked all 36 parts).',
    'R19 pixel parity conclusion (opt2 vs stock ±1–2 LSB tint rounding; nondeterministic HUD strip) re-confirmed fresh on 18 anchors ×2 shots; r21-prod-1 pixels at 1200/1800 byte-identical to R20 default-clean.',
    'R20 smoke was never passed (WS-layer hang; page checks never ran) — R21 supplies new smoke evidence 26/27 with explicit analysis. R20 24-behavior harness-conditions JSON is superseded by fresh run29 49-check run (46/49, same 3 old FAILs).',
    'NOT inheritable: R19 stock baseline 29.18–41.96fps (loadavg 22–160, no font-wait) as a controlled comparison for R20/R21. Fresh interleaved run: stock c6 also reaches 59.97–60fps with p50 16.7 / p90 16.7 on this host; perf advantage vs c6 in fps is not reproduced; only trueDraw/draw deltas remain (see items.perf). R18/R19 stock draw-time 18–24ms likewise confounded by loadavg/decoding state.',
]
out['notTestedOrLimits'] = [
    'Behavior: only the 49-check run29 list was rerun (not all historical checks across every round).',
    'Perf: single host (M1 Pro), 10 cores, macOS; 60Hz vsync-capped (max interval 16.8ms → headroom not measurable); loadavg during runs documented; N=5 pairs minimum → 6 pairs used.',
    'Full 9487-frame sequential tour: see items.fullTour.status; per-frame ms includes frame-cache transport and is not performance evidence.',
    'R20 opt2 cell/tint cache benefit vs stock could not be isolated as fps gain at 60Hz lock under current quiet-host conditions; trueDraw is sub-2ms for both.',
]
json.dump(out, open(os.path.join(RES, 'r21-summary.json'), 'w'), ensure_ascii=False, indent=1)
print('wrote results/r21-summary.json')
print('items:', {k: v.get('status') for k, v in items.items()})
