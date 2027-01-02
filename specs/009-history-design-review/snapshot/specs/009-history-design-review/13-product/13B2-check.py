"""T090 同版练习复算。仅用公开合成输入，旧稿只读。"""
from pathlib import Path
from hashlib import sha256
from fractions import Fraction
from collections import Counter
import csv
import json
import re
import runpy

HERE = Path(__file__).resolve().parent
D = HERE.parent
ROOT = D.parent.parent
W = D / '12-wiki-data'
OLD = ROOT / 'outputs/design-pilot/kpx-01/12/0002/out'


def rows(path):
    with path.open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def trace():
    checks = {}
    for stage in ['09', '10', '12', '11']:
        manifest = read(D / 'proof' / (stage + '.json'))
        checks.update(manifest['files'])
    inputs = [
        D / '09-ai-review/economy.json', D / '09-ai-review/bridge.md',
        D / '10-cross-match/10A.md', D / '10-cross-match/exchange.md',
        D / '11-knowledge/current.md', D / '11-knowledge/exchange.md',
        W / '12A-origin.json', W / '12B-spawn.json', W / '12B-stats.json',
        W / '12F-window.json', W / '12B-route.json', W / 'resume.json',
        W / '12F.md', W / 'downstream.md', W / '12E.md',
        D / '09-ai-review/09C-vectors.json', D / '11-knowledge/11D-shared.md',
        D / '11-knowledge/walk.md', OLD / 'ports.json',
        OLD / 'vectors.json', OLD / 'fixture.json', OLD / 'opportunities.csv',
    ]
    for path in inputs:
        assert sha256(path.read_bytes()).hexdigest() == checks[str(path.relative_to(ROOT))], path
    def table(name):
        return rows(HERE / (name + '.csv'))
    ac = {r['id']:r for r in table('acceptance')}
    wiki = {k for k,r in ac.items() if 'B2' in r['topic'].split()}
    contract = {'AC054','AC067','AC068','AC071','AC074','AC075'}
    assert len(wiki) == 19 and {k for k in wiki if ac[k]['level']=='契约'} == contract
    index = table('13B2-index')
    h = {r['义务ID'] for r in table('basis') if r['责任']=='B2'}
    assert {x for r in index for x in r['B2义务'].split()} == h and len(h) == 6
    assert Counter(r['id'] for r in index) == Counter(wiki)
    for r in index:
        a = ac[r['id']]
        assert [r[k] for k in ('页面','层次','本组归属')] == [a[k] for k in ('pages','level','topic')]
        assert all(r.values())
    external = {k for k,r in ac.items() if 'W0' in r['pages']} - wiki
    assert len(external) == 15
    own = {i:r for i,r in enumerate(table('ownership'),2) if 'T090' in r['待核专题'].split()}
    assert Counter(r['树'] for r in own.values()) == {'功能':16,'技术':21}
    tree = table('13B2-tree')
    points = {r['点编号'] for r in own.values()}
    assert Counter(r['点编号'] for r in tree) == Counter(points)
    assert len(points & {r['点编号'] for r in table('ownership-p3')}) == 30
    edges = {i:{e['功能'],e['技术']} for i,e in enumerate(table('ownership-edges'),2)}
    assert Counter(len(e & points) for e in edges.values() if e & points) == {1:34,2:34}
    for r in tree:
        key = r['点编号']
        o = own[int(r['总表行'])]
        assert (key,r['主对象'],r['P3验收页原文']) == (o['点编号'],o['主对象ID'],o['P3交接页'])
        assert r['Wiki相关页'].split() == [x for x in o['试点关联页'].split() if x.startswith('W')]
        expected = [str(i) for i,e in edges.items() if key in e]
        assert r['直接关系总表行'] == (' '.join(expected) or '-')
        assert set(r['场景锚'].split()) <= wiki | external and all(r.values())
    # 不用“出现在本页”替代三树的主责及直接边；上下文按原登记回查。
    entities = {e['实体ID']:e for e in table('ownership-entities')}
    primary=set()
    context=set()
    for row in own.values():
        pid=row['主对象ID']
        assert row['点编号'] in entities[pid]['主'+row['树']].split()
        primary.add(pid)
        for eid in row['关联上下文ID'].split():
            if eid=='-':
                continue
            context.add(eid)
            assert row['点编号'] in entities[eid]['关联'+row['树']].split(),(eid,row['点编号'])
    print('原树 37 点，68 对直接关系，主对象',len(primary),'种，上下文',len(context),'种')
    links = 0
    for p in [HERE/name for name in ('13B2.md','13B2-ports.md','13B2-impact.md')]:
        for dest in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            assert (HERE / dest.split('#')[0]).is_file(), dest
            links += 1
    print('追溯',len(inputs),'来源',len(h),'义务',len(wiki),'主责用例',len(external),'相关用例',len(tree),'树点',links,'链接')


