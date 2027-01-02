"""仅复算本目录固定教学向量与设计契约，不连接游戏、产品或外部服务。"""
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

here = Path(__file__).resolve().parent
def read(name):
    return (here / name).read_text(encoding='utf8')
def load(name):
    return json.loads(read(name + '.json'))
def rows(name):
    return list(csv.DictReader(read(name + '.csv').splitlines()))
def show(key, actual, expected):
    if actual != expected:
        raise ValueError((key, actual, expected))
    print(key, json.dumps(actual, sort_keys=True, ensure_ascii=False, separators=(',', ':')))

v, f = load('vectors'), load('fixture')
def check(key, value):
    show(key, value, v[key]['expected'])

c = v['config']['input'].copy()
c['speed'] = c['speed'].rstrip('0').rstrip('.')
raw = json.dumps(c, sort_keys=True, separators=(',', ':'))
check('config', raw)
print('config-sha256', hashlib.sha256(raw.encode()).hexdigest())
t = v['tech']
def schedule(paid):
    times = t['work_s'][paid:]
    return [sum(times[:-2])+max(times[-2:]),sum(times),sum(t['food'][paid:]),sum(t['gold'][paid:])]
check('tech', [schedule(0),schedule(1)])
paid=v['partial']
check('partial',[x-paid['progress_s'] for x in schedule(0)[:2]]+[sum(t['food'])-paid['committed_food'],sum(t['gold'])])
o = v['operator']
x,y,z = o['base'],o['plus'],o['round_base']
r = Fraction(*o['ratio'])
check('operator', [int((x+y)*r), int(x*r)+y, int(z*r)*2, int(z*r*2)])
b = v['combat']
def hit(at, count):
    bonus = b['upgrade'][1] if at >= b['upgrade'][0] else 0
    net = sum(max(0,b['attack'][i]+(bonus if i == 0 else 0)-b['armor'][i]) for i in range(count))
    return max(1,int(net*r))
check('combat',[hit(at,k) for at in b['times'] for k in (2,1)])
t = v['bonus']
check('bonus',[t['base']+t['plus']*n for n in (1,len(set(t['roots'])),len(set(t['roots'][:2])))])
a,b,c,d,e,g = v['observed']['times']
check('observed',[b-a,c-b,g-d,g-e])
a,b,c,carried,draw,received = v['wood']['events']
balance = a-b+c-draw
check('wood',[a-b+c,balance,received,draw-received,balance+received,[balance-c,balance]])
m = v['map']
layouts = sorted(set(m['sources'])-{'failed','redrawn'})
def identity(k):
    return (m['seeds'][k],m['fingerprints'][k])
unique={identity(k) for k in layouts}
show('map determinism',[len(unique),len(unique|{identity('s4')})],[3,3])
points = [m['distances'][k] for k in layouts]
measured = [x for p in points for x in p if x is not None]
complete = [p for p in points if None not in p]
reach = lambda p: sum(isinstance(x,int) for x in p)/len(p)
gaps = [m['spawn_gap'][k] for k in layouts if m['spawn_gap'][k] is not None]
check('map',[len(layouts),2*len(layouts),len(measured),len(complete),
             sum(map(reach,complete))/len(complete),reach(measured),sum(gaps)/len(gaps),
             sum('blocked' not in p for p in complete)])
m = v['mode']
check('mode',['A' if m['a']<lo else 'tie' if lo==hi==m['a'] else 'unknown' for lo,hi in m['b']])
p = v['logic']
check('logic',[not all(p['success']),all(not x for x in p['success']),sorted(set(p['plus'])&set(p['minus']))])
t = v['cost']
net = sum(dict(t['receipts']).values())
check('cost',[t['hold']+t['request']<=t['cap'],net,net*1000/t['roots'],net/t['approved']])

