"""012 公开设计包交叉检查。只读、无依赖，运行路径不限。

--base 核 R1～4。默认核候选内容。--complete 另查六批记录和任务进度。
本程序不执行 Markdown、网页或服务，不作人员签审。
"""

import argparse
import csv
import hashlib
import json
import os
import re
from collections import Counter, deque
from pathlib import Path
from html.parser import HTMLParser

if not __debug__:
    raise SystemExit("请开启断言，不要使用 -O。")


os.chdir(Path(__file__).resolve().parents[1])

P = Path
contract=json.loads(P('flow-contract.json').read_text())
paths=[P(x).relative_to('specs/012-ar-decision-review').as_posix() for x in contract['artifacts']]

def unique_keys(pairs):
    assert len(pairs) == len(dict(pairs)), "契约出现重复键"
    return dict(pairs)


def sha(buf):
    return hashlib.sha256(buf).hexdigest()

def markdown_links(doc):
    """代码示例内的字典取值与函数调用不属于行内链接。"""
    prose=re.sub(r'(?ms)^```[^\n]*\n.*?^```[ \t]*$', '', doc)
    return re.findall(r'\]\(([^()\s#]+)(?:#[^)]*)?\)',prose)


def digest(n):
    """摘要只覆盖受评对象。后置评审记录单独核对。"""
    members=sorted(paths[:[0,12,18,23,32,46,46][n]]+['spec.md','plan.md','flow-contract.json'])
    assert len(members)==len(set(members))
    rows=[]
    for p in members:
        b=P(p).read_bytes()
        assert b.strip() and not P(p).is_symlink(),p
        if p.endswith('.json'):
            json.loads(b, object_pairs_hook=unique_keys)
        if p.endswith('.md'):
            for href in markdown_links(b.decode()):
                dest=(P(p).parent/href).resolve()
                deferred={P(x).resolve() for x in paths[46:]}
                if '://' not in href and dest not in deferred:
                    assert dest.exists(),(p,href)
        rows.append(sha(b)+'  '+p+'\n')
    return sha(''.join(rows).encode())


def csvrows(filename):
    with P(filename).open(newline='',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f, strict=True))

def trace():
    """原始义务与专题双向对齐，回查现有三棵树。"""
    rows=csvrows('trace.csv')
    source={r['点编号']:r for r in csvrows('../../docs/capabilities/entity-map.csv')}
    names={r["主对象ID"]:r["主对象名称"] for r in source.values()}
    history={r['需求'].split('.')[-1]:r for r in csvrows('../../archive/decisions/baseline/assignments.csv')
             if r['目标期']=='V2.1' or r['需求']=='SUP-05'}
    keys=set(history)|{'16'+x for x in 'ABCDEFGH'}
    assert len(keys)==28 and len(rows)==28 and set(r['条目'] for r in rows)==keys
    text=P('tasks.md').read_text()
    tasks={k:set(re.findall(r'FR-\d+|SC-\d+',s)) for k,s in re.findall(r'^- \[[ xX]\] (T\d+) (.*)$',text,re.M)}
    assert list(tasks)==contract['speckit']['tasks']
    covered={'故事':{'US'+str(i) for i in range(1,6)}, '需求':{'FR-%03d'%i for i in range(1,13)},
             '判据':{'SC-%03d'%i for i in range(1,6)},'任务':set(tasks),'验收':keys}
    for k,domain in covered.items():
        actual=set(x for r in rows for x in r[k].split('|'))
        assert actual==domain,(k,actual^domain)
    refs={}
    basis=P('../../docs/delivery/v2.1.md').read_text()
    fr=P('spec.md').read_text().splitlines()
    for row in rows:
        tag=row['条目']
        assert None not in row and all(x and x.strip() for x in row.values()),tag
        if tag in history:
            lines=[s for s in basis.splitlines() if 'id="'+tag.lower()+'"' in s]
            assert len(lines)==1 and row['原文']==lines[0].split('|')[-2].strip(),tag
        else:
            assert row['原文']==' '.join(s[2:] for s in fr if s.startswith('- FR-') and tag+' ' in s),tag
        r={k:v.split('|') for k,v in row.items()}
        assert tag in r['验收'] and set(r['需求']+r['判据'])<=set.union(*(tasks[k] for k in r['任务'])),tag
        for loc in r['来源']+r['设计']:
            name,mark,key=loc.partition('#')
            if name not in refs:
                refs[name] = P(name).read_text()
            assert mark and key and refs[name].count(key)==1,(tag,loc)
        for typ in ['功能','技术']:
            assert all(source[k]['树']==typ for k in r[typ]),tag
            assert [source[k]['末项'] for k in r[typ]]==r[typ+'名称'],tag
        edges=[(x,y) for x in r['功能'] for y in source[x]['对端编号'].split()]
        assert set(r['技术'])=={y for x,y in edges} and sorted(r['原树直连'])==sorted(x+'→'+y for x,y in edges),tag
        rel={x:source[x]['主对象ID'] for x in r['功能']+r['技术']}
        assert sorted(r['原主对象'])==sorted(x+'→'+y for x,y in rel.items()),tag
        assert set(r['实体'])==set(rel.values()) and r['实体名称']==[names[x] for x in r['实体']],tag
    lhs={(r['原分派'],tt) for r in rows[:20] for tt in r['专题'].split('|')}
    rhs={(x,r['条目']) for r in rows[20:] for x in r['原分派'].split('|')}
    assert lhs==rhs,(lhs-rhs,rhs-lhs)
    for row in rows:
        tag=row['条目']
        if tag in history:
            assert row['原分派']==history[tag]['需求'] and set(row['依赖'].split('|'))==set(history[tag]['依赖'].split()),tag
        else:
            active={x.split('.')[-1] for x in row['原分派'].split('|')}
            assert set(row['验收'].split('|'))==active|{tag},tag
            assert set(row['依赖'].split('|'))=={dep for x in active for dep in history[x]['依赖'].split()},tag
    print('正反关联',len(lhs))
    print('追溯',len(rows),'行，来源与设计定位',len(refs),'份，三树直连与主对象、五故事、12需求、五判据、24任务')