def maps(words, vectors):
    assert words['defaultWood'] == 100
    default, explicit, zero = [dict(words['cfg'],wood=x) for x in (words['defaultWood'],100,0)]
    assert default == explicit and zero != default
    def options(name,mode,players):
        m = words['maps'][name]
        return [(x,y,m['foodTotal'][key]) for key,t,a,b,_,x,y in m['profiles']
                if mode == t and a <= players <= b]
    assert options('coast1','standard',2)==[(80,80,100),(96,80,160)]
    assert options('coast1','custom',2)==[(72,72,0)]
    assert options('coast2','standard',2)==[(88,88,120)]
    m = vectors['map']
    def count(sources,changed):
        groups = {}
        for key in sources:
            if key in ('failed','redrawn'):
                continue
            identity = m['seeds'][key], m['fingerprints'][key]
            value = changed.get(key,m['distances'][key])
            assert groups.setdefault(identity,value) == value
        all_rows = list(groups.values())
        closed = [a for a in all_rows if None not in a]
        known = [d for a in all_rows for d in a if d is not None]
        return (len(all_rows),2*len(all_rows),len(known),sum(d!='blocked' for d in known),
                sum(Fraction(sum(x!='blocked' for x in a),2) for a in closed) / len(closed))
    assert count(m['sources'],{}) == count(m['sources']+['s1'],{}) == (3,6,5,4,Fraction(3,4))
    assert count(m['sources'],{'s2':[15,None]})==(3,6,4,4,1)
    trial=read(W/'12B-spawn.json')
    seen, tally = set(),Counter()
    for d in trial['observations']:
        if d['grid']!=trial['rules']['grid'] or d['root'] in seen:
            continue
        seen.add(d['root'])
        for seat,xy in d['seats'].items():
            a,b,c,e=trial['rules']['boxes'][seat]
            tally['gap' if xy is None else 'in' if a<=xy[0]<=b and c<=xy[1]<=e else 'out']+=1
    assert tally=={'in':4,'out':1,'gap':1}
    def work(worker,building,until,feedback=True):
        return (feedback and (worker,building)==(2,1) and
                all(a<=1200 and 1500<=b for a,b in [(1000,until),(1100,2100)]))
    assert work(2,1,1600) and work(2,1,1500)
    assert not any([work(1,1,1600),work(2,2,1600),work(2,1,1499),work(2,1,1600,False)])
    print('地图 3/6/5，完整布局 75%，已测席 4/5，出生内外缺 4/1/1，施工 2→1')


def schedule(v):
    tech = v['tech']
    rules = read(W/'12B-route.json')['teaching']
    a,b,c = [1000*x for x in tech['work_s']]
    d,df,dg = tech['D']
    assert rules['route-a']['goal']==['B','C'] and rules['route-b']['goal']==['D']
    assert rules['tech-common']['prerequisites']==dict(A=[],B=['A'],C=['A'],D=[])
    assert rules['tech-b']['exclusive']==[['B','C']] and rules['tech-a']['forbidden']==['D']
    assert (sum(tech['food']),sum(tech['gold']))==(90,60)
    due=[sum(tech[k][1:]) for k in ('food','gold')]
    assert due==[50,60] and due[0]-49==1
    def both(after,free):
        return min(after+b+c,max(after+b,max(after,free)+c),max(after+c,max(after,free)+b))
    assert [both(a,t) for t in [0,25000,25001,30000,90000]]==[42000,45000,45001,50000,62000]
    assert both(0,0)==30000 and b+c==50000
    assert (df,dg-60,d*1000-45000,d*1000-44999)==(0,40,0,1)
    assert rules['route-catalog']['complete']
    assert min(both(a,0),d*1000)+3000==45000
    q=read(W/'resume.json')['request']['query']['context']
    now=q['at_ms']
    assert now==5000 and q['state']['running']['paid']['food']==40
    assert [q['state'][k] for k in ('food','gold')]==due
    for tail,expect in [(max(b,c),(42000,45001,45000,47000)),(b+c,(62000,65001,65000,67000))]:
        assert tuple(now+a-p+tail for p in [5000,1999,2000,0])==expect
        all_points = [now+a-p+tail for p in range(now+1)]
        assert (min(all_points),max(all_points)) == (expect[0],expect[3])
        assert {t<=45000 for t in all_points}==({True,False} if tail==max(b,c) else {False})
    print('排程 42000/62000，乙差 40 金，缩限 1 ms，进度未知各 5001 种')