# I: 以已提交传输项为重放水位。按稳定子项重建合并结果，不按到达顺序。
def intake(stream):
    ledger = {}
    for row in stream:
        if ledger.setdefault(row['id'],row)!=row:
            raise ValueError('different bytes')
    transmissions,parts,edges,groups,removed = {},{},{},{},[]
    for i,h in sorted(ledger.items()):
        transmissions[i]=None
        if h['copy_of']:
            original = ledger[h['copy_of']]
            assert all(h[k]==original[k] for k in ('schema','build','root','payload'))
            transmissions[i]='copy'
        elif h['schema']=='control':
            transmissions[i]='control'
            removed.append(h['payload'].split(':')[1])
        elif h['schema']!='v1':
            transmissions[i]='isolated'
        else:
            transmissions[i]='split'
            for pos,clause in enumerate(h['payload'].split('|'),1):
                obj,field,value,unit = clause.split(':')
                key = i+'.'+str(pos)
                factor = {('duration','s'):1000,('duration','ms'):1,('power','hp'):1}.get((field,unit))
                if obj not in ('U','V') or factor is None:
                    parts[key]='isolated'
                    continue
                dest='.'.join([h['build'],obj,field])
                edges[key]=[dest,int(value)*factor,h['root']]
                groups.setdefault(dest,[]).append(key)
    facts={}
    for dest,keys in sorted(groups.items()):
        values=sorted({edges[k][1] for k in keys})
        facts[dest]=[values,sorted({edges[k][2] for k in keys})]
        for key in keys:
            parts[key]='conflict' if len(values)>1 else 'ready' if key==min(keys) else 'merged'
    count=lambda dic,states:[list(dic.values()).count(s) for s in states]
    lines={h['copy_of'] or i:transmissions[h['copy_of'] or i] for i,h in ledger.items()}
    return [dict(transmissions=count(transmissions,['split','copy','isolated','control']),
                 lines=count(lines,['split','isolated','control']),
                 children=count(parts,['ready','merged','isolated','conflict']),
                 facts=facts,withdrawn=removed),transmissions,lines,parts,edges]
