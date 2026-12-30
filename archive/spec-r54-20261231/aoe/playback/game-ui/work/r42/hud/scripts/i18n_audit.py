#!/usr/bin/env python3
"""R42-HUD: 把 ui/evidence/i18n-keys.json 的 40 Help + 33 IDS 原文，逐条装到当前界面
（public/index.html、public/app.js、public/audio-voice.js）里查找，产出核对表。
口径：某条 zh 文本在任一文件出现一次即记「在界面中可见」；否则记「缺」。
只读 public。"""
import json, os, sys, re
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
P = os.path.join(BASE, 'game-ui', 'public')
src = {f: open(os.path.join(P, f), encoding='utf-8').read() for f in ('index.html', 'app.js', 'audio-voice.js')}
keys = json.load(open(os.path.join(BASE, 'ui', 'evidence', 'i18n-keys.json'), encoding='utf-8'))
def find(zh):
    if not zh: return None
    return [f for f, s in src.items() if zh in s]
out = {'help': [], 'ids': []}
for sec in ('help', 'ids'):
    for e in keys[sec]:
        zh = e.get('zh')
        hits = find(zh)
        out[sec].append({'id': e.get('id'), 'key': e.get('key'), 'zh': zh,
                         'usedBy': e.get('usedBy'), 'found': bool(hits), 'files': hits or []})
res = {}
for sec in ('help', 'ids'):
    tot = len(out[sec]); found = sum(1 for x in out[sec] if x['found'])
    res[sec] = {'total': tot, 'found': found, 'missing': [x for x in out[sec] if not x['found']]}
res['total'] = {'total': len(out['help']) + len(out['ids']),
                'found': sum(r['found'] for r in res['help']['missing'] + [] ) if False else None}
tot = sum(len(out[s]) for s in ('help','ids')); fnd = sum(x['found'] for s in ('help','ids') for x in out[s])
res['total'] = {'total': tot, 'found': fnd, 'missingCount': tot - fnd}
outdir = os.path.join(BASE, 'game-ui', 'work', 'r42', 'hud', 'results')
os.makedirs(outdir, exist_ok=True)
json.dump({'summary': {s: {'total': res[s]['total'], 'found': res[s]['found'], 'missing': len(res[s]['missing'])} for s in ('help','ids')},
           'total': res['total'], 'rows': out}, open(os.path.join(outdir, 'i18n-audit.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(res['total'], ensure_ascii=False))
for sec in ('help', 'ids'):
    print('--', sec, res[sec]['total'], 'found', res[sec]['found'], 'missing', len(res[sec]['missing']))
    for m in res[sec]['missing']:
        print('  MISS', m['id'], m['key'], '|', (m['zh'] or '').replace('\n',' / ')[:70], '|', ';'.join(m['usedBy'] or [])[:90])
