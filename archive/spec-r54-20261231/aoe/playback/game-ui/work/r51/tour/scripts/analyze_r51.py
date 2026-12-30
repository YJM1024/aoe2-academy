#!/usr/bin/env python3
"""R51 tour: derive the E1a/E1b/E4 reading from results/full-tour.json + journal (read-only over results).

Writes results/e1a-verdict.json and prints a compact digest. Deterministic; no ledger writes.
"""
import json
import os
import sys

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(W, 'results')
JOURNAL = os.path.join(RES, 'journal')


def main():
    rep = json.load(open(os.path.join(RES, 'full-tour.json')))
    frames = [json.loads(l) for l in open(os.path.join(JOURNAL, 'frames.jsonl')) if l.strip()]
    segs = [json.loads(l) for l in open(os.path.join(JOURNAL, 'segments.jsonl')) if l.strip()]
    frames.sort(key=lambda r: r['i'])
    idx = [r['i'] for r in frames]
    n = len(frames)
    in_order = idx == list(range(9487))
    data_ok = sum(1 for r in frames if r.get('ok') and r.get('frame') == r['i'] and r.get('dataFrame') == r['i'] and r.get('rows', 0) > 0 and r.get('err') is None)
    draw_ok = sum(1 for r in frames if (r.get('drawDelta') or 0) >= 1)
    zero = [r for r in frames if (r.get('drawDelta') or 0) < 1]
    hist = {}
    for r in frames:
        hist[str(r.get('drawDelta'))] = hist.get(str(r.get('drawDelta')), 0) + 1
    ms = sorted(r['ms'] for r in frames if isinstance(r.get('ms'), (int, float)))
    def pct(p):
        return ms[min(len(ms) - 1, int(p * (len(ms) - 1)))] if ms else None
    completed_segs = [s for s in segs if s.get('phase') == 'ended' and s.get('kind') == 'traverse']
    failed_segs = [s for s in segs if s.get('phase') == 'failed']
    uncovered = sorted(set(range(9487)) - set(idx))
    gate = in_order and n == 9487 and data_ok == 9487 and draw_ok == 9487 and len(zero) == 0
    e1a = {
        'leaf': 'E1a',
        'target': {'app_js_sha256': rep['target']['sha256'], 'app_js_bytes': rep['target']['bytes']},
        'threshold': '9,487 帧逐个顺序 seek：每帧 dataOk、frame/dataFrame 一致、drawDelta ≥ 1、0 failed / 0 gaps',
        'state': 'PASS' if gate else 'FAIL',
        'ratio': 1.0 if gate else (draw_ok / 9487.0 if n else 0.0),
        'ratio_rule': 'PASS -> 1.0；FAIL -> drawDelta ≥ 1 的帧数 / 9487（沿用 v2.13 比例口径 9486/9487=0.9998946）',
        'score_raw_at_weight_4': 4.0 * (1.0 if gate else draw_ok / 9487.0),
        'counts': {'requested': 9487, 'attempted': n, 'dataOk': data_ok, 'failed': n - data_ok, 'gaps': 9487 - n,
                   'completedInOrder': in_order, 'drawObservedFrames': draw_ok, 'drawObservedPct': round(100.0 * draw_ok / 9487, 4),
                   'drawZeroFrames': len(zero), 'uncoveredIndexes': uncovered[:20]},
        'drawDeltaHistogram': hist,
        'zeroDrawFrames': zero,
        'seekMs': {'avg': round(sum(ms) / len(ms), 2) if ms else None, 'p50': pct(0.5), 'p90': pct(0.9), 'p95': pct(0.95), 'p99': pct(0.99),
                   'max': ms[-1] if ms else None},
        'maxFrame': rep.get('timing', {}).get('maxFrame'),
        'report_ok': rep.get('ok'),
        'checks': [{'name': c['name'], 'ok': c['ok']} for c in rep.get('checks', [])],
        'traverseSegments': len(completed_segs),
        'failedSegments': [{'seg': s.get('seg'), 'error': (s.get('error') or '')[:200]} for s in failed_segs],
        'exceptionCount': rep.get('exceptionCount'), 'consoleErrorCount': rep.get('consoleErrorCount'),
        'windowErrorCount': len(rep.get('windowErrors', [])), 'unhandledRejectionCount': len(rep.get('unhandledRejections', [])),
        'logEntryCount': rep.get('logEntryCount'), 'networkFailureCount': rep.get('networkFailuresCount'),
        'e1b': {'state': 'NOT_RUN', 'ratio': 0.0, 'reason': '顺序 seek 遍历不产生逐帧像素对照，也不是自然连续播放全片'},
        'e4': {'state': 'NOT_RUN', 'ratio': 0.0, 'reason': '本轮遍历不产生新的像素锚点；E4 只计当前默认上实测的像素锚点'},
    }
    json.dump(e1a, open(os.path.join(RES, 'e1a-verdict.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(e1a, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