i = rows('intake')
full = intake(i)
check('intake',full[0])
show('I retry keyed',intake(i[:4]+list(reversed(i[2:])))[1:],full[1:])
assert intake(i[:4]+list(reversed(i[2:])))==full
# 规则 G，分母来自原始逐机会表
m = f['match']
def duration(build,road):
    r = f['rules']
    dist = f['layouts'][build][road+'_u']
    return -(-dist*1000//r['speed_u_per_s'])+r['preparation_ms']
for j,case in enumerate(f['vectors']):
    time=duration(case['build'],'outer')
    last=m['deadline_ms']-time
    show('G'+str(j),[time,last,last-case['ready_ms']],[case[k] for k in ('outer_ms','latest_ms','margin_ms')])
ops = rows('opportunities')
def item(h,ready,penalty):
    focus=h['match']==m['id']
    initial=ready-m['deadline_ms'] if focus else int(h['ready_rel_s'])*1000
    travel=1000*int(h['outer_s'])+(penalty if focus else 0)
    slack=-initial-travel
    observed=h['arrive_rel_s']
    return dict(slack=slack,eligible=slack>=0,adopt=h['adopt'],actual=observed or None,
                counter=slack>=0 and h['adopt']=='yes' and bool(observed) and int(observed)>0,
                proof=[h['match']+'/'+h['opportunity'],'G1.outer'],
                scan=['Recording',{0:'bookA',6000:'bookB',6001:'bookC'}[penalty] if focus else 'unchanged',1],
                selector=[h['match'],'outer',penalty if focus else 0],hits=int(focus and penalty>0))
def project(ready,penalty):
    return {(h['match'],h['opportunity']):item(h,ready,penalty) for h in ops}
def stats(view):
    choices={}
    for (match,slot),row in view.items():
        if row['eligible']:
            choices.setdefault(match,[]).append(row['adopt'])
    known=[x for group in choices.values() for x in group if x!='unknown']
    appearances=[1 if 'yes' in group else 0 for group in choices.values() if 'yes' in group or set(group)=={'no'}]
    return [known.count('yes'),len(known),sum(appearances),len(appearances)]
main=(m['id'],'A')
for j,t in enumerate(f['branches']):
    q = project(t['ready_ms'],0)
    arrival = t['start_ms']+duration(t['build'],'outer')
    show('branch'+str(j),[arrival,m['deadline_ms']-arrival,q[main]['slack'],q[main]['eligible']]+stats(q),
         [1564000,t['projected_margin_ms'],t['initial_slack_ms'],t['eligible'],t['known_adoptions'],t['known_choices'],3,5-j])
baseline=project(m['ready_ms'],0)
serial=[]
for penalty in v['extra']['penalty_ms']:
    rebuilt=project(m['ready_ms'],penalty)
    local=baseline.copy()
    # 新导出沿发布域反查 prior，匹配旧选择器，不要求新旧来源同 id。
    prior=('Recording','bookA',1)
    affected={key for key,row in baseline.items() if tuple(row['scan'])==prior
              and row['selector'][:2]==[m['id'],'outer']}
    changed=[h for h in ops if (h['match'],h['opportunity']) in affected]
    assert affected=={main}
    for h in changed:
        key=(h['match'],h['opportunity'])
        assert baseline[key]['hits']==0
        local[key]=item(h,m['ready_ms'],penalty)
    assert local==rebuilt and stats(local)==stats(rebuilt)
    assert all(row['actual']==baseline[k]['actual'] for k,row in local.items())
    assert [k for k,row in local.items() if row['counter']]==[('FG-02','B')]
    serial.append([local[main]['slack']]+stats(local))
    print('recalc',penalty,local[main]['scan'],'changed',sorted(k for k in local if local[k]!=baseline[k]),'counter FG-02/B')
check('extra',serial)
fields=v['rights']['fields']
def released(allowed):
    return [duration(*k.split('.')) if any({root+k,root+'rules'}<=allowed for root in ('o:','n:')) else None for k in fields]
all_ok={'o:'+k for k in fields+['rules']}
check('rights',[released(a) for a in [all_ok,all_ok-{'o:G2.outer'},set(),{'n:G1.outer'},{'n:G1.outer','n:rules'}]])
u=v['visible']
visible=sorted(set(u['raw'])-set(u['hidden'])-set(u['future']))
check('visible',[visible[:2],visible[2:]])
window=m['deadline_ms']-m['ready_ms']
check('fork',[window-duration('G2','outer'),window-1000*f['layouts']['G2']['outer_u']//v['fork']['right_speed']])
wire=load('requests')
kinds=set('GameBuild Ruleset GameRule Recording Release Evidence GameObject MatchMap FactRevision AssessmentRevision ConditionalRule Case Report DecisionContext Preparation Scenario'.split())
def refs(x):
    if isinstance(x,list):
        for it in x: yield from refs(it)
    if isinstance(x,dict):
        if 'kind' in x: yield x
        for it in x.values(): yield from refs(it)
def valid(ref):
    return (set(ref)=={'kind','id','revision'} and ref['kind'] in kinds and isinstance(ref['id'],str)
            and ref['id'] and type(ref['revision']) is int and ref['revision']>0)
seen=list(refs(wire))
assert all(valid(ref) and json.loads(json.dumps(ref))==ref for ref in seen)
assert not valid(dict(seen[0],kind='N03')) and not valid(dict(seen[0],kind='Undeclared'))
show('r3 wire kinds',sorted({ref['kind'] for ref in seen}),sorted(kinds))
for case in wire:
    req,ans=case['request'],case['success']
    assert req['scopes']==ans['scopes'] and req['ref']==ans['ref']
    assert case['deny']['expect']==dict(schema=1,request=req['request'],status='unavailable')
    assert case['degrade']['expect']['status'] not in ('ok','unavailable')
    restored=case['recover']['expect']
    assert restored['data']==ans['data'] and restored['epoch']==case['recover']['request']['epoch']>ans['epoch']
    for out in [ans,case['degrade']['expect'],restored]:
        assert all(0<=p['side']<len(out['scopes']) and p['ref']['kind']=='Evidence' for p in out['proof'])
show('messages',[case['request']['op'] for case in wire],['wiki','diff','match','graph','review','war'])
show('inventory',[len(rows('fields')),len(rows('scope'))],[66,108])


# 核对每个返回点、每个可见数据项及 65 的字段路径。没有产品服务参与。
def resolve(obj,path):
    for part in path.split('/')[1:]:
        obj=obj[int(part)] if isinstance(obj,list) else obj[part]
    return obj
def leaves(obj,path):
    if isinstance(obj,dict) and ('kind' in obj or 'value' in obj):
        yield path
    elif isinstance(obj,dict):
        for key,val in obj.items():
            yield from leaves(val,path+'/'+key)
    elif isinstance(obj,list):
        for i,val in enumerate(obj):
            yield from leaves(val,path+'/'+str(i))
    else:
        yield path
links=0
for case in wire:
    for query,out in [(case['request'],case['success']),(case['request'],case['degrade']['expect']),
                      (case['recover']['request'],case['recover']['expect'])]:
        assert query['return_to']['field']
        needed=set()
        for key in ('facts','derived','hypothesis'):
            if key in out['data']:
                needed.update(leaves(out['data'][key],'/data/'+key))
        paths=set()
        for ev in out['proof']:
            assert ev['supports']
            for pointer in ev['supports']:
                assert resolve(out,pointer) is not None
                paths.add(pointer)
                links+=1
        assert paths==needed
        for k,args in out.get('parameters',{}).items():
            assert k in paths and all(resolve(query,arg) is not None for arg in args)
war=wire[-1]['success']
def proof_for(field):
    return sorted((p['side'],p['ref']['id']) for p in war['proof'] if field in p['supports'])
base=[(0,'formation'),(0,'layout1'),(0,'ready'),(0,'speed')]
assert proof_for('/data/derived/base_slack')==base
assert proof_for('/data/hypothesis/margin')==sorted(base+[(0,'pair'),(1,'layout2')])
print('supports',links,'valid links, baseline side 0, fork sides 0+1')


# 第 0002 轮。按问题而不是样例排列顺序复算变体。
ports=load('ports')
extra_refs=list(refs(ports))
kinds.update(['UnitType','BuildingType','Civilization','Technology','DataTrack'])
assert all(valid(ref) for ref in extra_refs)
port_links=parameter_links=0
for test in ports:
    req,res=test['request'],test['expect']
    assert req['request']==res['request'] and (req['return_to'] is None or req['return_to']['field'])
    op,query=req['op'],req['query']
    if res['status']=='unavailable':
        assert set(res)=={'schema','request','status'}
        assert test['given'] in ('denied_left_catalog','explicit_tactic_denied')
        continue
    assert req['scopes']==res['scopes'] and req['epoch']==res['epoch']
    paths=set()
    data=res['data']
    for ev in res['proof']:
        assert ev['supports'] and ev['side'] in range(len(req['scopes']))
        for key in ev['supports']:
            assert resolve(res,key) is not None
            paths.add(key)
            port_links+=1
    assert paths==set(leaves({k:v for k,v in data.items() if k in ('facts','derived','hypothesis')},'/data'))
    for k,args in res.get('parameters',{}).items():
        assert k in paths and all(resolve(req,i) is not None for i in args)
        parameter_links+=len(args)
    status='ok'
    if query['mode']=='evaluate':
        ctx=query['context']
        st=ctx['state']
        if query['field']=='hit.hp':
            if ctx['target'] is None or st['effective_ms'] is None:
                status='unverified'
                assert 'hypothesis' not in data
            else:
                net=5+2*(ctx['at_ms']>=st['effective_ms'])+4*(ctx['target']['kind']=='BuildingType')
                assert data['hypothesis']['damage']['value']==(net*3)//2
        elif ctx['actor'] is None:
            assert data==dict(gap='actor')
            status='unverified'
        else:
            first=ctx['actor']['id']=='a'
            need=60 if first else 100
            if st['gold']<need:
                assert data['hypothesis']['shortage']['value']==need-st['gold'] and not data['hypothesis']['feasible']
            else:
                assert data['hypothesis']['finish']['value']==(42000 if first else 45000)
                assert data['hypothesis']['feasible']
    elif query['mode']=='search':
        assert req['ref'] is None
        if query['type'] is None:
            status='choose_identity'
            assert {x['kind'] for x in data['facts']['candidates']}=={'Technology','UnitType'}
        else:
            assert [x['kind'] for x in data['facts']['candidates']]==[query['type']]
    elif op=='diff':
        assert req['ref']==req['scopes'][0]['data'] and query['right']==req['scopes'][1]['data']
        for row in data['facts']['changes']:
            left,right=row['left'],row['right']
            if query['focus']:
                assert query['focus']['member'] in [left,right][query['focus']['side']]
            if test['given']=='right_incomplete':
                expected='coverage_unknown'
                status='unverified'
            elif test['given']=='lineage_unproven':
                expected='unpaired'
                status='unverified'
            else:expected='renamed' if left and right else 'removed' if left else 'added'
            assert row['change']==expected
        if query['focus'] is None:
            assert [x['change'] for x in data['facts']['changes']]==['added','removed','renamed']
    elif op=='match':
        mode=query['mode']
        if test['given']=='missing_group_ready':
            assert data==dict(gap='group_ready') and not res['proof']
            status='unverified'
        elif mode=='raw':
            assert not {'fact','tactic','deadline_ms'}&set(query)
            assert req['ref']==req['scopes'][0]['source']
            assert data['facts']['outer']['value']==f['layouts']['G1']['outer_u']
        else:
            assert data['derived']['M']['duration']['value']==duration('G1','outer')
            if mode=='facts':
                assert not {'tactic','deadline_ms'}&set(query) and set(data['derived'])=={'M'}
            elif mode=='joined' and test['given'] in ('no_tactic','tactic_uses_other_fact_revision'):
                status='unverified'
                assert set(data['derived'])=={'M'} and data['gap'] in ['tactic_missing','tactic_incompatible']
            else:
                assert ('tactic' in query)==(mode=='joined')
                key='L' if mode=='joined' else 'input'
                assert data['derived'][key]['first_slack']['value']==query['deadline_ms']-m['ready_ms']-duration('G1','outer')
    else: raise ValueError(op)
    assert res['status']==status
show('extended operations',len(ports),30)
def duration_proof(res):
    return {e['ref']['id'] for e in res.get('proof',[]) if '/data/derived/M/duration' in e['supports']}
def semantic(res):
    return {k:v for k,v in res.items() if k not in ['return_key','request']}
extra={row['request']['request']:row for row in ports}
joined=wire[2]['success']
expected={'speed','layout1','ready','formation'}
for res in [joined,wire[2]['recover']['expect']]+[extra[k]['expect'] for k in ('m2','m3','m4','m5','m6','w9','m9')]:
    assert duration_proof(res)==expected
    assert not (expected <= duration_proof(res)-{'ready'})
assert semantic(extra['m4']['expect'])==semantic(joined)
for i in ('8','9'):
    assert semantic(extra['m'+i]['expect'])==semantic(extra['w'+i]['expect'])
assert not duration_proof(extra['m8']['expect'])
assert semantic(extra['w9']['expect'])==dict(semantic(joined),epoch=12)
print('same M proof and return path checks',sorted(expected))
print('extended references',len(extra_refs),'links',port_links,'parameter links',parameter_links)

print('fixed design vectors only')
