"""T096。用 009 原样本对照四入口交接演算。不是运行适配器。"""
from itertools import product
from pathlib import Path
from collections import Counter
from copy import deepcopy
import json,csv,runpy
N=Path(__file__).resolve().parent
D=N.parent
def rows(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))

def split():
    a=rows(N/'acceptance.csv')
    b=[r for r in a if any(t.startswith('B') for t in r['topic'].split())]
    joint=[r for r in b if r['topic'].count('B')>=2]
    cross=[r for r in a if len({p[0] for p in r['pages'].split()}-{'S'})>=2]
    assert (len(a),len(b),len(joint),len(cross))==(110,85,24,56)
    assert all(i in cross for i in joint)
    assert [sum(i['level']=='操作' for i in items) for items in (b,joint,cross)]==[58,17,39]
    assert Counter(i['topic'].count('B') for i in cross)=={0:20,1:12,2:18,3:4,4:2}
    assert [sum(k in i['topic'].split() for i in b) for k in ('B1','B2','B3','B4')]==[37,19,35,26]
    print('85 题由模块负责，24 题共担。跨模块页 56 题含操作 39、契约 17')

def study():
    # 用限制版七窗重算 AC054。仅有初始标签，不能偷偷打开更细的实启轨。
    table=rows(D.parents[1]/'outputs/design-pilot/kpx-01/12/0002/out/opportunities.csv')
    assert len(table)==7
    keys=[(r['match'],r['opportunity']) for r in table]
    assert len(set(keys))==7
    def cut(extra):
        retained=[r for r in table if (-int(r['ready_rel_s'])-int(r['outer_s']))*1000>=extra]
        old=[r['adopt'] for r in retained]
        new=['unknown' if extra>0 and k=='yes' else k for k in old]
        def frac(v):
            den=v.count('yes')+v.count('no')
            return (v.count('yes'),den) if den else None
        return ([r['match'][-2:]+r['opportunity'] for r in retained],frac(old),frac(new))
    assert cut(0)[1:]==((4,6),(4,6))
    assert cut(6001)==cut(7000)==(['02A','03A','04A','05A'],(3,4),(0,1))
    assert cut(7001)==(['02A','03A','04A'],(3,3),None)
    print('AC054 仅标签的试算，6001、7000 边界仍有一个否，7001 旧 3/3，新分母空')

def compare_members():
    # AC052 的三个快照先核读入条件，不能仅看相同的两项比值。
    from fractions import Fraction
    src=json.loads((D/'10-cross-match/research.json').read_text())['cases']
    def data(k):
        return src[k]['response']['data']
    for k,outcome,delta in [('late',[3,5],[-1,3]),('omit5',[2,5],[2,3]),('gap',[3,6],[-1,3])]:
        doc=data(k)
        parts=doc['rows']
        a,=[r for r in parts if r['source']=='a']
        assert a['receipt_ms']==1512000 and a['free_ms']==(1522000 if k=='late' else 1512000)
        assert doc['branch']==('test' if k=='late' else 'observed')
        assert {r['source'] for r in parts}==set('abcdeg' if k=='omit5' else 'abcdefg')
        assert a['scan']=={'late':'na','gap':'gap','omit5':'full'}[k]
        assert a['adopt']=={'late':'na','gap':'unknown','omit5':'no'}[k]
        eligible=[r for r in parts if r['eligible'] is True]
        assert all(r['eligible'] is not None for r in parts)
        chosen=[r for r in eligible if r['adopt'] in ('yes','no')]
        by_game={r['match']:{w['adopt'] for w in eligible if w['match']==r['match']} for r in eligible}
        app=[sum('yes' in vs for vs in by_game.values()),sum('yes' in vs or vs=={'no'} for vs in by_game.values())]
        def arrival(group):
            known=[r['on_time'] for r in group if r['on_time'] is not None]
            return [sum(known),len(known)]
        yes,no=(arrival([r for r in chosen if r['adopt']==t]) for t in ('yes','no'))
        s=doc['score']
        assert app==s['appearance']==[3,4]
        assert [sum(r['adopt']=='yes' for r in chosen),len(chosen)]==s['adoption']==[4,5]
        assert arrival(eligible)==s['arrival']==outcome
        assert Fraction(*yes)-Fraction(*no)==Fraction(*s['delta'])==Fraction(*delta)
    print('AC052 同两率，三种分母成员和来源条件分别核实')