def impact():
    unit,base,order,up,sample=[read(W/'12B-stats.json')['teaching']['stats-'+name]
                              for name in ('unit','building','order','upgrade','hit')]
    assert (unit['life'],unit['attack'],unit['armor'])==(40,8,1)
    assert (base['life'],base['attack']+up['building'],base['armor'])==(180,7,3)
    def hit(t,building,bonus=order['attack'],at=5000):
        if at is None or building is None:
            return None
        n=max(0,unit['attack']+up['unit']*(t>=at)-base['armor'])
        if building:
            n+=max(0,bonus-order['armor'])
        p,q=order['scale']
        return max(order['minimum'],n*p//q)
    assert [hit(t,g) for g in [True,False] for t in [4999,5000]]==[13,16,7,10]
    assert hit(5000,True,4)==13 and hit(5000,False,4)==10
    assert hit(5000,None) is None and hit(5000,True,at=None) is None
    assert sample['before']-sample['after']==16 and sample['before']-105==15
    assert sample['at_ms']<sample['known_ms']==sample['cutoff_ms']<5002
    assert sample['known_seq'] < sample['cutoff_seq']
    print('单弹 13→16 与 7→10，复核显示旧栏 13≠16')


def timing():
    data=read(OLD/'fixture.json')
    m=data['match']
    rules=data['rules']
    def time(n):
        return -(-1000*n//rules['speed_u_per_s'])+rules['preparation_ms']
    values={b[1]+k[0]:time(n) for b,d in data['layouts'].items() for k,n in d.items()}
    assert values=={'1o':42000,'1s':18000,'2o':50000,'2s':18000}
    due,ready=m['deadline_ms'],m['ready_ms']
    assert [due-values[k]-ready for k in ('1o','2o')]==[6000,-2000]
    assert m['arrived_ms']-due==22000 and m['arrived_ms']-m['breach_ms']==12000
    latest=due-values['1o']
    assert [latest-p for p in (1518000,1518001,1522000)]==[0,-1,-4000]
    for p,expected in [(1518000,1560000),(1518001,None),(1522000,None)]:
        assert (p+values['1o'] if p<=latest else None)==expected
    assert [p+values['1o'] for p in [1518001,1522000]]==[1560001,1564000]
    assert 1522000+values['2o']==1572000
    # 不同发布各重新核权。受影响的旧聚合不给残余值。
    prereq={'n'+k:{'M',k} for k in values}
    prereq.update({'t'+k:{'M','R',k} for k in values})
    prereq['distance']={'M','pair','1o','2o'}
    prereq['duration']=prereq['distance']|{'R'}
    prereq['replacement']=prereq['duration']|{'ready'}
    prereq['E08']={'fact'}
    def remaining(x):
        return {k for k,v in prereq.items() if x not in v}
    assert remaining('M')=={'E08'}
    assert remaining('R')=={'E08','n1o','n2o','n1s','n2s','distance'}
    assert remaining('pair')==set(prereq)-{'distance','duration','replacement'}
    for child in ['1o','2o']:
        assert remaining(child)==remaining('pair')-{'t'+child,'n'+child}
    assert remaining('ready')==set(prereq)-{'replacement'}
    def restore(approved,parts):
        need={'distance','speed','class','mapping','rule','review','release'}
        return 42000 if approved and need <= parts else None
    provided={'distance','speed','class','mapping','rule','review','release'}
    assert restore(True,{'distance'}) is None and restore(True,provided)==42000
    assert all(restore(True,provided-{k}) is None for k in provided)
    assert restore(False,provided) is None
    assert 126000//3==values['1o'] and 126!=data['layouts']['G1']['outer_u']
    print('时限及授权 +6000/−2000，升序压线、迟1、迟4000，撤母仅保留独立E08')


def study():
    all_windows = rows(OLD/'opportunities.csv')
    assert len(all_windows)==7
    def remaining(row):
        return (-int(row['ready_rel_s'])-int(row['outer_s']))*1000
    assert [remaining(row) for row in all_windows]==[6000,13000,4000,8000,18000,7000,5000]
    for dt,local,expected in [(0,False,(4,6,4,6,1)),(6001,True,(4,5,4,5,1)),
                              (6001,False,(3,4,0,1,3)),(7000,False,(3,4,0,1,3)),
                              (7001,False,(3,3,0,0,3))]:
        fresh,old=[],[]
        grouped={}
        for row in all_windows:
            added=dt if not local or row['match']=='FG-01' else 0
            if remaining(row)<added:
                continue
            label=row['adopt']
            old.append(label)
            grouped.setdefault(row['match'],set()).add(label)
            fresh.append('unknown' if label=='yes' and added else label)
        numbers=(old.count('yes'),len(old)-old.count('unknown'),
                 fresh.count('yes'),len(fresh)-fresh.count('unknown'),fresh.count('unknown'))
        assert numbers==expected
        by_match=(sum('yes' in labels for labels in grouped.values()),
                  sum('yes' in labels or labels=={'no'} for labels in grouped.values()))
        assert by_match==((3,5) if not dt else (3,4) if local else expected[:2])
        if dt==7001:
            assert not any(x!='unknown' for x in fresh)
    print('七窗 4/6，局部4/5，全域原标记3/4、3/3，新窗0/1、空')


def economy():
    data=read(D/'09-ai-review/economy.json')
    p=data['plan']
    assert (data['build'],data['fact'],data['rules'])==('EC1','EF1','ER1')
    def funds(t):
        if t==p['decision']:
            return None
        return p['wood']-p['held']+(p['deposit'] if t<p['decision'] else 0)
    assert funds(99000)-p['price']==10 and funds(100001)-p['price']==-20
    assert funds(100000) is None
    for r2,baseline,ids in [(p['research_ms'][1],[160000,140000],['EC-01','EC-05','EC-06']),
                            (36000,[166000,146000],[])]:
        r1=p['research_ms'][0]
        predicted=[p['decision']+max(p['build_ms'],t)+p['train_ms'] for t in (r1+r2,max(r1,r2))]
        assert baseline==predicted
        ok=[r for r in data['rows'] if predicted[r['slots']-1]<=p['deadline']
            and (cash:=funds(r['deposit_ms'])) is not None and cash>=p['price']]
        assert [x['game'] for x in ok]==ids
        starts=[x['start']<=p['latest_start'] for x in ok if x['start'] is not None]
        delivered=[x['delivered']<=p['deadline'] for x in ok if x['delivered'] is not None]
        assert (starts,delivered)==(([True,False],[True,True,False]) if ids else ([],[]))
    print('六局 ER1 01/05/06 采用1/2 按期2/3，ER2 146000或166000，空')


def verify_personal():
    # A 覆盖五类去向与视口。B2 另核去知识时底页仍保留有权的 u2 和原筛选。
    s1, s2 = [next(r for r in read(OLD/'ports.json') if r['request']['request']==key)
              for key in ('s1','s2')]
    def wiki_key(message):
        q=message['request']
        scope=q['scopes'][0]
        return (scope['build']['id'],q['language'],q['query']['term'],q['query']['type'],
                q['sort'],q['cursor'],tuple((x['kind'],x['id'],x['revision'])
                    for x in message['expect']['data']['facts']['candidates']))
    origin=wiki_key(s1)
    assert s1['request']['return_to'] is None and s1['expect']['return_key'] is None
    assert origin == ('G2','zh-CN','斥候',None,'code,ref',None,
                      (('Technology','t1',1),('UnitType','u2',1)))
    a=runpy.run_path(str(HERE/'13A2-return.py'))
    a['check_fields']()
    a['return_trials']()
    same=runpy.run_path(str(HERE/'13A-state.py'))['same']
    assert a['routes']['knowledge']==('继续读外路启动窗口','K01')
    mine=('knowledge',1,a['routes']['knowledge'][0])
    neighbor=('report',1,a['routes']['report'][0])
    rows=[neighbor,mine]
    rejected=0
    for current in [x for x in a['cases'] if x[1]=='knowledge']:
        width,_,prior=current
        opened={'closed':[], 'self':[mine], 'other':[neighbor]}[prior]
        status,focus,expanded=a['personal'](mine,opened,rows,True)
        assert status=='RESTORE' and focus==mine and expanded==set(opened)|{mine}
        key=(width,prior,1)
        good={'click':key,'back':key,'close':key,'origin':origin,
              'anchor':('UnitType','u2',1),'target':('K01','G1',1518000),
              'row':mine,'open':expanded,'focus':focus,'layer':'S02',
              'note':'','trigger':'资料范围与设置'}
        def valid(x):
            return (all(same(x[k],current[::2]+(1,)) for k in ('click','back','close')) and
                    x['layer']=='S02' and same(x['row'],mine) and same(x['focus'],mine) and
                    any(same(i,mine) for i in x['open']) and
                    x['trigger']==a['bottom'][-1] and x['note']=='' and
                    same(x['origin'],origin) and same(x['anchor'],origin[-1][1]) and
                    x['target']==('K01','G1',1560000-42000))
        assert valid(good)
        for delta in [dict(origin=wiki_key(s2)),dict(anchor=('Technology','t1',1)),
                      dict(target=('K01','G2',1510000)),dict(layer='W01'),
                      dict(open={neighbor}),dict(row=neighbor),dict(note='私注'),
                      dict(back=(width,'self' if prior!='self' else 'closed',1)),
                      dict(close=(390 if width==1440 else 1440,prior,1)),dict(back=(width,prior,2)),
                      dict(row=('knowledge',True,mine[2])),dict(anchor=('UnitType','u2',True))]:
            assert not valid(good | delta)
            rejected+=1
        assert a['personal'](mine,expanded,[mine],True)==('RESTORE',mine,{mine})
        assert a['personal'](mine,expanded,[neighbor,('knowledge',2,mine[2])],True)==('TITLE','list',set())
        assert a['personal'](mine,expanded,rows,False)==('UNAVAILABLE',None,set())
    assert rejected==72
    print('W01 知识直读及两种展开前态 × 两宽，另拒绝',rejected,'项底页、行、版及跨次混用')


def verify_arrival():
    r={x['id']:x for x in read(D/'09-ai-review/09C-vectors.json')['responses']}
    first,action,end=[r[k]['cells'] for k in ('C1','C2','C3')]
    ticket=r['C3']['proofs'][end['arrival'][0]]
    frame=read(HERE/'13A-state.json')['A']
    assert first['plan']['target']==first['cost']['target']=='G/inside'
    assert [x+'@1' for x in first['free']['units']]==frame['selection']
    assert action['move']['task_root']=='FG-01/A/1' and action['move']['units']==first['free']['units']
    assert action['order']==action['accept']==action['start']==1540000
    def project(t,rights):
        if ('actual' not in rights or not t or t['locator']!='E08/arrival'
                or type(t['at_ms']) is not int or t['at_ms']!=frame['at']
                or t['target']!=first['plan']['target'] or t['units']!=action['move']['units']
                or t['task_root']!=action['move']['task_root']):
            return {}
        at=t['at_ms']
        result={'arrived':at}
        if 'location' in rights:
            result['place']=t['target']
        if 'plan' in rights:
            result['handover']=at-first['plan']['arrive_by_ms']
        if 'gate' in rights:
            result['breach']=at-end['gate']
        return result
    all_rights={'actual','location','plan','gate'}
    expected={'arrived':1582000,'place':'G/inside','handover':22000,'breach':12000}
    for mask in range(16):
        rights={k for i,k in enumerate(['actual','location','plan','gate']) if mask & 1<<i}
        allowed=dict(zip(['actual','location','plan','gate'],expected,strict=True))
        fields={allowed[k]:expected[allowed[k]] for k in rights} if 'actual' in rights else {}
        assert project(ticket,rights)==fields
    assert frame['at']==ticket['at_ms']
    for change in [dict(target='F'),dict(units=['a9','a11','a12']),dict(task_root='FG-01/B/1'),
                   dict(at_ms='1582000'),dict(at_ms=1582)]:
        assert not project(ticket|change,all_rights)
    assert not project(None,all_rights)
    # 讲解的四证只计算时限。不给观察轨、正文、实到、知识分析延迟。
    sent=first['msg'][0]['delivered_ms']
    assert first['msg'][0]['valid'] and first['msg'][0]['earliest_verified']
    ready=max(sent,first['free']['release_ms'],first['cost']['route_ready_ms'])
    assert first['plan']['arrive_by_ms']-first['route'][0]-ready==6000
    print('R4 到场投影 16 种权项组合，错址、错队、错任务、错时点、缺票隔离，原时限独立')


if __name__=='__main__':
    trace()
    verify_personal()
    verify_arrival()
    vectors=read(OLD/'vectors.json')
    maps(read(W/'12A-origin.json'),vectors)
    schedule(vectors)
    impact()
    timing()
    study()
    economy()
