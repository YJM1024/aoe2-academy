#!/usr/bin/env python3
# Reverse FNV-1 names for all bank event ids from strings found in the game executable,
# plus generated candidate lists (sounds.json names, taunts).
import re, json, sys
WS="/Users/yangjunmin/dsh-workspaces/aoe"
BIN=WS+"/../../Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
def fnv1(s):
    h=2166136261
    for c in s.lower().encode():
        h=(h*16777619)&0xffffffff; h^=c
    return h
inv=json.load(open('results/hirc-inventory.json'))
ev_ids=set()
for b,v in inv.items(): ev_ids |= set(map(int,v['eventIds']))
print('event ids', len(ev_ids))
data=open(BIN,'rb').read()
cands=set()
for m in re.finditer(rb'[A-Za-z_][A-Za-z0-9_]{2,48}', data):
    cands.add(m.group().decode('latin1'))
# generated
for i in range(0,106):
    for p in ('Play_Taunt_%02d','Play_Taunt_%d'):
        cands.add(p % i)
sj=json.load(open('/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/resources/_common/dat/sounds.json'))
for r in sj['sound_list']: cands.add(r['name'])
ca=json.load(open(WS+'/playback/engine-spec/sound/data/ca-akevents.json'))
for e in ca['events']: cands.add(e['name'])
hits={}
byc={}
for c in cands:
    h=fnv1(c)
    if h in ev_ids:
        hits[h]=c
print('hits', len(hits), 'cands', len(cands))
# report by prefix/case
import collections
print(collections.Counter(re.sub(r'[^A-Za-z_].*$','',v) for v in hits.values()).most_common(20))
print(sorted(hits.values())[:80])
json.dump({str(k):v for k,v in sorted(hits.items())}, open('results/event-name-hits.json','w'), indent=0)
