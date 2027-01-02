"""只读设计向量。--trace 输出每条按章/子句/原子定位，--tree 输出三树入口。"""
from pathlib import Path
import csv, json, sys
from collections import Counter, defaultdict
from hashlib import sha256
N=Path(__file__).resolve().parent
D=N.parent
Q=D/'09-ai-review'
def table(name,root=N):
    with open(root/(name+'.csv'),encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def load(name,root=Q):
    return json.loads((root/(name+'.json')).read_text())
def index(rows,key):
    by={r[key]:r for r in rows}
    assert len(by)==len(rows)
    return by
def emit(flag,*row):
    if flag in sys.argv:
        print(*row,sep='\t')
if not __debug__:
    raise SystemExit('请去掉 -O')
report=load('09F-input')
assert sha256((D.parents[1]/report['source']).read_bytes()).hexdigest()==report['sha256']
s=index(table('09F-sentences',Q),'id')
c=index(table('09F-claims',Q),'claim')
f=index(table('13B1-fields'),'原子')
assert len(f)==64 and set(f)==set(report['atoms'])
l=table('13B1-layers')
levels=index(table('13A1-layers'),'层')
domain={v+str(i) for v in 'ML' for i in range(8)}
assert {r['层'] for r in l}==domain
assert set(levels)==domain|{'K'+str(i) for i in range(8)}
assert len(index(l,'实例键'))==len(l)
assert len(s)==109 and len(c)==349
by_atom=defaultdict(list)
by_id=defaultdict(list)
emit('--trace','章','显示','消费','句','子句','句主体','阶段','原子','原证主体','秒或限定','主题层','原行')
for claim,r in c.items():
    sid=r['sentence']
    a=s[sid]
    assert sid==claim.split('.')[0] and r['unit']==('06b' if claim=='F611.1' else a['unit'])
    by_id[sid].append(r)
    for atom in r['support'].split():
        b=f[atom]
        assert b['主题层'] in domain
        loc=(a['chapter'],a['display_unit'],r['unit'],sid,claim,r['subject'],r['phase'],atom,
             b['证据主体与对象'],b['原字段及游戏时界'],b['主题层'],report['atoms'][atom]['line'])
        by_atom[atom].append(loc)
        emit('--trace',*loc)
for sid,a in s.items():
    assert ''.join(r['segment'] for r in by_id[sid])==a['text'],sid
    assert set(a['atoms'].split())=={k for r in by_id[sid] for k in r['support'].split()}
assert len(by_atom)==64 and len(set(x for v in by_atom.values() for x in v))==795
assert {x[3] for x in by_atom['E11.end']}=={'F103','F215','F313','F611'}
assert len({(x[0],k.split('.')[0]) for k,v in by_atom.items() for x in v})==68
for r in l:
    claim=r['落句']
    assert s[c[claim]['sentence']]['display_unit']==r['显示单元'],claim
    assert c[claim]['support']==r['逐件回查'],claim
    assert all(any(x[4]==claim for x in by_atom[k]) for k in r['逐件回查'].split())
def route(key,claim,atom):
    r=index(l,'实例键')[key]
    if r['落句']!=claim or atom not in r['逐件回查'].split():return None
    return next(x for x in by_atom[atom] if x[4]==claim)
for key,claim,good,bad in [
    ('wood','F502.2','E03.wood','E03.a3'),('capacity','F503.7','E03.a3','E03.wood'),
    ('renew','F218.1','E04.order','E09.attack'),('renew','F218.1','E05.destroy','E04.build'),
    ('castleA','F207.2','E04.build','E04.order'),('start','F409.4','E08.start','E08.accept'),
    ('end','F103.5','E11.end','E11.resign')]:
    assert route(key,claim,good) and not route(key,claim,bad)
assert not route('castleA','F208.1','E04.build')
assert not route('renew','F218.3','E04.order')
print('report 109/349/795, 64 atoms, 68 edges, layer paths',len(l),'negative pairs 9',file=sys.stderr)

# 取原账，勿将两个时间窗合算。
b=report['basis']
w=b['E03.wood']
assert w['open']+sum(w['credits'])-sum(w['debits'])==w['close']==180
reservation=b['E03.reserve']
assert reservation=={'plan':895000,'due':910000,'unpaid':160}
assert reservation['plan'] < 900000 < reservation['due']
assert sum(w['debits'])==240 and w['close']-reservation['unpaid']==20
assert c['F502.1']['support']=='E03.reserve' and '尚未扣账' in c['F502.1']['segment']
assert '到 910 秒才付' not in (N/'13B1.md').read_text()
def width(t):return t[1]-t[0]
def intersect(u,v):return max(0,min(u[1],v[1])-max(u[0],v[0]))
a3,a4,pop=b['E03.a3'],b['E03.a4'],b['E03.pop']
def total(field):return sum(width(u.get(field,[0,0])) for u in [a3,a4])
busy,block,idle,extent=map(total,['busy','blocked','idle','coverage'])
assert busy+block+idle==extent and (busy,block,idle,extent)==(240000,10000,50000,300000)
assert width(pop)==30000 and intersect(a3['blocked'],pop)==10000
assert sum(intersect(u['busy'],pop) for u in [a3,a4])==50000
assert (busy,extent-width(a3['blocked']))==(240000,290000)
assert sum(width(b['E02.reply'][x]) for x in ['a1','a2'])==60000
assert b['E05.destroy'][1]-b['E04.order']==6000
assert b['E04.second']['contact']-b['E04.first']==130000
assert intersect(b['E09.attack'],b['E07.block'])==20000
assert b['E07.receipt']-b['E07.block'][0]==2000
assert set(report['case'])>=set(['delivered_ms','release_ms','goal_ms'])
k=report['case']
def decision(data,prep):
    return data['deadline_ms']-data['travel_ms']-max(data[x+'_ms'] for x in
         ('delivered','release','goal','route_known','route_ready'))-prep
assert [decision(k,p) for p in [0,6000,6001]]==[6000,0,-1]
assert decision(dict(k,delivered_ms=b['E13.delay']),0)==-4000
assert (k['started_ms']-k['delivered_ms'])*len(k['actors'])==112000
assert k['arrived_ms']-k['deadline_ms']==22000
assert k['arrived_ms']-k['breach_ms']==12000
V=load('09E-v1')['vectors']
def response(name):return V[name]['response']['data']
for scenario in 'SCAN_GAP SCAN_UNSCANNED SCAN_INTERRUPTED SCAN_AMBIGUOUS'.split():
    a=response(scenario)
    assert a['response']=='unknown' and a['window_counts']==[0,0]
assert response('BASE')['window_counts']==[0,1]
m=load('10A-wire',D/'10-cross-match')
pages=[pair[1]['data']['matches'] for pair in m['base'][:3]]
matches=[r for page in pages for r in page]
assert list(map(len,pages))==[4,4,1] and sum(r['copies'] for r in matches)==10
assert [r['match'] for r in matches if r['build']=='G2']==['FG-07']
assert m['omit5'][1]['status']==403 and m['omit5'][1]['data'] is None
allowed=[r['match'] for r in matches if r['match']!='FG-05']
assert len(allowed[:4])==len(allowed[4:])==4
print('balance, time, scan and paging OK',file=sys.stderr)

# AC 与原树分别回查。B1 不替代交接或独审。
cases=[r for r in table('acceptance') if 'B1' in r['topic'].split()]
by_group={
'M01':(17,18,19),'M02':(20,),'M03':(21,22,23),'M04':(24,25,33,34),
'M05':(26,28,29,31),'M06':(27,30,32,45),'研究§3':(48,49),
'研究§4':(47,50,51,52,53,54),'研究§5':(55,61,96),'研究§6':(56,),
'练习§2':(57,58,59),'练习§3':(60,),'练习§4':(63,64)}
where={'AC%03d'%v:k for k,vs in by_group.items() for v in vs}
assert set(where)=={r['id'] for r in cases} and len(cases)==37
emit('--cases','题号','设计位置','页','核验级别','动作','期望','拒收','恢复')
for r in cases:
    emit('--cases',r['id'],where[r['id']],*[r[k] for k in ('pages','level','action','expect','negative','recovery')])
points=index(table('ownership'),'点编号')
used={key:r for key,r in points.items() if 'T088' in r['待核专题'].split()}
edges=defaultdict(set)
pairs=0
for r in table('ownership-edges'):
    a,b=r['功能'],r['技术']
    edges[a].add(b)
    edges[b].add(a)
    pairs+=int(a in used or b in used)
emit('--tree','点号','操作','主对象','页面','交接页','范围','原树验法','原行','直接对端')
for point_id,r in used.items():
    assert (set(r['对端编号'].split())-{'-','独立出口'})==edges[point_id],point_id
    emit('--tree',point_id,*[r[x] for x in ('末项','主对象ID','试点关联页','P3交接页','原范围','原树判据','原树行','对端编号')])
print('AC',Counter(r['level'] for r in cases),'tree',Counter(r['树'] for r in used.values()),
      'pairs',pairs,'P3',sum(r['P3专项行']!='-' for r in used.values()),file=sys.stderr)
assert (len(used),pairs)==(668,793)
assert {r['义务ID'] for r in table('basis') if 'B1' in r['责任'].split()}=={
    '13H%03d'%n for n in (26,27,28,41,43,44,54,66,67)}
for edge in table('09F-edges',Q):
    actual={x[3] for key,locs in by_atom.items() if key.split('.')[0]==edge['evidence']
            for x in locs if x[0]==edge['chapter']}
    assert actual==set(edge['sentences'].split())
assert [(r['unit'],r['phase']) for r in by_id['F611']]==[
    ('06b','simulation'),('07c','process'),('07c','reveal')]
assert {x[4] for x in by_atom['E11.end'] if x[3]=='F611'}=={'F611.3'}
for entry in ('wood','capacity'):
    for select,claim,fields in [('wood','F502.2',{'E03.wood','E03.reserve'}),
                                ('capacity','F503.7',{'E03.a3','E03.a4'})]:
        for destination in ('M3','05'):
            history=[('M03',entry),('M04',select)]
            active=index(l,'实例键')[history[-1][1]]
            if destination=='05':
                result=(active['显示单元'],active['落句'])
                assert result==(('05a','F502.2') if select=='wood' else ('05b','F503.7'))
            else:
                result=(active['层'],active['实例键'])
                assert result==('M3',select)
            history.append(result)
            for atom in fields:
                anchor=route(active['实例键'],claim,atom)
                assert anchor[0]=='05' and anchor[10]=='M3'
            history.pop()
            assert history.pop()==('M04',select) and history.pop()==('M03',entry)
print('09F edges, F611, E03 and historical obligations OK',file=sys.stderr)

# 东门交接。校对三份独立定位。渡口是视图选择，不进入到场证据。
from runpy import run_path
state=run_path(str(N/'13A-state.py'))
same,personal=state['same'],state['personal']
frame=state['v']['A']
signals=load('09C-vectors')
obs=index(signals['responses'],'id')
goal=obs['C1']['cells']['plan']
move=obs['C2']['cells']['move']
arrival_key,=obs['C3']['cells']['arrival']
arrival=obs['C3']['proofs'][arrival_key]
gate=obs['C3']['cells']['gate']
assert goal['target']=='G/inside' and goal['arrive_by_ms']==k['deadline_ms'] and goal['inclusive'] is True
assert frame['scene']=='渡口' and frame['field']=='arrived' and frame['clock']=='game-ms'
assert frame['selection']==[name+'@1' for name in k['actors']]
assert move['units']==obs['C1']['cells']['free']['units']==k['actors']
assert (move['task_root'],move['start_route'])==(k['task_root'],'S')
assert (arrival_key,gate)==('proof-arrival',k['breach_ms'])
assert '东门内侧' in c['F411.1']['segment'] and c['F411.1']['support']=='E08.arrive'
assert c['F412.2']['support']=='E08.arrive E09.breach'
assert c['F413.1']['support']=='E06.a E08.arrive'
assert 'G/inside' in f['E06.a']['原字段及游戏时界'] and 'G/inside' in f['E08.arrive']['原字段及游戏时界']
assert 'G/inside' in index(l,'实例键')['arrival']['阅读指引']
def after(ticket,view,deadline,breach,start):
    # 只对已授权、已定版的本题输入核实到。缺某项许可时不传该项。
    if ticket is None:return '停到场'
    anchor={'kind':'arrival','target':'G/inside','units':k['actors'],
            'task_root':k['task_root'],'locator':'E08/arrival','at_ms':k['arrived_ms']}
    if not same(ticket,anchor):return '隔离'
    t=ticket['at_ms']
    if type(view) is not dict or not same(view,dict(frame,scene=view.get('scene'))):return '定位失效'
    if not same(t,view['at']) or view['scene'] not in ('渡口','东门'):return '定位失效'
    def delta(stamp,field):
        if stamp is None:return None
        return t-stamp if same(stamp,k[field]) else '比较原件失配'
    return t,ticket['target'],delta(deadline,'deadline_ms'),delta(breach,'breach_ms'),delta(start,'started_ms')

start_ms=obs['C2']['cells']['start']
due=goal['arrive_by_ms']
for camera in ('渡口','东门'):
    view=dict(frame,scene=camera)
    assert after(arrival,view,due,gate,start_ms)==(1582000,'G/inside',22000,12000,42000)
    assert after(arrival,view,None,gate,None)[2:]==(None,12000,None)
    assert after(arrival,view,due,None,start_ms)[2:]==(22000,None,42000)
    assert after(None,view,due,gate,start_ms)=='停到场'
    for edit in (dict(target='F'),dict(target='G'),dict(target='G/outside'),dict(at_ms=1582000.0),
                 dict(units=k['actors'][:-1]),dict(task_root='FG-01/B/1'),dict(locator='E08/start')):
        assert after(dict(arrival,**edit),view,due,gate,start_ms)=='隔离'
assert after(arrival,dict(frame,field='started'),due,gate,start_ms)=='定位失效'
assert after(arrival,dict(frame,selection=['a9@2']),due,gate,start_ms)=='定位失效'
assert after(arrival,frame,gate,due,start_ms)[2:]==('比较原件失配','比较原件失配',42000)
assert after(arrival,frame,gate,gate,start_ms)[2:]==('比较原件失配',12000,42000)

# 观察、有效送达、时限按用途分取。旧稿把整行当一个字段会误撤有权的余量。
assert signals['source_atoms']=={'E06.d/observation':'E06.seen','E06.d/receipt':'E06.d'}
assert signals['field_rights']['audit-seen']==['seen']
assert c['F402.1']['support']=='E06.seen' and c['F402.2']['support']=='E06.d'
assert '另题审计' in f['E06.seen']['原字段及游戏时界']
assert c['F404.4']['support'].split()==['E06.a','E06.b','E06.c','E06.d']
prefix={x:k[x] for x in ('deadline_ms','travel_ms','delivered_ms','release_ms',
                          'goal_ms','route_known_ms','route_ready_ms')}
assert decision(prefix,0)==6000
def age(observation,receipt):
    if observation is None or receipt is None:return None
    if not same(observation[:2],('risk','game-ms')):return None
    if any(type(x) is not int or x<0 for x in (observation[2],receipt[2])):return None
    if not same(observation[:2],receipt[:2]) or observation[2]>receipt[2]:return None
    return receipt[2]-observation[2]

seen=('risk','game-ms',k['seen_ms'])
sent=('risk','game-ms',prefix['delivered_ms'])
assert age(seen,sent)==2000 and age(None,sent) is age(seen,None) is None
assert age(('closed','game-ms',seen[2]),sent) is None
assert age(('risk','video-ms',seen[2]),sent) is None
def explain(available):
    return decision(available,0) if same(available,prefix) else None
assert explain(prefix)==6000 and explain(dict(prefix,seen_ms=k['seen_ms'])) is None
assert explain({x:y for x,y in prefix.items() if x!='delivered_ms'}) is None
print('F411.1 原址、镜头与分权两差，F402.1/.2 分证与 F404.4 四项讲解已核',file=sys.stderr)

# AC002、AC101 的 M06 交接。键中的槽位标名仅用于本地演算，例 q 独立。
returns=run_path(str(N/'13A2-return.py'))
assert s['F303']['display_unit']=='03b' and s['F303']['chapter']=='03'
assert c['F303.1']['support']==c['F218.1']['support']=='E04.order E05.destroy'
assert s['F218']['chapter']=='02' and '6 秒' in s['F303']['text']
owner=('report','W','教甲','A','本人续读','R1',1,'报告示例槽',1,'03','F303','续读报告')
neighbor=owner[:-3]+('02','F218','续读报告')
other=('knowledge','W','教甲','K3',1,'继续读外路启动窗口')
opened_before={'closed':[], 'self':[owner], 'other':[other]}
def checked(case,observed,expected_open):
    # A2 的比较器只收已校型观测。逐项验来源、目标句和同趟标识再验共同返回条件。
    fields='case anchor bottom layer target details open hit focus eligible readable ring_visible note close bounds panel'
    if type(observed) is not dict or set(observed)!=set(fields.split()):return False
    if not same(observed['case'],case) or not same(observed['anchor'],owner[5:7]+owner[9:11]):
        return False
    if not all(same(observed[field],owner) for field in ('focus','details','hit')):
        return False
    active=observed['open']
    if type(active) is not set or len(active)!=len(expected_open):return False
    if any(not any(same(item,want) for item in active) for want in expected_open):return False
    for rect in (observed['bounds'],observed['panel']):
        if type(rect) is not tuple or len(rect)!=4 or any(type(n) is not int for n in rect):
            return False
    return returns['accepts'](case,observed,owner,expected_open)

bad_returns=0
for vw,vh in ((390,844),(1440,900)):
    for before,opened in opened_before.items():
        case=(vw,'report',before)
        allowed=[neighbor,other,owner]
        outcome,focus,expanded=personal(owner,opened,allowed,True)
        wanted={owner,other} if before=='other' else {owner}
        assert outcome=='RESTORE' and focus==owner and expanded==wanted
        back=dict(case=case,anchor=('R1',1,'03','F303'),bottom=returns['bottom'],
                  layer='S02',target='M06',details=owner,open=expanded,hit=owner,focus=focus,
                  eligible=True,readable=True,ring_visible=True,note='',close=returns['bottom'],
                  bounds=(24,124,300,166),panel=(12,80,vw-12,vh-80))
        assert checked(case,back,wanted)
        assert not checked(case,{k:v for k,v in back.items() if k!='open'},wanted)
        for change in (dict(open=expanded-{owner}),dict(open={neighbor}),dict(focus=neighbor),
                       dict(hit=other),dict(details=neighbor),dict(readable=False),dict(note='草稿'),
                       dict(anchor=('R1',1,'02','F218')),dict(anchor=('R1',True,'03','F303')),
                       dict(anchor=('R1',1,'03','F303.1')),dict(bounds=(24,True,300,166)),
                       dict(bounds=(24,124,vw-11,166)),dict(ring_visible=False),
                       dict(case=(float(vw),'report',before)),
                       dict(case=(vw,'report','self' if before!='self' else 'other')),
                       dict(close=('W01','G1','斥候','资料范围与设置'))):
            assert not checked(case,dict(back,**change),wanted)
            bad_returns+=1
        assert personal(owner,expanded,list(reversed(allowed)),True)==('RESTORE',owner,wanted)
        assert personal(owner,expanded,[neighbor,other],True)==('TITLE','list',set())
        assert personal(owner,expanded,allowed,False)==('UNAVAILABLE',None,set())
        assert personal(owner,expanded,[owner,owner,other],True)==('TITLE','list',set())
        assert personal(owner,expanded,[owner,neighbor],True)==('RESTORE',owner,{owner})
assert bad_returns==96
print('S02→M06 纸面两宽三前态，联合判定拒绝',bad_returns,'个变体，待同趟实走',file=sys.stderr)

