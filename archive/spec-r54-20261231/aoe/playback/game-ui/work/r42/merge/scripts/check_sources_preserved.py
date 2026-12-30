#!/usr/bin/env python3
# R42-merge integrity check: every added line of each source candidate must be present in merged;
# every removed line must be absent at its hunk location (checked via merged's own diff).
import subprocess, sys, os
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
BASE=os.path.join(ROOT,'tmp/mf/base.js')
MERGED=os.path.join(ROOT,'cand/app.js')
SRC={
 'sprites': os.path.join(ROOT,'../sprites/cand/app.js'),
 'hud': os.path.join(ROOT,'../hud/cand/public/app.js'),
 'terrain': os.path.join(ROOT,'../terrain/cand/app.js'),
 'compose': os.path.join(ROOT,'../compose/cand/app.js'),
}
def diff(a,b):
    r=subprocess.run(['diff','-u',a,b],capture_output=True,text=True)
    return r.stdout.splitlines()
def hunks(lines):
    hs=[]; cur=None
    for l in lines:
        if l.startswith('@@'):
            cur={'old':[], 'new':[], 'ctx':[]}; hs.append(cur)
        elif cur is not None:
            if l.startswith('+') and not l.startswith('+++'): cur['new'].append(l[1:])
            elif l.startswith('-') and not l.startswith('---'): cur['old'].append(l[1:])
            else: cur['ctx'].append(l[1:] if l[:1]==' ' else l)
    return hs
merged_lines=open(MERGED,encoding='utf-8').read().split('\n')
base_lines=open(BASE,encoding='utf-8').read().split('\n')
ok=True
for name,src in SRC.items():
    hs=hunks(diff(BASE,src))
    missing=[]; still_there=[]
    for h in hs:
        for l in h['new']:
            # every added line must appear in merged (multiset check per hunk)
            if merged_lines.count(l) < h['new'].count(l): missing.append(l[:120])
        for l in h['old']:
            # a removed line must not be present in merged with same or higher count than remaining in base outside this hunk
            if l.strip() and merged_lines.count(l) > base_lines.count(l) - h['old'].count(l):
                still_there.append(l[:120])
    print(f'{name}: hunks={len(hs)} added={sum(len(h["new"]) for h in hs)} removed={sum(len(h["old"]) for h in hs)} missing_added={len(missing)} removed_still_present={len(still_there)}')
    for x in missing[:5]: print('  MISSING+', x)
    for x in still_there[:5]: print('  STILL-', x)
    ok = ok and not missing and not still_there
print('RESULT:', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
