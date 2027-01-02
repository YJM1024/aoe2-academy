"""009 r1 · T084。仅复算已登记合成题与界面读表，不接收生产请求。"""
import csv
import json
import re
import runpy
from pathlib import Path
from graphlib import TopologicalSorter, CycleError

here = Path(__file__).resolve().parent
nine, ten = here.parent / '09-ai-review', here.parent / '10-cross-match'
eleven, twelve = here.parent / '11-knowledge', here.parent / '12-wiki-data'


def table(path):
    with path.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert rows and all(None not in row and None not in row.values() for row in rows)
    return rows


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def index(rows, key):
    result = {row[key]: row for row in rows}
    assert len(rows) == len(result)
    return result


def inputs():
    ac = index(table(here / 'acceptance.csv'), 'id')
    pages = index(table(here / '13A1-pages.csv'), '页')
    old = index(table(here / 'ownership-pages.csv'), '历史页号')
    assert pages.keys() == old.keys() and len(pages) == 24
    body = (here / '13A1.md').read_text(encoding='utf-8')
    for path in re.findall(r'\]\(([^)#]+)', body):
        assert (here / path).is_file(), path
    for p, row in pages.items():
        assert row['任务'] == old[p]['任务'] and all(row.values())
        for case in row['用例'].split():
            assert p in ac[case]['pages'].split(), (p, case)
    assigned = {k for k, row in ac.items() if 'A1' in row['topic'].split()}
    duties = {r['义务ID'] for r in table(here / 'basis.csv') if r['责任'] == 'A1'}
    assert len(assigned) == 8 and len(duties) == 6
    for k in assigned | duties:
        assert k in body, k
    print('义务', *sorted(duties), '验收', *sorted(assigned))

    layers = index(table(here / '13A1-layers.csv'), '层')
    match = index(table(nine / '09C-map.csv'), 'key')
    activation = index(table(eleven / '11C1-activation.csv'), '地址')
    assert set(layers) == {t + str(i) for t in 'MLK' for i in range(8)}
    for name, row in layers.items():
        q, k, consumer = row['生产题'], row['取值键'], row['消费定位']
        if name[0] == 'K':
            suffix = ['01', '23', '45', '67'][int(name[1]) // 2]
            assert q in index(table(eleven / f'11C1-K{suffix}.csv'), '维度')
            assert k in index(table(eleven / f'11C2-K{suffix}.csv'), '键')
            assert k in activation[consumer]['全部候选'].split() and q == 'q.' + k
        else:
            r = match[k]
            assert q == r['producer'] and r['revision'] == ('r7' if name[0] == 'M' else 'r8')
            assert consumer in [c.split('@')[0] for c in r['consumers_at_chapters_line'].split()]
    print('两表 20+4 页，16 个双塔问题及 8 个知识问题与上游定义、消费者一致')

def ferry():
    bridge = load(nine / 'bridge.json')
    shared = load(here / '13A-state.json')
    a, t = shared['A'], {**shared['A'], **shared['Tdiff']}
    assert [a[k] for k in ('match', 'build', 'question', 'branch', 'clock')] == [
        bridge[k] for k in ('match', 'build', 'question', 'branch', 'clock')]
    assert [a['versions'][k] for k in ('facts', 'analysis', 'definition', 'report')] == bridge['revisions']
    assert a['selection'] == [m+'@1' for m in bridge['members']]
    assert a['scene'] == '渡口' and a['pov'] == '赛后' and a['track'] == bridge['actor']
    prior, after = bridge['prior'], bridge['after']
    assert a['at'] == after['arrived_ms'] and a['field'] == 'arrived'
    assert t['at'] == after['started_ms'] and t['field'] == 'started'
    assert [after[k+'_ms'] for k in ('ordered', 'accepted', 'started')] == [1540000]*3
    assert [a['at']-end for end in (prior['deadline_ms'], after['breach_ms'])] == [22000,12000]
    k = load(eleven / '11A1.json')
    ask, result = k['request'], k['view']['base']
    assert ask['request_key'] == 'W/F1/time/1' and ask['context']['reveal'] is False
    assert len(result['ports']) == 3 and len(set(result['supports'])) == 4
    assert result['count'] == dict(claims=1, opportunities=1, placements=2, supports=4)
    # 只在本教学题的已知路况、四骑同速、含等、无额外准备前提下。
    def margin(distance=84, receipt=1512000, proposal=None, through=False):
        duration = (distance*1000+1)//2
        latest = prior['deadline_ms'] - duration
        ready = None if receipt is None else max(1512000, receipt, prior['release_ms'])
        initial = None if ready is None else latest-ready
        if proposal is None:
            return initial, None, None
        if ready is None or proposal < ready:
            return initial, '重选', None
        return initial, latest-proposal, proposal+duration if through or proposal <= latest else None
    initial = margin(receipt=prior['delivered_ms'])[0]
    assert initial == result['initial'] == 6000
    assert result['latest'] == 1518000 == prior['deadline_ms']-prior['travel_ms']
    assert margin(proposal=1518000) == (6000,0,1560000)
    assert margin(proposal=1518001) == (6000,-1,None)
    assert margin(proposal=1522000) == (6000,-4000,None)
    assert margin(proposal=1522000, through=True) == (6000,-4000,1564000)
    assert margin(receipt=1522000, proposal=1518000) == (-4000,'重选',None)
    assert [margin(receipt=n)[0] for n in (1518000,1518001,None)] == [0,-1,None]
    assert margin(distance=100)[0] == -2000 and bridge == load(nine / 'bridge.json')
    print('AC003/106 原局与 A、T 相符。初余 6000，临界 0→−1，G2 −2000，原局不变')

def arrival_proof():
    # 只检验登记的同版同窗题。新修订必须另取证，不把下述常量当成其他任务的判据。
    vectors = load(nine / '09C-vectors.json')
    common = vectors['common']
    q = index(vectors['requests'],'id')
    r = index(vectors['responses'],'id')
    c1,c2,c3 = [r[i]['cells'] for i in ('C1','C2','C3')]
    a = load(here / '13A-state.json')['A']
    alias = load(nine / 'bridge.json')
    for key, field in zip(('fact','tactic','definition','report'),('facts','analysis','definition','report')):
        assert common[key] == a['versions'][field]
    assert [common[i] for i in ['game','build','side','clock','question','branch']] == [
        a[i] for i in ['match','build','slot','clock','question','branch']]
    assert q['C1']['cut_ms']==1512000 and q['C1']['same_tick']=='after_receipt'
    assert q['C3']['cut_ms']==1590000 and a['cutoff']==1680000
    assert c1['plan']['target']==c1['cost']['target']=='G/inside'
    assert c2['move']['start_route']=='S' and c1['cost']['near_via']==['W','F','G']
    assert c3['arrival']==['proof-arrival']
    proof = r['C3']['proofs'][c3['arrival'][0]]
    required = dict(kind='arrival', locator='E08/arrival', target='G/inside',
                    units=alias['members'],task_root=alias['task_root'],at_ms=a['at'])
    assert proof==required and common['task_root']==proof['task_root']==c2['move']['task_root']
    assert common['units']==proof['units']==c2['move']['units']
    claims = index(table(nine/'09F-claims.csv'),'claim')
    assert claims['F411.1']['support']=='E08.arrive'
    for row, ref in [('F413.1','E06.a'), ('F412.2','E09.breach')]:
        assert set(claims[row]['support'].split())=={'E08.arrive',ref}
    assert '26:22 实到东门内侧' in (eleven/'11D1.md').read_text(encoding='utf8')
    assert '26:22 到达东门内侧' in (here/'13A1.md').read_text(encoding='utf8')

    # 比较项以各自实读集合判。仅改观察点不改到场证据。这里只取允许逐项交付的读口。
    assert vectors['support']['duration']==['arrival','start']
    assert vectors['support']['arrival_delta']==['arrival','plan']
    assert vectors['support']['breach_delta']==['arrival','gate']
    # 这里实启来自独立有效的 T，page 只核到场 A，不据此恢复错误帧。
    def facts(row=proof, missing=(), page=a):
        out = {}
        if 'start' not in missing:
            out['实启']=c2['start']
        if (row!=required or type(row['at_ms']) is not int or 'arrival' in missing or
                page['selection']!=[x+'@1' for x in row['units']]):
            return out
        out['到场']=row['at_ms']
        if 'place' not in missing:
            out['地点']=row['target']
        for label,ref,value in [('交接差','plan',c1['plan']['arrive_by_ms']),
                                ('破口差','gate',c3['gate']),('实隔','start',c2['start'])]:
            if ref not in missing:
                out[label]=row['at_ms']-value
        return out

    full = dict(实启=1540000,到场=1582000,地点='G/inside',交接差=22000,破口差=12000,实隔=42000)
    assert full==facts()==facts(page=dict(a,scene='西坡'))
    for key,label in [('plan','交接差'),('gate','破口差'),('place','地点')]:
        assert facts(missing=[key])=={k:v for k,v in full.items() if k!=label}
    assert facts(missing=['start'])=={k:v for k,v in full.items() if k not in ('实启','实隔')}
    assert facts(missing=['place','plan','gate'])==dict(实启=1540000,到场=1582000,实隔=42000)
    assert facts(missing=['arrival'])==dict(实启=1540000)
    for diff in (dict(target='F'),dict(target='G'),dict(target='G/outside'),dict(task_root='FG-01/B/1'),
                 dict(locator='E08/start'),dict(at_ms=1582001),dict(at_ms=1582000.0),dict(units=proof['units'][:3])):
        assert facts(dict(proof,**diff))==dict(实启=1540000)
    assert facts(page=dict(a,selection=['a9@2']+a['selection'][1:]))==dict(实启=1540000)
    assert facts()==full
    print('AC003/106 计划与实到 G/inside。错址等八类替换、错代、独撤、恢复分查，两差 22000 和 12000')

    base = load(eleven/'11A1.json')['view']['base']
    assert base['ports']==['P03.2','P04.1','P02.3']
    assert set(base['supports'])=={'Evidence/'+name+'@1' for name in ('received','released','route','goal')}
    msg = c1['msg'][0]
    # 同一信号由本题绑定。时限不消费 seen、正文、近路。审计另有许可，不能以正文代收报。
    def answers(observed=c1['seen'], receipt=msg, audit_same=True):
        when=receipt.get('delivered_ms')
        if (type(when) is not int or not 0<=when<=q['C1']['cut_ms'] or receipt.get('signal')!='risk'
                or receipt.get('valid') is not True):
            return None,None
        ready=max(c1['free']['release_ms'],when,c1['cost']['route_ready_ms'])
        left=c1['plan']['arrive_by_ms']-c1['route'][0]-ready
        audit=when-observed if audit_same is True and type(observed) is int and 0<=observed<when else None
        return (left if receipt.get('earliest_verified') is True else None),audit
    assert answers()==(base['initial'],2000)
    assert answers(receipt=dict(msg,earliest_verified=False))==(None,2000)
    assert answers(observed=None)==answers(audit_same=False)==answers(observed=1512001)==(6000,None)
    assert answers(observed=1509000)==(6000,3000)
    assert answers(receipt={k:v for k,v in msg.items() if k not in ('riders','observed_side','direction')})==answers()
    for bad in [{},{'riders':3,'direction':'F'},dict(msg,signal='other'),dict(msg,valid=False),dict(msg,delivered_ms=1512001)]:
        assert answers(receipt=bad)==(None,None)
    print('AC003 三口四证。只撤观察或变信号关联，审计差停而 6000 仍在。原题失去有效送达则停')


def personal_routes():
    # 接手演算调用共同定位判据。真实前后退、输入、遮挡及焦点须另做双宽实测。
    personal = runpy.run_path(str(here/'13A-state.py'))['personal']
    policy = (here/'13A2-S.md').read_text(encoding='utf8')
    steps = {'knowledge':('K01','47'),'report':('M06','69'),'exercise':('K04','71'),
             'plan':('B01','73'),'branch':('B01','74')}
    pages = index(table(here/'13A1-pages.csv'),'页')
    row = pages['S02']
    record = {}
    for name,(page,kind) in steps.items():
        [line]=[s.split('|')[1:-1] for s in policy.splitlines() if s.startswith('|'+name+'|')]
        assert line[2]==page and kind in line[3]
        assert page in row['用户操作与交付'] and 'S02' in pages[page]['回到来处']
        if name=='branch':
            assert 'B02' in line[4] and '74' in pages['B01']['须选对象及生产口']
        record[name]=(name,1,line[1],kind+'#one',page)
    total=0
    for name,key in record.items():
        # 不同记录同标题、动作、修订和目标页。只换稳定号，错误地用按钮文字将选中邻行。
        neighbor=key[:3]+(key[3]+'-other',key[4])
        rows=[neighbor]+list(record.values())
        for before in [set(),{key},{neighbor}]:
            for ordered in [rows,rows[::-1]]:
                state,focus,details=personal(key,before,ordered,True)
                assert (state,focus)==('RESTORE',key) and key in details
                assert (neighbor in details)==(neighbor in before)
                total+=1
            assert personal(key,before,rows,False)==('UNAVAILABLE',None,set())
            expected='learning' if name=='exercise' else 'list'
            assert personal(key,before,[p for p in rows if p!=key],True)==('TITLE',expected,set())
    print('AC002/101 S02 五种来处 × 三前态 × 正倒序',total,'组。拒同名代回、撤记录及失权')


def studies():
    data = load(ten / 'research.json')['cases']['baseline']['response']['data']
    rows = data['rows']
    def score(values):
        return [values.count(True), len(values)-values.count(None)]

    assert len(rows) == 7 and len({r['match'] for r in rows}) == 6
    assert all(r['eligible'] is True for r in rows)
    groups = {}
    for r in rows:
        groups.setdefault(r['match'], []).append(r['adopt'])
    by_game = [True if 'yes' in v else False if set(v) == {'no'} else None for v in groups.values()]
    assert score(by_game) == data['score']['appearance'] == [3,5]
    adopted = [{'yes':True,'no':False,'unknown':None}[r['adopt']] for r in rows]
    assert score(adopted) == data['score']['adoption'] == [4,6]
    assert score([r['on_time'] for r in rows]) == data['score']['arrival'] == [3,6]
    c = index(rows,'source')['c']
    assert (c['match'], c['window'], c['start_ms'], c['arrival_ms']-c['deadline_ms']) == ('FG-02',2,1758000,3000)
    assert c['start_ms'] == c['latest_ms']
    # 只剩到场，不能用终点补这次采用。
    assert score([None if r['source']=='c' else v for r,v in zip(rows,adopted)]) == [3,5]
    print('AC003 异局七窗，采用 4/6，出现 3/5，到达 3/6。遮 c 采用证据后 3/5')


def wiki():
    window = load(twelve / '12F-window.json')['teaching']['case-rule']
    calls = load(twelve / '12F-cases.json')
    for offset in (0,6):
        q, p = zip(*[(x['request'], x['expect']) for x in calls[offset:offset+4]])
        assert all(x['status']=='ok' for x in p)
        assert q[1]['ref'] in p[0]['data']['facts']['candidates']
        assert q[2]['ref'] in p[1]['data']['cases']
        assert q[2]['query']['origin'] == p[1]['return_key']
        assert q[3]['query']['key'] == p[2]['return_key']
        assert p[3]['position']['scroll'] == 13 and p[3]['position']['query'] == '外圈'
        assert p[3]['position']['field'] == 'duration'
        target = q[2]['scopes'][0]
        keys = ('subject','generation','map','track','perspective','at_ms','cutoff_ms','build')
        def matches(t):
            return all(t[k] == window[k] for k in keys)
        assert matches(target) and target['generation'] == 2
        assert not matches(dict(target,generation=1))
        assert not matches(dict(target,subject=dict(target['subject'],id='a9')))
        assert p[2]['data']['limitations'] == ['blind','no_action_inferred']
    assert [calls[i]['expect']['status'] for i in (4,5,10)] == ['unavailable','unavailable','refresh_scope']
    print('AC004 两次四步回位，撤权及陈旧 3 项；拒跨代和跨身份套例')

def routes():
    # 这组表只描述页面结构与验收动作，不模拟授权服务。
    ac = index(table(here / 'acceptance.csv'),'id')
    roots = {'M01':'选局','W01':'定版','K01':'选题','B01':'手建'}
    assert set(roots) < set(ac['AC001']['pages'].split())
    tasks = {'S01','S02','S03','S04'}
    assert set(roots) | tasks == set(ac['AC002']['pages'].split())
    # 按 A2 清单核 16 个不同入口。只查题设与返回逻辑，尺寸和真实控件另验。
    checks = {
        'M01': ('FG-01','报告','题三','来源'),
        'W01': ('斥候','知识条目','题三','原码'),
        'K01': ('时限','练习','题三','适用范围'),
        'B01': ('赛制','计划','题三','赛制出处')
    }
    lines = (here/'13A2.md').read_text(encoding='utf8').splitlines()
    def close(frame, account='甲', visible=True, focus=True):
        if frame[1] != account:
            return '安全入口'
        if not visible:
            return '合法列表标题'
        return frame if focus else '同对象标题'
    for root in roots:
        cells = [l.split('|')[2:-1] for l in lines if l.startswith('|'+root+'|') and '预览题三' in l]
        assert len(cells) == 1 and len(cells[0]) == 4
        for i, task in enumerate(sorted(tasks)):
            assert checks[root][i] in cells[0][i]
            context = (root,'甲','W','原筛选','原排序',task,'触发点')
            assert close(context) == context
            assert close(context,account='乙') == '安全入口'
            assert close(context,visible=False) == '合法列表标题'
            assert close(context,focus=False) == '同对象标题'
    print('AC001/002 冷开 4 个入口，16 项核对 A2 用例，另查切号、撤目标、控件失效')

    # AC005 题设为严格早于。反馈缺失时 A 保持待核。
    def joint(a, b=152000):
        return False if b >= 155000 else None if a is None else a < 160000
    assert [joint(a) for a in (162000,None,159500,160000)] == [False,None,True,False]
    registered = {('甲','一房'),('乙','二房'),('乙','一房')}
    confirmed = {('甲','一房'),('乙','二房')}
    assert confirmed != registered
    confirmed.add(('乙','一房'))
    assert confirmed == registered and len({p for p,_ in confirmed}) == 2
    print('AC005 反馈缺失及严格截止；另题跨房 2 份原答 3 次确认')

    # AC006 独立 F7 单挑预算与 F8 选样不得混接。
    def headroom(allocations):
        return 100-sum({root:value for root,value in allocations}.values())
    a = ('一线',60)
    b = ('二线',50)
    assert [headroom(items) for items in [[a,b],[a,a,b],[a],[b]]] == [-10,-10,40,50]
    assert [max(0,min(10,12)-max(0,t)) for t in [9,10]] == [1,0]
    controls = {'甲正席':'甲','甲兼席':'甲'}
    assert len(set(controls.values())) == 1
    sample = ['阵容','位置','画面','合','合','合','转']
    def comparable(entries):
        cases = [s for s in entries if s in ('合','转')]
        return (cases.count('合'),len(cases)) if cases else None
    assert comparable(sample) == (3,4)
    sample.remove('合')
    assert comparable(sample) == (2,3) and comparable(sample[:3]) is None
    print('AC006 同人多席和重复显示不增重；同支缺 10，分支余 40/50；异题选样 3/4→2/3')

def appeals():
    claims = index(table(nine / '09F-claims.csv'),'claim')
    assert claims['F218.1']['support'].split() == ['E04.order','E05.destroy']
    assert claims['F218.1']['unit'] == '02d'
    assert claims['F404.2']['support'] == 'E06.b'
    assert set(claims['F404.4']['support'].split()) == {'E06.'+s for s in 'abcd'}
    # 本题实际读边的最小截面。独立原估时与规则核验的依据分开。
    graph = {'子规则':{'G1母件'}, 'T1.06':{'子规则','E06.b','收报','目标','释放'},
             'K02时限':{'T1.06'}, 'M06核验':{'T1.06'}, '原估时':{'E06.b'}}
    def impacted(missing):
        stopped = {missing}
        for k in TopologicalSorter(graph).static_order():
            if graph.get(k,set()) & stopped:
                stopped.add(k)
        return stopped
    assert impacted('子规则') == {'子规则','T1.06','K02时限','M06核验'}
    assert impacted('G1母件') == impacted('子规则') | {'G1母件'}
    assert '原估时' in impacted('E06.b')
    assert '原估时' not in impacted('收报')
    graph['子规则'].add('K02时限')
    try:
        impacted('目标')
    except CycleError:
        pass
    else:
        raise AssertionError('回指形成计算环却仍求值')
    def review(author, reviewer, usable=True):
        if not usable:
            return '不可用'
        if author == reviewer:
            return '不可自审'
        return '退回混版' if 100*1000//2-84*1000//2==8000 else '需核查'
    assert (review('甲','甲'),review('甲','乙'),review('甲','乙',False)) == ('不可自审','退回混版','不可用')
    print('AC007 退回混版；真撤子规则或母件停核验，独立原估时保留；成环拒绝')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('请使用未开启优化的 Python')
    inputs()
    routes()
    ferry()
    arrival_proof()
    personal_routes()
    studies()
    wiki()
    appeals()
