"""T078 合成接手题的独立验算。只对验收人开放，不载入旧程序。"""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json,runpy
K=Path(__file__).resolve().parent

def load(name):
    return runpy.run_path(str(K/(name+'.py')))

def time_case():
    a=load('11A1')
    fixture=json.loads((K/'11A1.json').read_bytes())
    req=fixture['request']
    raw=json.loads((K.parent/'09-ai-review/bridge.json').read_bytes())
    def only_prefix(p):
        return {key:p[key] for key in ('goal_ms','deadline_ms','inclusive','delivered_ms',
                                        'release_ms','route','travel_ms','guaranteed','evidence')}
    pre=only_prefix(raw['prior'])
    # 不以脱敏正则为权限。先按取值域投影，再取讲解分量。
    for seen in (None,0,1509000,1510000,1512000):
        assert only_prefix(dict(raw['prior'],seen_ms=seen))==pre
    assert 'seen_ms' not in pre and 'after' not in pre
    last=pre['deadline_ms']-(84000+2-1)//2
    ready=max(pre['delivered_ms'],pre['release_ms'],pre['goal_ms'])
    assert req==a['f1']() and (last,ready)==(1518000,1512000)
    project=a['project']
    for hidden in ((),('P07.3',),('P03.2',)):
        v=project(req,hidden=hidden)
        assert v['count']==dict(claims=1,opportunities=1,placements=2-len(hidden),supports=4)
        assert v['ports']==['P03.2','P04.1','P02.3'] and v['initial']==last-ready
    for mask in product((0,1),repeat=5):
        lost={k for k,b in zip(('received','released','passage','route','goal'),mask) if b}
        v=project(req,revoked=lost)
        latest=not lost.intersection(('route','goal'))
        room=latest and not lost.intersection(('released','received'))
        assert ('latest' in v)==latest and ('initial' in v)==(room and 'passage' not in lost)
        assert ('conditional' in v)==(room and 'passage' in lost)
        assert ('eligible' in v)==('initial' in v)
        recovered=project(req,revoked=lost,alternatives=lost)
        assert recovered['initial']==6000
        assert (recovered['supports']!=fixture['view']['base']['supports'])==bool(lost)
        for key in ('claim','query'):
            assert project(req,revoked=lost|{key})=={'state':'UNAVAILABLE'}
    for case,first in [('F1',ready),('T',1522000),('E',1518000),('E+1',1518001)]:
        assert fixture['scenarios'][case]['slack']==last-first
    assert 'slack' not in fixture['scenarios']['U']
    assert raw['after']['arrived_ms']-pre['deadline_ms']==22000
    print('甲',last, last-ready,'32 组撤证及补证，另核主张及查询停用')

def destination():
    """只核获权后的 FG-01 事后题。拒收同一到场回执与原件不合的替换。"""
    src=K.parent/'09-ai-review'
    ticket=json.loads((src/'bridge.json').read_text())
    vectors=json.loads((src/'09C-vectors.json').read_text())
    c3,=[x for x in vectors['responses'] if x['id']=='C3']
    ref,=c3['cells']['arrival']
    proof=c3['proofs'][ref]
    card=(K.parents[2]/'docs/architecture/ai-review/evidence.md').read_text()
    assert '西坡 W、渡口 F、南外路 S、东门 G、内侧 I' in card
    assert '四骑 26:22 到 G 内侧' in card
    assert ticket['clock']=='game-ms' and ticket['match']=='FG-01' and ticket['branch']=='observed'
    source=ticket['after']
    assert source['arrived_ms']==1582000
    def judge(q,can_read,plan,breach):
        # 检查控制按本题已授权的独立位给定。地点与身份的取证在到场许可内完成。
        if not can_read:
            return {}
        base=dict(kind='arrival',target='G/inside',units=ticket['members'],task_root=ticket['task_root'],
                  at_ms=source['arrived_ms'],locator='E08/arrival')
        if q!=base or type(q['at_ms']) is not int:
            return {'state':'CONFLICT'}
        out={'place':'东门内侧','at':q['at_ms']}
        if plan:out['vs_due']=q['at_ms']-ticket['prior']['deadline_ms']
        if breach:out['vs_breach']=q['at_ms']-source['breach_ms']
        return out
    wrong=[dict(proof,**{field:value}) for field,value in (
        ('kind','order'),('target','F'),('target','G'),('target','I'),('target','G/outside'),
        ('units',['a5','a6','a7','a8']),('task_root','FG-01/B/1'),('at_ms',1582001),
        ('at_ms',1582000.0),('locator','E08/start'))]
    for read,plan,breach in product([False,True],repeat=3):
        correct={'place':'东门内侧','at':1582000}
        if plan:correct['vs_due']=22000
        if breach:correct['vs_breach']=12000
        for item in wrong:
            assert judge(item,read,plan,breach)==({'state':'CONFLICT'} if read else {})
            assert judge(proof,read,plan,breach)==(correct if read else {})
    print('甲事后题 东门内侧，8 种许可，80 次错证及恢复')

