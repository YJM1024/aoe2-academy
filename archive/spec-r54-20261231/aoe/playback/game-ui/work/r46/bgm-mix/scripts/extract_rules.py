# Read-only extraction of engine mixing rules from the init bank (0x50c63a23) XML:
#  - bus tree: parent (OverrideBusId), static AkPropValue (pID 4 = BusVolume), RTPC BusVolume curves
#  - bus FX: fxID -> ShareSet ulID, and for Wwise Meter share sets (fxID 8454147) the driven game parameter ID
#  - duck rule: any bus with ulDucks > 0 -> AkDuckInfo list
# Output: results/r46-engine-rules.json
import xml.etree.ElementTree as ET, json
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
P = ROOT + '/playback/game-ui/work/r46/bgm-mix/'
root = ET.parse(P + 'banks/x_50c63a23/banks.xml').getroot()
top = root.find('.//object[@name="BankHeader"]/object[@name="HircSection"]') if root.find('.//object[@name="BankHeader"]/object[@name="HircSection"]') is not None else None
# fall back: iterate direct children lists for CAkBus objects
buses = {}
shares = {}
for obj in root.iter('object'):
    nm = obj.get('name')
    if nm == 'CAkBus':
        def f(name, default=None):
            for x in obj.iter('field'):
                if x.get('name') == name:
                    return x.get('value')
            return default
        uid = f('ulID')
        props = {}
        # only AkPropBundle under BusInitialParams
        bip = obj.find('.//object[@name="BusInitialParams"]')
        if bip is not None:
            for ob in bip.findall('.//object[@name="AkPropBundle"]'):
                pid = None; pv = None
                for x in ob.iter('field'):
                    if x.get('name') == 'pID': pid = x.get('value')
                    if x.get('name') == 'pValue': pv = x.get('value')
                if pid is not None: props[pid] = pv
        curves = []
        for r in obj.iter('object'):
            if r.get('name') == 'RTPC':
                sub = {}
                for x in r.iter('field'):
                    sub[x.get('name')] = x.get('value')
                pts = []
                for g in r.findall(".//object[@name='AkRTPCGraphPoint']"):
                    pts.append([g.find("field[@name='From']").get('value'), g.find("field[@name='To']").get('value'), g.find("field[@name='Interp']").get('value')])
                curves.append({'rtpc': sub.get('RTPCID'), 'param': sub.get('ParamID'), 'scaling': sub.get('eScaling'), 'accum': sub.get('rtpcAccum'), 'points': pts})
        fx = [x.get('value') for x in obj.iter('field') if x.get('name') == 'fxID']
        ducks = []
        for d in obj.iter('object'):
            if d.get('name') == 'AkDuckInfo':
                dm = {x.get('name'): x.get('value') for x in d.iter('field')}
                ducks.append({'bus': dm.get('BusID'), 'duckVolume': dm.get('DuckVolume'), 'fadeOutMs': dm.get('FadeOutTime'), 'fadeInMs': dm.get('FadeInTime'), 'fadeCurve': dm.get('eFadeCurve'), 'targetProp': dm.get('TargetProp')})
        buses[uid] = {'parent': f('OverrideBusId'), 'staticVolume_dB': props.get('0'), 'staticProps': props, 'fxIds': fx, 'curves': curves, 'ducks': ducks}
    elif nm in ('CAkFxShareSet', 'CAkFxCustom'):
        uid = None; fxid = None; meter_param = None; bal = {}
        for x in obj.iter('field'):
            if x.get('name') == 'ulID' and uid is None: uid = x.get('value')
            if x.get('name') == 'fxID' and fxid is None: fxid = x.get('value')
            if x.get('name') == 'BallisticParams.uGameParamID': meter_param = x.get('value')
            if x.get('name', '').startswith('BallisticParams.'): bal[x.get('name').split('.')[1]] = x.get('value')
        if uid: shares[uid] = {'fxID': fxid, 'meterGameParam': meter_param, 'ballistic': bal}
# link fx ids to share sets
for uid, b in buses.items():
    b['fx'] = [shares.get(i, {'fxID': 'unknown', 'share': i}) for i in b['fxIds']]
out = {'schema': 'r46-engine-rules/1', 'source': 'banks/x_50c63a23/banks.xml (init bank 0x50c63a23)', 'buses': buses, 'fxShareSets': shares}
json.dump(out, open(P + 'results/r46-engine-rules.json', 'w'), indent=1)
# compact print of the music chain + buses with ducks
print('MUSIC CHAIN:')
for u in ['3991942870', '2222654536', '1053990387', '2940432316', '970569047', '2316204200']:
    b = buses[u]
    print(' ', u, 'parent', b['parent'], 'static', b['staticVolume_dB'], 'curves', [(c['rtpc'], c['points']) for c in b['curves']], 'fx', [f.get('fxID') for f in b['fx']])
print('BUSES WITH DUCK:')
for u, b in buses.items():
    if b['ducks']: print(' ', u, b['ducks'][:5])
print('BUSES WITH METER-DRIVEN CURVES (non music):')
for u, b in buses.items():
    for c in b['curves']:
        if c['rtpc'] in [s.get('meterGameParam') for s in shares.values()]:
            print(' ', u, 'rtpc', c['rtpc'], 'param', c['param'], 'pts', c['points'])
print('n buses', len(buses), 'n shares', len(shares))
