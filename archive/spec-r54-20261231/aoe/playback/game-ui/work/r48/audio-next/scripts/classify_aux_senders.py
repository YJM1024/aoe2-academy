#!/usr/bin/env python3
"""R48-audio-next: for the 266 aux-send senders, climb DirectParentID to the nearest ancestor with an
OverrideBusId (or a bus) in the Base soundbank, to see which mix buses carry reverb sends."""
import re, json, sys
BIG = sys.argv[1] if len(sys.argv) > 1 else '/tmp/r42-sfx/banks.xml'
d = open(BIG, encoding='utf-8', errors='replace').read()
# split top-level HIRC objects: lines starting with two tabs then <object name="CAk
starts = [m.start() for m in re.finditer(r'\n\t\t\t<object name="CAk', d)]
obj = {}
for k, a in enumerate(starts):
    b = starts[k+1] if k+1 < len(starts) else len(d)
    blk = d[a:b]
    um = re.search(r'name="ulID" value="(\d+)"', blk)
    if not um: continue
    ob = re.search(r'name="OverrideBusId" value="(\d+)"', blk)
    dp = re.search(r'name="DirectParentID" value="(\d+)"', blk)
    ty = re.search(r'name="eHircType"[^>]*valuefmt="0x[0-9A-F]+ \[([^\]]+)\]"', blk)
    obj[um.group(1)] = {'bus': ob.group(1) if ob else None, 'parent': dp.group(1) if dp else None,
                        'type': ty.group(1).strip() if ty else '?',
                        'aux': re.findall(r'name="auxID" value="(\d+)"', blk),
                        'sendVol': [float(x) for x in re.findall(r'name="UserAuxSendVolume0"[^/]*?\n?[^<]*<[^>]*?value="([-\d.]+)"', blk)] or None}
# simpler send volume extraction: find pID 8 pValue
for uid, o in obj.items():
    pass
senders = json.load(open('results/aux-sends.json'))['sendersSample']
# get full sender id list from previous script by re-scan: walk each object block for auxID 4238406678
A = '4238406678'
all_send = [uid for uid, o in obj.items() if A in o['aux']]
print('objects with aux send', len(all_send))
res = {}
for uid in all_send:
    chain = []
    cur = uid
    seen = set()
    while cur and cur not in seen:
        seen.add(cur)
        o = obj.get(cur)
        if not o: break
        if o['bus'] and o['bus'] != '0': chain.append((cur, o['bus'])); break
        cur = o['parent']
    bus = chain[-1][1] if chain else None
    res.setdefault(bus, []).append(uid)
print('top buses:', {k: len(v) for k, v in res.items()})
json.dump({'senders': all_send, 'topBusHistogram': {str(k): len(v) for k, v in res.items()},
           'topBusSampleIds': {str(k): v[:5] for k, v in res.items()}},
          open('results/aux-sender-topbus.json', 'w'), indent=1)