def research():
    t=load('timing')  # 例一、K45 研究口复用同包时限判据
    f=t['field']
    z=load('scan')  # 整包使用已核双窗凭据的现行入口
    c=t['c45']
    facts=f['ingest'](f['exercise']())
    seed=z['seed'](z['source']()[0])
    base=z['build'](seed)
    masked=f['sample'](facts,{'c':dict(start=None)})
    assert masked['rates']==['3/5','3/5','3/6','1/2']
    assert masked['bounds']==[[-1,10],[3,4]] and len(masked['trials'])==8
    # C 小题中的穷尽是判据，不把 D 的覆盖标志强制转换成它。
    replay=c['ferry_replay']
    assert replay(None,c_full=True)['adoption']==(3,6)
    assert replay(None,c_full=False)['adoption']==(3,5)
    timely=c['adoption']
    window=[(1754000,1758000)]
    assert timely(window,[(1758000,1758001)],True) is None
    assert timely(window,[(1758000,1758000)],True) is True
    assert timely(window,[],True) is False
    for t in (1559999,1560000,1560001):
        edits={i:dict(start=None,started=True) for i in 'cd'}
        edits['e']=dict(arrival=t)
        one=f['sample'](facts,edits)
        y=seed|{'ee':t,'started.c':True,'started.d':True}
        for i in 'cd':
            y['s'+i]=(*seed['s'+i][:3],None)
        table=z['recompute'](seed,y,base)[0]
        assert z['build'](y)==table and z['recompute'](y,seed,table)[0]==base
        seven=table['rates'][0]
        hit=set('bdf')|({'e'} if t<=1560000 else set())
        chosen=set('be')
        obs=Q(len(hit&chosen),2)-Q(len(hit&set('af')),2)
        assert one['rates']==['2/4','2/4',str(len(hit))+'/7',str(obs)]
        assert seven['windows']=='abef' and seven['games']=='1245'
        assert seven['adopt']==seven['presence']==[2,4]
        assert seven['arrival']==[len(hit),7] and seven['delta']==str(obs)
        # 由三项二择一的完整事实重建，不以两个交件相等当独立依据。
        expected=set()
        for flags in product((0,1),repeat=3):
            pos=chosen|{k for k,n in zip('cdg',flags) if n}
            neg=set('abcdefg')-pos
            diff=Q(len(hit&pos),len(pos))-Q(len(hit&neg),len(neg))
            row=''.join(('Y' if i in pos else 'N')+('Y' if i in hit else 'N') for i in 'abcdefg')
            expected.add((row,diff))
        ends=[min(d for _,d in expected),max(d for _,d in expected)]
        for result in (one,seven):
            got={(''.join(v['pairs'][i] for i in 'abcdefg'),Q(v['delta'])) for v in result['trials']}
            assert got==expected and len(result['trials'])==8
            assert result['bounds']==[[x.numerator,x.denominator] for x in ends]
        print('乙',t,one['rates'],[str(x) for x in ends])

def decision():
    lookup=load('11C-trial')
    red=lookup['red']
    revisit=lookup['revisit']
    for fake_up,fake_down,gap in product((False,True),repeat=3):
        actual=red(fake_up,fake_down,gap)
        outcomes=[('发',2 if fake_up else 4),('发',2) if fake_down else ('追',6)]
        if gap:outcomes.append(('发',2))
        score=min(v for _,v in outcomes)-1
        assert [v['choose'] for v in actual['branches'].values()]==[k for k,_ in outcomes]
        assert actual['after_cost']==score and actual['changed']==(not fake_down)
        assert actual['choose']==('先查' if score>2 else '立即发展')
    for t in range(760000,776001):
        assert revisit(t)['timely']==(t<=774000)
        assert (revisit(t)['fresh_query_slack']>=0)==(t<=762000)
        assert revisit(t,available=False)['timely'] is False
    assert revisit(774000,first=None)['timely'] is None
    assert revisit(774001,first=None)['timely'] is False
    print('丙 8 种报告集合、16001 个收报点和等时未判')

if __name__=='__main__':
    time_case()
    destination()
    research()
    decision()
