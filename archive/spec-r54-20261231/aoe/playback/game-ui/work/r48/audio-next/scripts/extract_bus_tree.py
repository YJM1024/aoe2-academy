import xml.etree.ElementTree as ET, json
P='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/bgm-mix/banks/x_50c63a23/banks.xml'
r=ET.parse(P).getroot()
shares={}
for o in r.iter('object'):
    if o.get('name') in ('CAkFxShareSet','CAkFxCustom'):
        f=o.find("./object[@name='FxBaseInitialValues']")
        fid=o.find("field[@name='ulID']").get('value')
        fx=f.find('field[@name="fxID"]').get('value')
        shares[fid]=fx
buses={}
for o in r.iter('object'):
    if o.get('name')!='CAkBus': continue
    uid=o.find("field[@name='ulID']").get('value')
    parent=o.find(".//field[@name='OverrideBusId']").get('value') if o.find(".//field[@name='OverrideBusId']") is not None else None
    fx=[shares.get(x.get('value'),x.get('value')) for x in o.iter('field') if x.get('name')=='fxID']
    ducks=[]
    for d in o.iter('object'):
        if d.get('name')=='AkDuckInfo':
            dm={x.get('name'):x.get('value') for x in d.iter('field')}
            ducks.append(dm)
    # properties
    props={}
    bip=o.find(".//object[@name='BusInitialParams']")
    if bip is not None:
        for ob in bip.findall(".//object[@name='AkPropBundle']"):
            pid=ob.find("field[@name='pID']")
            pv=ob.find("field[@name='pValue']")
            if pid is not None and pv is not None: props[pid.get('value')]=pv.get('value')
    curves=[]
    for c in o.iter('object'):
        if c.get('name')=='RTPC':
            sub={x.get('name'):x.get('value') for x in c.iter('field')}
            pts=[[g.find("field[@name='From']").get('value'),g.find("field[@name='To']").get('value'),g.find("field[@name='Interp']").get('value')] for g in c.iter('object') if g.get('name')=='AkRTPCGraphPoint']
            curves.append({'rtpc':sub.get('RTPCID'),'param':sub.get('ParamID'),'scaling':sub.get('eScaling'),'accum':sub.get('rtpcAccum'),'points':pts})
    buses[uid]={'parent':parent,'props':props,'fx':fx,'ducks':ducks,'curves':curves}
# print tree from roots
def kids(u): return [k for k,v in buses.items() if v['parent']==u]
def dump(u,ind=0):
    b=buses[u]
    print('  '*ind+u, 'props',b['props'], 'fx',b['fx'], 'curves',len(b['curves']), ('ducks %d'%len(b['ducks']) if b['ducks'] else ''))
    for k in kids(u): dump(k,ind+1)
roots=[u for u,b in buses.items() if b['parent'] in (None,'0','') or b['parent'] not in buses]
print('buses',len(buses),'roots',roots)
for u in roots: dump(u)
json.dump(buses, open('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r48/audio-next/results/bus-tree.json','w'), indent=1)
