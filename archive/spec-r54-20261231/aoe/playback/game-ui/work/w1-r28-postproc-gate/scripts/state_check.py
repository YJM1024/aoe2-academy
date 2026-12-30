#!/usr/bin/env python3
"""Compare base vs new capture records: state consistency (playing/frame/dataFrame/speed/preset),
exceptions, consoleErrors, non-canceled network failures. Read-only."""
import json, sys
from pathlib import Path
WORK = Path(__file__).resolve().parent.parent
caps = sys.argv[1:]
out = {}
for c in caps:
    d = json.loads((WORK / c).read_text())
    recs = d['records']
    by = {}
    for r in recs: by.setdefault(r['id'], {})[r['variant']] = r
    keys = ['playing', 'frame', 'dataFrame', 'speed']
    mism = []
    for fid, v in by.items():
        b, n = v.get('base'), v.get('new')
        if not b or not n: mism.append((fid, 'missing')); continue
        for st in ('stateSettled', 'stateBeforeShot'):
            sb, sn = b.get(st) or {}, n.get(st) or {}
            for k in keys:
                if sb.get(k) != sn.get(k): mism.append((fid, st, k, sb.get(k), sn.get(k)))
        if b.get('clockBeforeShot') != n.get('clockBeforeShot'): mism.append((fid, 'clock', b.get('clockBeforeShot'), n.get('clockBeforeShot')))
        if b.get('expect') != n.get('expect'): mism.append((fid, 'expect'))
        if b.get('frame') != n.get('frame'): mism.append((fid, 'frame-spec'))
    net = {k: {'failures': v.get('failureTotal'), 'nonCanceled': len(v.get('nonCanceled') or []), 'canceled': v.get('canceled'),
               'exceptions': len(v.get('exceptions') or []), 'consoleErrors': len(v.get('consoleErrors') or []),
               'httpErrors': [(e.get('status'), e.get('url')) for e in v.get('httpErrors') or []],
               'logErrors': [e.get('text') for e in v.get('logEntries') or []]}
           for k, v in d.get('network', {}).items()}
    out[c] = {'ok': d.get('ok'), 'records': len(recs), 'variants': d.get('variants'), 'query': d.get('query'),
              'hashes': d.get('hashes'), 'stateMismatches': mism, 'network': net,
              'expect_counts': {e: sum(1 for r in recs if r['variant']=='new' and r['expect']==e) for e in ('playing','paused')},
              'playingAfterClick': {fid: (v.get('new', {}).get('stateBeforeShot') or {}).get('playing') for fid, v in sorted(by.items())}}
print(json.dumps(out, ensure_ascii=False, indent=1))