def transfer():
    # 按上游身份回查，不能用手选场景描述覆盖到场地址。
    source=json.loads((D/'09-ai-review/09C-vectors.json').read_bytes())
    samples={r['id']:r for r in source['responses']}
    prior=samples['C1']['cells']['plan']
    event,=samples['C3']['cells']['arrival']
    fact=samples['C3']['proofs'][event]
    view=json.loads((N/'13A-state.json').read_bytes())['A']
    breach=json.loads((D/'09-ai-review/bridge.json').read_bytes())['after']['breach_ms']
    def confirm(row,where=view):
        return (row['kind']=='arrival' and row['locator']=='E08/arrival'
                and where['ref']['kind']=='Event' and where['ref']['id']=='E08'
                and type(where['ref']['revision']) is int and where['ref']['revision']==1
                and row['target']==prior['target']=='G/inside'
                and row['task_root']+'/S'==where['question']=='FG-01/A/1/S'
                and row['units']==['a9','a10','a11','a12']
                and [u+'@1' for u in row['units']]==where['selection']
                and where['clock']=='game-ms' and where['branch']=='observed'
                and type(where['at']) is type(row['at_ms']) is int and row['at_ms']==where['at']==1582000)
    assert view['scene']=='渡口' and view['field']=='arrived' and confirm(fact)
    for key,value in [('target','F'),('units',fact['units'][:-1]),('at_ms',1582000.0)]:
        assert not confirm({**fact,key:value})
    for patch in [dict(clock='wall-ms'),dict(branch='test'),dict(ref={**view['ref'],'revision':True})]:
        assert not confirm(fact,{**view,**patch})
    assert (fact['at_ms']-prior['arrive_by_ms'],fact['at_ms']-breach)==(22000,12000)
    print('E08 东门内侧。晚交接 22 秒、晚破口 12 秒。错址、少一骑、时点错型不接')

    personal=runpy.run_path(str(N/'13A-state.py'))['personal']
    # 以五类合成键核选中行。完整练习须另经交卷、确认和揭晓。
    rows=[(k,1,'continue') for k in ['report','knowledge','exercise','plan','branch']]
    for i,row in enumerate(rows):
        other=rows[i-1]
        for opened in [[],[row],[other]]:
            status,key,expanded=personal(row,opened,rows[::-1],True)
            assert status=='RESTORE' and key is row and expanded==set(opened+[row])
            assert all(type(p[1]) is int for p in expanded)
            for replacement in [[],[(row[0],True,row[2])],[(row[0],2,row[2])],[row,row]]:
                listing=[r for r in rows if r!=row]+replacement
                assert personal(row,opened,listing,True)==('TITLE','learning' if i==2 else 'list',set())
            for auth in [False,None,1]:
                assert personal(row,opened,rows,auth)==('UNAVAILABLE',None,set())
    print('S02 五类三前态，同键重排仍开原行。消失、改型、改版、重号、失权、权不明与伪真分验')

