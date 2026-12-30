#!/usr/bin/env python3
"""R48-audio-next: extract the auxiliary-send path (objects -> aux bus 4238406678 -> RoomVerb 48620415)
from the decompressed Base soundbank XML (wwiser output, /tmp/r42-sfx/banks.xml) and the init bank XML.
Writes results/aux-sends.json. Read-only on inputs."""
import re, json, sys, os
BIG = sys.argv[1] if len(sys.argv) > 1 else '/tmp/r42-sfx/banks.xml'
INIT = sys.argv[2] if len(sys.argv) > 2 else '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/bgm-mix/banks/x_50c63a23/banks.xml'
AUX = '4238406678'
out = {}
d = open(BIG, encoding='utf-8', errors='replace').read()
# split top-level HIRC objects by '<object name="CAk...' markers is unreliable for containment; instead
# for each auxID reference walk backwards to the nearest ulID / eHircType pair.
senders = []
for m in re.finditer(r'name="auxID" value="%s"' % AUX, d):
    j = m.start()
    back = d[max(0, j - 9000):j]
    # nearest preceding section header
    hm = list(re.finditer(r'name="eHircType" value="(\d+)" valuefmt="0x[0-9A-F]+ \[([^\]]+)\]"', back))
    if not hm: continue
    ht = hm[-1]
    seg = back[ht.end():]
    uid = re.search(r'name="ulID" value="(\d+)"', seg)
    ob = re.search(r'name="OverrideBusId" value="(\d+)"', seg)
    par = re.search(r'name="DirectParentID" value="(\d+)"', seg)
    # the property block right before PositioningParams
    props = {}
    for pm in re.finditer(r'name="pID" value="(\d+)" valuefmt="0x[0-9A-F]+ \[([^\]]+)\]"/>\s*<field[^>]*name="pValue" value="([-\d.]+)"', back[ht.end():]):
        props[pm.group(2)] = float(pm.group(3))
    senders.append({
        'id': uid.group(1) if uid else None, 'type': ht.group(2).strip(),
        'overrideBus': ob.group(1) if ob else None,
        'directParent': par.group(1) if par else None,
        'props': props,
        'auxSends': re.findall(r'name="auxID" value="(\d+)"', back[ht.end():] + d[j:j+500])[:5],
    })
out['auxBus'] = AUX
out['senderCount'] = len(senders)
out['byType'] = {}
for s in senders:
    out['byType'][s['type']] = out['byType'].get(s['type'], 0) + 1
from collections import Counter
sv = Counter()
for s in senders:
    for k, v in s['props'].items():
        if 'Aux' in k or 'Volume' in k: sv[(k, v)] += 1
out['sendPropsHistogram'] = [[k[0], k[1], c] for k, c in sv.most_common(20)]
out['sendersSample'] = senders[:12]
json.dump(out, open('results/aux-sends.json', 'w'), ensure_ascii=False, indent=1)
print('senders', len(senders), out['byType'])
print(out['sendPropsHistogram'][:10])
