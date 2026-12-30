#!/usr/bin/env python3
"""Map DAT unit rows (wwise selection/train/dying sound ids) to bank voice events and durations."""
import json, collections, re
ROOT="/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r52/audio-mix"
WS="/Users/yangjunmin/dsh-workspaces/aoe"
OUT=ROOT+"/sub/voice/evidence"
ev=json.load(open(OUT+"/voice-events.json"))
byid={x['id']:x for x in ev}
dat=json.load(open(WS+"/playback/audio/evidence/dat-wwise-index.json"))
objs=dat['objects']
rows={}
for k,v in objs.items():
    w=v.get('wwise',{})
    if not w: continue
    for f,e in w.items():
        r=rows.setdefault(f, {}).setdefault(e, {"event_id": e, "n_rows":0, "units":[]})
        r["n_rows"]+=1
        if len(r["units"])<6: r["units"].append(v['raw_name'])
out={}
for f,m in rows.items():
    lst=[]
    for e,r in m.items():
        x=byid.get(e)
        lst.append({"event_id":e,"n_rows":r["n_rows"],"units":r["units"],
                    "bank": x['bank'] if x else None,
                    "name": x['name'] if x else None,
                    "sounds": x['sounds'] if x else None,
                    "sources": x['sources'] if x else None,
                    "variants_containers": (x['containers'] if x else None),
                    "dur_min": x['dur_min'] if x else None,"dur_max": x['dur_max'] if x else None,
                    "in_bank": x is not None})
    out[f]=sorted(lst, key=lambda z:-z['n_rows'])
summary={f: {"distinct_events": len(m), "matched_in_bank": sum(1 for z in out[f] if z['in_bank']),
             "rows": sum(z['n_rows'] for z in out[f]),
             "missing": [z['event_id'] for z in out[f] if not z['in_bank']]}
         for f,m in rows.items()}
json.dump({"fields": out, "summary": summary}, open(OUT+"/unit-voice-map.json","w"), indent=1)
print(json.dumps(summary, indent=1)[:1500])
print("fields", list(out))