blocked={(2,2),(4,4),(5,4),(2,5),(6,1)}
special={(1,3),(6,3),(5,1),(4,5)}
cells={(i,j) for i in range(9) for j in range(7)}

def distances(start=(1,3),closed=blocked):
    dist={start:0}
    pending=deque([start])
    while pending:
        x,y=pending.popleft()
        for cell in [(x-1,y),(x,y-1),(x+1,y),(x,y+1)]:
            if cell in cells-closed and cell not in dist:
                pending.append(cell)
                dist[cell]=dist[x,y]+1
    return dist

def area(c):
    return {p for p in cells if sum(abs(x-y) for x,y in zip(p,c))<=2}

def count(start):
    return {p for p,d in distances().items() if p not in special and start+d+8<=740}
raw=[[86,88,76,78,72],[94,96,89,85,91],[100,98,94,86,97],[62,72,93,97,96]]
pts=[(3,3),(4,2),(5,3),(3,5)]

def scoring(weights):
    return [sum(a*b for a,b in zip(row,weights))/100 for row in raw]
eq=scoring([20]*5)
dev=scoring([5,5,15,60,15])


def data(name):
    return json.loads(P('contracts/'+name+'.json').read_text())

def front():
    fx=data('fixtures')
    d=data('decisions')
    assert len(d['issues'])==12 and set(d['families'])==set('OBRTIC')
    assert len(d['panel']['variants'])==9 and len(d['panel']['rows'])==6
    for _,_,due,duration,latest,*_ in d['panel']['rows']:
        assert due-duration==latest
    assert set(fx['inputs'])=={'T1','T2','F','S','YV','YC'}
    k=fx['sealed']
    assert len(k['sameBefore'])==14 and set(k['variants'])==set(fx['variants'])
    z=k['T1']
    assert len(count(724))==z['onTime']==48 and len(count(725))==42
    assert len(cells-blocked-special)==z['site']==54
    assert [len(area(p)) for p in pts]==z['bySite']['area']==[13,13,13,12]
    assert [distances()[p] for p in pts]==z['bySite']['steps']
    assert eq==z['bySite']['balanced'] and dev==z['bySite']['growth']
    assert [fx['lesson']['sites']['table'][key]['values'] for key in 'ABCD']==raw
    assert k['F']['deriveOnly']['slack_ms']==(48-84//2)*1000
    assert k['F']['auditOnly']['lateGoal_ms']==22000 and k['F']['auditOnly']['U_lateBreach']=='unavailable'
    assert k['T2']['slack_ms']==(16-12-2)*1000 and k['T2']['timeOnly'] is True
    print('格图',len(count(724)),len(count(725)),eq,dev,'案例入口',len(fx['inputs']),'变体',len(fx['variants']))


def spatial():
    """独立复核移动前后作用区，分别统计发现和实际呈现。"""
    b=data('overlays')
    assert len(b['plugins']['cases'])==6
    m=b['cases']['B07']
    p,q=map(tuple,m['move'])
    assert [distances()[p],distances()[q]]==m['steps']==[4,5]
    assert [732000+1000*k for k in m['steps']]==m['finish_ms']
    assert area(p)-area(q)==set(map(tuple,m['loss'])) and area(q)-area(p)==set(map(tuple,m['gain']))
    assert tuple(m['forbidden']) in special
    c=data('opportunities')
    kit=c['blindKit']
    assert len(c['rules'])==12 and len(kit['rows'])*len(kit['variants'])==48
    f=kit['faults']
    positive={row['family']+'.'+x for row in kit['rows'] for x in 'ANG'}
    assert len(positive)==18
    discovered=(positive-set(f['discover']['skip']))|set(f['discover']['force'])
    matched=discovered&positive-set(f['discover']['late'])-set(f['discover']['wrongLife'])
    n=len(discovered)
    for phase in ['discover','present']:
        if phase=='present':
            g=f[phase]
            kept=discovered-set(g['block'])-set(g['suppress'])
            n=len(kept)+len(g['duplicate'])
            matched=(matched&kept)-set(g['late'])
        expected=f['expected'][phase]
        assert [n,len(matched),n-len(matched),len(positive-matched),sum(x.endswith('.N') for x in matched)]==[
            expected[x] for x in ('reports','TP','FP','FN','noOrderTP')]
        print(phase,n,len(matched),n-len(matched),len(positive-matched))


def assess():
    """按题设重建地图、反转阈值及 V5 后悔表。"""
    from fractions import Fraction as Q
    b=data('options')['bench']
    a=b['T1']
    dist=distances()
    def char(p):
        if p in blocked: return 'X'
        if p in special: return 'S' if p==(1,3) else 'J'
        return '%X'%dist[p]
    assert a['mask']==[''.join(char((x,y)) for x in range(9)) for y in range(7)]
    assert a['timedCellCount']==sum((8-dist[p])*1000+1 for p in count(724))==166048
    assert set(map(tuple,a['equal']))==count(724)-count(725)
    e=data('evaluation')['expect']
    for i,k in ((2,'high'),(1,'medium')):
        delta=eq[i]-eq[3]
        assert Q(int(100*delta),round(100*(delta+dev[3]-dev[i])))==Q(e['V1']['crossover'][k])
    assert e['V1']['balanced']==eq and e['V1']['growth']==dev
    assert e['V2']['unratedCells']==len(count(724))-4 and e['V2']['move']=='unrated'
    assert e['V3']['slack_ms']==[2000-r['switch_ms'] for r in b['T2']['probe']]==[2000,0,-1000]
    v=e['V5']
    norms=[[i/100,j/100,100-10*k,100-l/100,m*25] for i,j,k,l,m in v['raw']]
    assert norms==v['normalized']
    for w,ws in [('balanced',[20]*5),('growth',[5,5,15,60,15])]:
        ref,*invest=[sum(x*y for x,y in zip(row,ws))/100 for row in norms]
        assert v[w]==[ref]+invest
        assert v[w+'Regret']=={'K':[max(t-ref,0) for t in invest],'P':[max(ref-t,0) for t in invest]}
    print('落点时机',a['timedCellCount'],'反转',e['V1']['crossover'],'情景',v['balanced'])


def cross_evidence(f, fx):
    """独立核查练习原行和证据关系。固定样例不齐应拒收，在线缺证的处理见各岗演算。"""
    from fractions import Fraction
    src = fx['sources']['TWR-01']['rows']
    empty = fx['variants']['T.empty']['set']['rows/t.signal/data']
    assert empty.get('kind')=='verifiedNoTask' and empty.get('scope')=='front-site' and empty.get('complete') is True
    order = src['t.order']
    assert order['track']=='order' and order['audience']==['red'] and order['at']==[725000,1]
    cmd = order['data']
    assert cmd['kind']=='buildOrder' and cmd['owner']=='red' and cmd['task']=='front-site'
    for k,want in [('actor',[-7,1]),('cell',[3,3])]:
        assert cmd.get(k)==want and all(type(t) is int for t in cmd[k]), ('基准命令',k)
    assert cmd['actor']==src['t.crew']['data']['object'] and tuple(cmd['cell']) in count(725)
    past = fx['variants']['T.past']['add']['t.old']
    assert past['at'][0]+1 < fx['inputs']['T1']['from'][0]
    edge = f['edges']['one']
    read = src['t.seen']
    assert read['track']=='sight' and read['audience']==['red'] and read['data']['cell']==[5,1]
    assert edge['when']==read['at']==[772000,1] and edge['operator']=='gt(0)'
    assert edge['field']=='t.seen/data/people' and edge['requires']=='checkReview'
    for tag,n in [('base',read['data'].get('people')),('alt',fx['variants']['T.result']['set']['rows/'+edge['field']])]:
        assert type(n) is int and n>=0 and n==edge[tag+'Value'], ('人数原件',tag)
        assert ('support' if n>0 else 'counter')==edge[tag+'Polarity']
    sup = f['sup']
    trace = f['provenanceProbe']
    task = trace['task']
    run = f['route']['simulated']
    first,second = sup['editions']
    wood = sup['rows'][task['source']]
    assert Fraction(wood['wood'],first['denominator'])==3 and Fraction(wood['wood'],second['denominator'])<2
    assert task['mode']=='simulate' and task['report']==first['report']=='R1'
    assert task['version']==first['ratioRev'] and task['at']==wood['at']
    assert task['input']==run['input']=='ratio=3' and run['reply']=='ratio>=2'
    assert task['assertion']=='比值大于等于 2' and task['support']==['high'] and not task['counter']
    assert run['attempts']==[[0,1,'timeout','notAccepted'],[0,2,'ok','accepted']]
    assert run['distinctReads']==run['localReuse']==1
    key = task['id']+'/0/2'
    assert key=='sim1/0/2' and trace['uses']==[
        ['first','fresh',task['id'],key,'judgeText'],['second','local',task['id'],key,'detailText']]


def exercise():
    """联查共同授权、三线需求、另题账本与调用演算。"""
    from itertools import product
    g,f,e=map(data,('training','commentary','branches'))
    cross_evidence(f,data('fixtures'))
    b=data('overlays')['records']
    assert set(g['binding']['reviewRequires'])==set(f['gates']['both'])=={'confirmed','revealAllowed','contentAllowed','exposureRecorded'}
    assert set(f['gates']['branch'])==set(b['branch']) and {'pathRev','stateRev','branch'}<=set(e['records']['export'])
    assert g['projections']['YV']['options']==['stillHere','hasLeft','unknown']
    assert set(g['records']['gate'])>={'pathRev','stateRev','delivery','attempt_key','round','receipt','phase',*f['gates']['both']}
    for t in ['T1','T2']:
        gate=f['gates'][t]
        p=g['projections'][t]
        assert gate['start']==p['at'] and set(gate['prefix'])==set(p['signals'])
        assert gate['later']==p['after'] and gate['review']==p['review']
    k=e['expect']
    assert k['E02']['slack_ms']==data('evaluation')['expect']['V3']['slack_ms']
    assert k['E01']['hold']==80 and k['E01']['remaining']==[20]*4
    assert k['E04']['over']==60+60-80 and k['E04']['jointAfterReplace']==80-60-20
    lesson=data('fixtures')['lesson']['three']
    for triple in product((0,1),repeat=3):
        total=[sum(col) for col in zip(*(lesson['options'][s][i] for s,i in zip(('front','home','side'),triple)))]
        assert k['E05'][''.join(map(str,triple))]==total
    r=f['route']['arithmeticOnly']
    t=r['receipt']
    w=r['rates']
    assert (t['input']-t['cached'])*w['input']+t['cached']*w['cached']+t['output']*w['output']==int(r['calculated'])*1000==4000
    u=f['sup']['expect']
    assert u['R1']['low']==[] and u['R2']['low']==['w'] and not set(u['work'])&set(u['reuse'])
    print('三线8组，四状态揭晓，跨题证据，教学计价和局部重算',len(u['work']),len(u['reuse']))


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == 'id':
                assert value and value not in self.ids, ('重复标识', value)
                self.ids.add(value)
            if name in ('href', 'src'):
                assert value and not value.startswith(('//','http:', 'https:', 'javascript:')), value
                if not value.startswith(('data:', '#')):
                    assert (P('prototype')/value).is_file(), value
                    self.refs.append(value)


def package(complete):
    keys = {r['条目'] for r in csvrows('trace.csv')}
    headings = re.findall(r'^###\s+(\S+)', P('tests.md').read_text(), re.M)
    assert Counter(k for k in headings if k in keys) == Counter(keys), ('验收卡', headings)
    for r in csvrows('trace.csv'):
        for k in ('设计交付','结论入口'):
            for path in r[k].split('|'):
                assert path in paths and ((not complete and path in paths[46:]) or P(path).is_file()), path
    page = Page()
    page.feed(P('prototype/index.html').read_text())
    assert {P(x).name for x in page.refs} >= {'model.js','map.js','app.js','style.css'}
    assert not re.search(r'@import|url\(\s*.?https?:', P('prototype/style.css').read_text(), re.I)
    names=sorted(P('prototype').iterdir())
    assert {p.name for p in names}=={'model.js','map.js','app.js','style.css','index.html'}
    proof = P('proof/browser.md').read_text()
    # 只认本版对象表，不用过往失败版本的引用替代。
    header='|本次有效对象|SHA-256|'
    assert proof.count(header)==1, '浏览器记录缺当前唯一表头'
    proof=proof.split(header,1)[1].split('\n\n',1)[0]
    current = re.findall(r'^\|(?:原型五件|.proof/walk\.js.)\|\s*' + chr(96)+r'([0-9a-f]{64})'+chr(96),proof,re.M)
    assert len(current)==2, '需唯一的原型和脚本实测摘要'
    assert sha(b''.join(p.name.encode()+b'\0'+p.read_bytes()+b'\0' for p in names)) == current[0],'原型与实走版有差异'
    assert sha(P('proof/walk.js').read_bytes()) == current[1], '走查脚本改变'
    print('验收卡',len(keys),'原型本地文件',page.refs)


def verify(base,complete):
    assert len(set(paths)) == len(paths) == 54
    tasks = P('tasks.md').read_text().split('<!-- SpecFlow:',1)[0]
    spec_hash = 'e416b82e0670ecb1b71a0dbd97e428e3719a9737d23a8f603b41fe2f232402d0'
    assert sha(tasks.replace('- [x] T','- [ ] T').encode()) == spec_hash, '任务正文已变'
    trace()
    front()
    spatial()
    assess()
    exercise()
    if not base:
        package(complete)
    for n in range(1, 5 if base else 6):
        stamp = digest(n)
        print('R'+str(n),stamp)
        if n < 5 or complete:
            record = P('reviews/b%d.md'%n).read_text()
            assert stamp in record and '通过' in record, ('验收版本',n)
    if complete:
        for doc in paths[46:]:
            t = P(doc).read_text()
            assert t.strip() and not P(doc).is_symlink()
            for link in markdown_links(t):
                assert '://' in link or (P(doc).parent/link).exists(),(doc,link)
        for doc in ('reviews/takeover.md','reviews/global.md','reviews/b6.md'):
            t = P(doc).read_text()
            assert stamp in t and '通过' in t,doc
        assert re.findall(r'^- \[x\] (T\d{3}) ',tasks,re.M)==contract['speckit']['tasks']
        print('R6 同版，24 项，6 批，8 个专题自查，接手与全局记录齐备')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--base',action='store_true')
    group.add_argument('--complete',action='store_true')
    args = parser.parse_args()
    verify(args.base,args.complete)
