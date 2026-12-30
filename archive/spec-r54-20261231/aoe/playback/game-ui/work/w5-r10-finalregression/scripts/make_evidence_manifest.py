#!/usr/bin/env python3
"""R10: hash every retained evidence/script/snapshot file (excludes tmp/ chrome profiles and logs' transient files).
Writes results/evidence-manifest.json. Run after all tests/reports generated.
"""
import hashlib, json, datetime
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
REPORT = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/engine-spec/W5-R10-FINAL-REGRESSION-2026-12-22.md')
DIRS = ['results', 'logs', 'shots', 'scripts', 'snapshot']
rows = []
for d in DIRS:
    root = WORK / d
    for p in sorted(root.rglob('*')):
        if not p.is_file():
            continue
        rel = str(p.relative_to(WORK))
        if rel.startswith('logs/perf-clean-r') and not rel.endswith('.log'):
            continue
        rows.append({'path': rel, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
out = {
    'schema': 'aoe-w5-r10-evidence-manifest/1',
    'generated_at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
    'workdir': str(WORK),
    'note': 'all files retained under results/ logs/ shots/ scripts/ snapshot/ (tmp/ Chrome profiles excluded); plus the engine-spec report if present',
    'files': rows,
}
if REPORT.exists():
    out['report'] = {'path': str(REPORT), 'bytes': REPORT.stat().st_size, 'sha256': hashlib.sha256(REPORT.read_bytes()).hexdigest()}
(WORK / 'results/evidence-manifest.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
print('files', len(rows), 'report', out.get('report'))
for r in rows:
    if r['path'].startswith(('results/', 'logs/perf-clean', 'logs/perf-clean-analysis.log', 'logs/live18', 'logs/fulltour')):
        print(r['sha256'][:16], r['bytes'], r['path'])