def ec_changes(src,upstream):
    # 本题除被改字段外全部按原件。列出预期后再交上游，拒收与分母空分开。
    baseline=deepcopy(src)
    def trial(index,patch,er1):
        for era in ['ER1','ER2']:
            batch=deepcopy(src)
            batch['rows'][index-1].update(patch)
            try:answer=upstream(batch,rule=era)
            except ValueError as exc:
                assert er1 is None and str(exc) in ['invalid point','order conflict','empty scan conflict','scan'],exc
            else:
                assert er1 is not None,(index,patch)
                score=answer['score']
                assert score['adoption']==(er1 if era=='ER1' else [0,0])
                assert score['arrival']==([2,3] if era=='ER1' else [0,0])
    for scan in [True,False]:
        for start in [99998,99999,True,110000.0]:
            trial(6,dict(start=start,work_closed=scan),None)
        for start in [100000,110000,110001,111000,None]:
            rate=[2,2] if start in [100000,110000] else [1,2] if scan else [1,1]
            trial(6,dict(start=start,work_closed=scan),rate)
        for field,at in product(['building_done','first_work','delivered','tech_done'],[110000,110001]):
            conflict=scan and field!='tech_done' and at<=110000
            trial(5,{field:at,'work_closed':scan},None if conflict else [1,3] if scan else [1,2])
    trial(5,dict(work_closed=1),None)
    assert baseline==src
    print('EC-05/06 合法全扫、缺扫与矛盾，35 组 × 2 版，含等、越界、缺值、并行、错型')

def economy():
    src=json.loads((D/'09-ai-review/economy.json').read_text())
    upstream=runpy.run_path(str(D/'10-cross-match/economics.py'))['cohort']
    assert src['build']=='EC1' and src['fact']=='EF1' and src['rules']=='ER1'
    p=src['plan']
    t=p['decision']
    assert t==100000 and p['deadline']==145000
    def assess(rec,second):
        # 假设比较不改原始研究包。只对本题一笔交存、独立技术及同刻先后未知求值。
        margin=p['wood']-p['held']-p['price']
        when=rec['deposit_ms']
        net=margin+p['deposit'] if when<t else margin if when>t else None
        work=(sum if rec['slots']==1 else max)([p['research_ms'][0],second])
        finish=t+max(work,p['build_ms'])+p['train_ms']
        if finish>p['deadline'] or (net is not None and net<0):valid=False
        else:valid=None if net is None else True
        return net,finish,valid
    baseline=deepcopy(src)
    assert [r['game'] for r in src['rows']]==['EC-0'+str(i) for i in range(1,7)]
    for era,value in [('ER1',30000),('ER2',36000)]:
        study=upstream(deepcopy(src),rule=era)
        entered=[]
        for r,f in zip(src['rows'],study['rows'],strict=True):
            net,first,valid=assess(r,value)
            assert f['match']==r['game'] and f['eligible'] is valid
            assert net==f['free_wood_less_price'] and first==f['earliest_ms']
            if valid:entered.append(r)
        assert [r['game'] for r in entered]==(['EC-01','EC-05','EC-06'] if era=='ER1' else [])
        starts=[]
        for rec in entered:
            start=rec['start']
            if start is not None and t<=start<=110000:starts.append(True)
            elif rec['work_closed'] is True:starts.append(False)
        arrivals=[r['delivered']<=145000 for r in entered if r['delivered'] is not None]
        measures=[[sum(g),len(g)] for g in (starts,arrivals)]
        assert measures==[study['score']['adoption'],study['score']['arrival']]
        assert measures==([[1,2],[2,3]] if era=='ER1' else [[0,0],[0,0]])
    r=src['rows'][0]
    assert [r[k] for k in ('order','start','building_done','tech_done','first_work','delivered')]==[100000,101000,126000,130000,130000,140000]
    for arrival,slots,second in product((99999,100000,100001),(1,2),(30000,35000,35001,36000)):
        net,first,valid=assess(dict(r,deposit_ms=arrival,slots=slots),second)
        assert net=={99999:10,100000:None,100001:-20}[arrival]
        expected_end=110000+second+(20000 if slots==1 else 0)
        assert first==expected_end
        assert valid is (False if slots==1 or second>35000 or arrival>t else True if arrival<t else None)
    ec_changes(src,upstream)
    assert src==baseline
    print('AC060～061 原六局、两版和 24 次独立扰动。ER1 采用 1/2、按期 2/3。ER2 两项都无分母，实绩不改')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('请启用断言')
    split()
    study()
    compare_members()
    transfer()
    economy()
