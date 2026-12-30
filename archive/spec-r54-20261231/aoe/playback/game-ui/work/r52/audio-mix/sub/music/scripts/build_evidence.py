"""Assemble evidence/music-flow-static.json from results/ trees + r50 evidence."""
import json, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '..', 'results')
EV = os.path.join(HERE, '..', 'evidence')
os.makedirs(EV, exist_ok=True)

STATE_NAMES = {
 '221232726':'lose','290285391':'lobby','979765101':'win','1048449605':'map',
 '1258712283':'history','1668749452':'no','2201105581':'credits',
 '4212191649':'frontend','2245897240':'0x85ddac18'}

def seg_summary(objs, o):
    """One CAkMusicSegment rendered as a compact dict."""
    d = {'segment': o['id'], 'duration_ms': float(o['duration']), 'props': o['node'].get('props_val', []),
         'tempo': o['node'].get('meter', {}).get('fTempo'),
         'gridPeriod': o['node'].get('meter', {}).get('fGridPeriod'),
         'meterInfo': o['node'].get('bMeterInfoFlag'),
         'markers': len(o.get('markers', [])), 'tracks': []}
    for ch in o['node'].get('children', []):
        tr = objs.get(ch)
        if not tr or tr['name'] != 'CAkMusicTrack': continue
        for s in tr.get('sources', []):
            m = s.get('media') or {}
            it = (tr.get('items') or [{}])[0]
            d['tracks'].append({'track': tr['id'], 'media': m.get('sourceID'),
                'cacheID': m.get('cacheID'), 'inMemBytes': int(m.get('uInMemoryMediaSize', 0)),
                'streamType': s.get('StreamType'), 'plugin': s.get('ulPluginID'),
                'srcDuration_ms': float(it.get('fSrcDuration', 0) or 0),
                'playAt_ms': float(it.get('fPlayAt', 0) or 0),
                'beginTrim_ms': float(it.get('fBeginTrimOffset', 0) or 0),
                'endTrim_ms': float(it.get('fEndTrimOffset', 0) or 0),
                'trackProps': tr.get('node', {}).get('props') or [],
                'lookAhead': tr.get('initial', {}).get('iLookAheadTime')})
    return d

def ramseq(objs, o, depth=0):
    pl = o.get('playlist') or []
    nodes = []
    def rec(item, d):
        n = {'depth': d, 'eRSType': item.get('eRSType'), 'Loop': item.get('Loop'),
             'Weight': item.get('Weight'), 'AvoidRepeat': item.get('AvoidRepeatCount'),
             'usingW': item.get('bIsUsingWeight'), 'shuffle': item.get('bIsShuffle'),
             'LoopMin': item.get('LoopMin'), 'LoopMax': item.get('LoopMax')}
        if item.get('children'):
            n['children'] = [rec(c, d+1) for c in item['children']]
        else:
            sid = item.get('SegmentID'); seg = objs.get(sid)
            n['segment'] = sid
            if seg and seg['name'] == 'CAkMusicSegment':
                n['seg'] = seg_summary(objs, seg)
            else:
                n['seg'] = None
        return n
    for it in pl:
        nodes.append(rec(it, 0))
    return {'ranseq': o['id'], 'initial': o.get('initial'), 'playlist': nodes,
            'rules': o.get('rules')}

out = {'date': '2026-12-29', 'track': 'r52-audio-mix/r52a-music', 'scope': 'music (all rules) static analysis'}
banks = {}
for b in ['Base__61a7d0be','Base__4dd01702','Pompeii__28a8799c']:
    d = json.load(open(os.path.join(R, f'music-tree-{b}.json')))
    objs = {o['id']: o for o in d['objects']}
    from collections import Counter
    cnt = Counter(o['name'] for o in d['objects'])
    entry = {'object_counts': dict(cnt), 'object_total': len(d['objects']), 'media_count': len(d.get('media_index', {})),
             'switch': [], 'dialogue': [], 'ranseq': []}
    for o in d['objects']:
        if o['name'] == 'CAkMusicSwitchCntr':
            entry['switch'].append({
                'id': o['id'], 'args': o.get('arguments'), 'initial': o.get('initial'),
                'node': {k: v for k, v in o.get('node', {}).items() if k != 'children'},
                'children': o.get('node', {}).get('children'),
                'branches': [{'key': k, 'name': STATE_NAMES.get(k, '?'), 'target': v}
                             for q in o.get('decision_tree', [])[1:] for k, v in [(q['key'], q.get('audioNodeId'))]],
                'numRules': o.get('numRules'), 'rules': o.get('rules')})
        elif o['name'] == 'CAkDialogueEvent':
            # count by target type via raw xml would be needed; here just keys
            entry['dialogue'].append({'id': o['id'], 'arguments': o.get('arguments'),
                'initial': o.get('initial'), 'keys': [q['key'] for q in o.get('decision_tree', [])[1:]],
                'targets': [q.get('audioNodeId') for q in o.get('decision_tree', [])[1:]]})
        elif o['name'] == 'CAkMusicRanSeqCntr':
            entry['ranseq'].append(ramseq(objs, o))
    banks[b] = entry
out['banks'] = banks
# sha256 of bank files
bnkdir = os.path.join(HERE, '..', '..', 'banks')
for b, entry in banks.items():
    p = os.path.join(bnkdir, b + '.bnk')
    if os.path.exists(p):
        entry['sha256'] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
# stinger file
sp = os.path.join(R, 'stingers-by-owner.json')
if os.path.exists(sp):
    out['stingers_by_owner'] = json.load(open(sp))
json.dump(out, open(os.path.join(EV, 'music-flow-static.json'), 'w'), ensure_ascii=False, indent=1)
print('written', os.path.join(EV, 'music-flow-static.json'), os.path.getsize(os.path.join(EV, 'music-flow-static.json')))
