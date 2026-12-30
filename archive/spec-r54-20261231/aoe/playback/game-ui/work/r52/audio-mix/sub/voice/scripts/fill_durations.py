#!/usr/bin/env python3
"""Fill per-event durations from embedded DIDX (one pass per bank) and pck streams."""
import json, sys, os, collections
WS="/Users/yangjunmin/dsh-workspaces/aoe"; ROOT=WS+"/playback/game-ui/work/r52/audio-mix"; OUT=ROOT+"/sub/voice/evidence"
sys.path.insert(0, WS+"/playback/audio/scripts"); import wwise_lib as W
ev=json.load(open(OUT+'/voice-events.json'))
sd=json.load(open(OUT+'/stream-durations-by-id.json'))
root={int(k):v for k,v in sd['root'].items()}; en={int(k):v for k,v in sd['en'].items()}
bybank=collections.defaultdict(set)
for e in ev:
    for s in e.get('source_ids',[]): bybank[e['bank']].add(int(s))
emb={}
for bank, need in bybank.items():
    data=open(ROOT+'/banks/'+bank+'.bnk','rb').read()
    didx={x[0]:(x[1],x[2]) for x in W.didx_entries(data)}
    if not any(s in didx for s in need): continue
    ch=W.bank_chunks(data); db=next(c.body_offset for c in ch if c.tag=='DATA')
    for s in need & set(didx):
        off,ln=didx[s]
        info=W.wem_info(data[db+off:db+off+ln])
        d=W.wem_duration_s(info) if info else None
        if d: emb[(bank,s)]=d
    print(bank,'embedded',sum(1 for s in need if s in didx),'/',len(need),flush=True)
for e in ev:
    ds=[]; m=0
    for s in e.get('source_ids',[]):
        si=int(s); d=emb.get((e['bank'],si))
        if d is None:
            d=(en if e['bank'].startswith('en_') else root).get(si)
        if d: ds.append(d)
        else: m+=1
    e['dur_min']=round(min(ds),4) if ds else None
    e['dur_max']=round(max(ds),4) if ds else None
    e['dur_sum']=round(sum(ds),3) if ds else None
    e['missing']=m
miss=[e for e in ev if e['missing']]
print('events missing duration', len(miss), collections.Counter(e['bank'] for e in miss).most_common(8))
json.dump(ev, open(OUT+'/voice-events.json','w'))
