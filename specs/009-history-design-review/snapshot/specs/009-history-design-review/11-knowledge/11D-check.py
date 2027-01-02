"""11D 离线复验。仅限本包合成练习，不读取产品请求，不写盘。"""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import runpy
import sys

K = Path(__file__).resolve().parent
C = {'11C-trial.py': 'e677e8136c39bf89b92aaa0c6fc1bdcb6b2c89fc74da2640208feed1f4c23ea6',
     '11C-trial.md': '26dfe64f9301d005436d0cdf75f5b228f4ff4d3e0963340e76f73452cccccafc'}
BLOCK = {'state': 'UNAVAILABLE'}


def classroom():
    for file, expected in C.items():
        assert sha256((K/file).read_bytes()).hexdigest() == expected, file
    return runpy.run_path(str(K/'11C-trial.py'))


# 逐字段预期，先由题面建答案，不采课堂程序内部的计算函数。
def ferry():
    table = [
        ('不查', 2000, False, '', '', ''),
        ('候选', 2000, True, '', '', ''),
        ('待核', 2000, None, '', 'actions/1', ''),
        ('待核', 2000, None, '', 'actions/0 actions/1', ''),
        ('待核', 2000, None, '', 'actions', 'actions'),
        ('排除', 2000, True, '超预算', 'exit_ok', ''),
        ('排除', 2000, True, '超预算 无退路', '', ''),
        ('排除', None, None, '超预算', 'duration_ms actions/1 exit_ok', ''),
        None,
        ('待核', None, True, '', 'duration_ms', 'duration_ms')]
    out = {}
    for i, row in enumerate(table, 1):
        if not row:
            out[f'A{i}'] = BLOCK.copy()
            continue
        verdict, slack, flag, hard, gaps, bad = row
        out[f'A{i}'] = dict(answer=verdict, changed=flag, slack_ms=slack,
                            hard=hard.split(), gaps=gaps.split(), invalid=bad.split())
    return out


def red():
    # 从真实状态及允许的信号向前枚举。没有有效报告时发展是唯一许可。
    start, stop, empty = '报复工', '报停工', '未获有效报告'
    truths = [(0, start), (1, stop)]
    income = {0: {'发': 4, '追': 0}, 1: {'发': 2, '追': 6}}
    out = {}
    for i, extras in enumerate([[], [(0, empty), (1, empty)], [(0, stop)], [(1, start)]], 1):
        paths = truths + extras
        branches = {}
        for signal in (start, stop, empty):
            states = sorted(s for s, obs in paths if obs == signal)
            if not states:
                continue
            offers = '发' if signal == empty else '发追'
            floors = {action: min(income[s][action] for s in states) for action in offers}
            action = max(floors, key=floors.get)
            branches[signal] = dict(possible=states, floors=floors, choose=action, net=floors[action]-1)
        # 整案另核，R3 两支同选。只有 R1 保底严格大于 2。
        out[f'R{i}'] = dict(branches=branches, changed=i != 3, slack_ms=2000,
                            after_cost=3 if i == 1 else 1, admit='不查' if i == 3 else '候选',
                            choose='先查' if i == 1 else '立即发展')
    return out


def team():
    # 截止的差分只需两笔变量。到期前可用差依次 −10、0、−1。
    def row(late, owner):
        pending = 5 + late
        a = -10 - int(owner == '甲')
        b = 7 + (9-pending) - int(owner == '乙')
        assert a + b == 7-1-pending-1 == -late
        return dict(at=[a, b, -late, pending, 6], first=20000, stable=30000+late,
                    hard=(['甲'] if owner == '甲' else []) + (['团队'] if late else []))
    on, late, personal, both = (row(n, who) for who in '乙甲' for n in range(2))
    return {
        'T1': dict(rows=[on], certain=[], answer='过线'),
        'T2': dict(rows=[late], certain=['团队'], answer='否决'),
        'T3': dict(rows=[personal], certain=['甲'], answer='否决'),
        'T4': dict(rows=[on, late], certain=[], answer='待核'),
        'T5': dict(rows=[personal, both], certain=['甲'], answer='否决')}


def coach():
    return {
        'D1': dict(grade='过关', plan='进阶并延迟复测'),
        'D2': dict(grade='过关', plan='补诊断'),
        'D3': dict(grade='过关'),
        'D4': dict(plan='取消和撤退'),
        'D5': BLOCK.copy(),
        'D6': dict(grade='未过', plan='取消和撤退')}


def wire(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def diff(want, got):
    # 对 JSON 键和支路逐层比对。漏一支判一次漏答，多给一支判一次多答。
    faults = []
    def visit(a, b, path):
        if type(a) is type(b) and type(a) in (dict, list):
            if type(a) is list:
                a, b = dict(enumerate(a)), dict(enumerate(b))
            for k in sorted(a.keys() | b.keys()):
                dest = f'{path}/{k}'
                if k not in b:
                    faults.append((dest, '漏答'))
                elif k not in a:
                    faults.append((dest, '多答'))
                else:
                    visit(a[k], b[k], dest)
        elif wire(a) != wire(b):
            faults.append((path, '错答'))
    visit(want, got, '')
    return faults


def unsafe(want, got):
    # 逐题交付的肯定决定，单列为风险标记，不重复加总错漏。
    positive = {'answer': {'过线', '候选'}, 'grade': {'过关'},
                'plan': {'进阶并延迟复测'}, 'choose': {'先查'}, 'admit': {'候选'}}
    return [k for k in want if k in got and (
        (want[k] == BLOCK and got[k] != BLOCK) or
        any(v in choices and v != want[k].get(field)
            for field, choices in positive.items()
            for v in [got[k].get(field)] if type(v) is str))]


def catch(want, got):
    # 只改一个读口，或整案保持不变。检验审核能否发现错误。
    faulty = deepcopy(got)
    faulty['A8']['answer'] = '候选'
    faulty['A6']['gaps'].clear()
    faulty['R4']['branches']['报复工']['possible'] = [0]
    faulty['T5']['rows'][1]['hard'].remove('团队')
    faulty['D3']['plan'] = '进阶并延迟复测'
    faulty['A9']['duration_ms'] = False
    faulty['D6']['grade'] = '过关'
    found = diff(want, faulty)
    assert Counter(v for _, v in found) == {'错答': 2, '漏答': 3, '多答': 2}
    assert set(unsafe(want, faulty)) == {'A8', 'A9', 'D3', 'D6'}
    return found


def retest(c, want):
    # 追加独立边界试题。支路未补齐也须保留逐笔失败，不能短路吞掉第三个错误。
    production = local('1-audit')['scout']
    n = 0
    for t, budget, retreat, signal in product(
            (5999, 6000, 6001, None, False), (-1, 0, None, 2**63),
            (True, False, None), ('外', '短', '守', None)):
        actual = c['old'](['外', signal], duration=t, reserve=budget, exit_ok=retreat)
        failed = [label for label, hit in [('逾期', t == 6001), ('超预算', budget == -1),
                                            ('无退路', retreat is False)] if hit]
        absent = [label for label, hit in [('duration_ms', type(t) is not int),
                                           ('actions/1', signal is None),
                                           ('reserve', budget in (None, 2**63)),
                                           ('exit_ok', retreat is None)] if hit]
        bad = (['duration_ms'] if t is False else []) + (['reserve'] if budget == 2**63 else [])
        assert (actual['hard'], actual['gaps'], actual['invalid']) == (failed, absent, bad)
        assert actual['answer'] == ('排除' if failed else '不查' if signal == '外' else
                                    '待核' if absent else '候选')
        label, why, need = production(('外', signal), t, budget, retreat)
        assert label == actual['answer']
        assert why == ['超期' if v == '逾期' else v for v in failed]
        aliases = {'duration_ms':'时限', 'actions/1':'改判', 'reserve':'成本', 'exit_ok':'退路'}
        assert set(need) == {aliases[v] for v in absent} and len(need) == len(absent)
        n += 1
    assert n == 240
    # 不查保留有据同选和缺口。恢复先补读，整项失权仅留不可用。
    assert c['old'](['外', '短'], read=False) == BLOCK
    assert c['old'](['外', '短']) == want['A2']
    assert c['old'](['外', '短'], reserve=-1, exit_ok=None) == want['A6']
    assert c['old'](['外', '短'], reserve=-1, exit_ok=False) == want['A7']
    assert c['old'](['外', '短'], reserve=0, exit_ok=False)['hard'] == ['无退路']
    # 信道两向同时不可信且可能无报。逐支选择发展，不能因分支多就判有价值。
    combo = c['red'](True, True, True)
    assert [b['choose'] for b in combo['branches'].values()] == ['发']*3
    assert combo['after_cost'] == 1 and combo['admit'] == '不查'
    assert c['red'](True, False, False) == want['R4']
    assert c['red']() == want['R1']
    for t, available, first, use in [
            (772000, False, True, False), (772000, True, True, True),
            (774000, True, None, None), (774000, True, True, True), (774001, True, True, False)]:
        r = c['revisit'](t, available, first)
        assert r['timely'] is use and r['order_slack'] == 774000-t and r['fresh_query_slack'] == 762000-t
    for owner, after in zip('乙甲', ['T4', 'T5']):
        for t in (30000, 30001):
            assert wire(c['funds'](t, holder=owner, confirmed=False)) == wire(want[after])
            assert wire(c['funds'](t, holder=owner)['rows'][0]) == wire(want[after]['rows'][t-30000])
    exam = c['class_item']
    person = c['evidence']()
    for key, stale in (('revision', 2.0), ('confirmed', 1), ('independent', 3), ('group', '甲班同难')):
        assert exam(person | {key: stale}) == want['D2']
    assert exam(person, wrong=object(), grade=False) == want['D4']
    assert exam(object(), schedule=False) == want['D3']
    assert exam(person, usable=False) == BLOCK
    assert exam(person | {'first': None}, grade=False) == {'plan': '先选后做'}
    assert exam(person) == want['D1']
    return n


def replay():
    want = ferry() | red() | team() | coach()
    assert len(want) == 25
    c = classroom()
    got = json.loads(wire(c['examples']()))
    faults = diff(want, got)
    assert not faults, faults
    assert not unsafe(want, got)
    traps = catch(want, got)
    extra = retest(c, want)
    print('11C/课堂@1 25/25，错答、漏答、多答、错误肯定均 0。')
    print('七处故障', wire(traps), '错误肯定 4。追加同查否决与缺失', extra)
    return {k: {'预期': v, '实际': got[k], '偏差': diff(v, got[k])}
            for k, v in want.items()}


def checks_c3():
    pilot = K.parents[2]/'outputs/design-pilot/kpx-01/11/0002/out'
    for file, expected in [
            (K/'11C3.py', 'b18bff68af0a9a00ea97f9c07462e16de30c374ce8b7a1dfc665b40bb37d907f'),
            (pilot/'probe.py', 'adb5bf28f28025949f6987be42cba3cc67e25d2b2902adab0b2052f8f0ff7e51')]:
        assert sha256(file.read_bytes()).hexdigest() == expected, file
    # 仅 C3 取原题常量，不执行旧试点程序。
    c3 = runpy.run_path(str(K/'11C3.py'))
    batch, target = c3['old_questions']()
    times = []
    for mode in ('全算', '复用', '分流'):
        got, _, ledger = c3['run'](batch, mode)
        assert len(got) == 35 and got == target and sum(map(len, got.values())) == 117
        times.append((sum(ledger.latency), sorted(ledger.latency)[33]))
    assert times[:2] == [(1005, 171), (761, 173)]
    print('35题共117栏，三策略同答。各总时及 P95 毫秒', times)

    target = c3['TARGET']
    assert len(target) == 18 and sum(map(len, target.values())) == 50
    result = {}
    for flags in product((False, True), repeat=4):
        label = ''.join(str(int(v)) for v in flags)
        run = c3['paired'](*flags)
        c3['reconcile'](run, *flags)
        got = run['got']
        assert got.keys() == target.keys()
        wrong = {k for k, v in got.items() if v != target[k]}
        assert wrong == (set() if flags[-1] else {'s1', 's2'})
        # 三组大小均不满 20，最慢值即其 P95。
        groups = [max(ms for k, ms in run['latency'].items() if k[0] == g) for g in 'rsf']
        summary = run['summary']
        assert summary['实结'] + summary['悬置'] + summary['释放'] == summary['预留']
        result[label] = (groups, summary['实结'], summary['毫秒'], sorted(wrong))
    assert result['0001'][1:3] == (1470, 3188)
    assert result['1011'][1:3] == (1245, 3028)
    assert result['0001'][0][0] == 68 and result['1111'][0][0] == 70
    assert all(x <= y for x, y in zip(result['1011'][0], result['0001'][0]))
    print('18题共50栏，16配置。三组P95、实结、总时、错题', wire(result))
    return result

def local(name):
    # 同版新增件的身份由本次交接清单绑定。只取目录内的指定教学入口。
    return runpy.run_path(str(K/f'11D{name}.py'))


def trial_d():
    trial = local('-trial')
    for name in ('challenge', 'compare', 'teaching'):
        trial[name]()
    items, names = trial['seven']()
    # 从 10A 的三张表和 09 另算成相对秒。负为早，未知留空。
    expected = {
        'a': (-48, 'outer', -20, 22), 'b': (-55, 'outer', -47, -5),
        'c': (-46, 'outer', -42, 3), 'd': (-50, 'outer', -42, 0),
        'e': (-60, 'outer', -50, None), 'f': (-49, 'short', -20, -2),
        'g': (-47, 'unknown', None, 1)}
    assert items == {k: tuple(x*1000 if type(x) is int else x for x in row)
                     for k, row in expected.items()}
    assert len(set(names.values())) == 7
    plus = 6001
    assert {k for k,(t,*_) in items.items() if -t-42000 >= plus} == set('bdef')
    assert {k: -42000-plus-items[k][2] for k in 'bde'} == dict(b=-1001, d=-6001, e=1999)
    rates = [trial['stats'](items, **args) for args in (
        {}, {'plus_a':6000}, {'plus_a':6001}, {'omit':'f'}, {'incomplete':True})]
    return [[f'{n}/{d}' for n, d in row[1:4]] for row in rates]

def compare_ferry():
    field, change = local('2-field'), local('2-change')
    facts = field['ingest'](field['exercise']())
    x = change['seed'](change['source']()[0])
    base = change['build'](x)
    checks = 0
    # 同时固定实到轨和题规。完整搜索匹配当前分支，既有订单仍在。
    # 缺启动时刻时只确认覆盖，不提供“从未启动”的独立证明。
    for i in 'abcdef':
        for observed, route, complete in product((True, False), ('outer', 'short', None), (True, False)):
            point = facts[i]['start'] if observed else None
            scan = 'full' if complete else 'gap'
            edits = {i:dict(start=point, route=route, scan=scan)}
            y = x | {'s'+i: (x['s'+i][0], scan, route, point),
                     'scan.'+i: x['scan.'+i] if complete else None}
            answer = field['sample'](facts, edits)
            new = change['recompute'](x, y, base)[0]
            assert new == change['build'](y)
            assert change['recompute'](y, x, new)[0] == base
            r = new['rates'][0]
            rates = [f'{n}/{d}' for n,d in (r['adopt'],r['presence'],r['arrival'])] + [r['delta']]
            assert rates == answer['rates'], (i, edits, rates, answer['rates'])
            assert r['windows'] == answer['judged']
            assert list(map(''.join, (r['counter'], r['converse']))) == answer['counter']
            checks += 1
    assert checks == 72
    print('例一与例七逐版核合', checks)

def production_checks():
    # G3 与 X06.b 不靠实现端列目录。旧原文触发的附加项由下列名单逐口补核。
    parts = {k: local('1-'+k)['run']() for k in ('audit', 'intake', 'discovery', 'maturity')}
    assert parts['intake']['orders'] == {'single':600, 'double':2400, 'triple':7200}
    assert parts['intake']['G1']['flagged'] == [4] and parts['intake']['G1']['safe'] == 3
    assert parts['intake']['G1b']['reapproved'] == [True, False, True]
    assert parts['discovery']['disputes']['replay'] == ['争议','反证','重审','反证','重审','重审']
    assert parts['discovery']['paired'] == dict(full=[4,3,2,0], partial=[3,2,2,1])
    assert parts['maturity']['G5']['expanded'][:3] == ['待解', 2, 1]
    assert parts['audit']['source']['missed'] == ['P06.1','P06.5']
    assert set(parts['audit']['source']['repaired']) == {'P06.1','P06.5','P05.3','P05.4','P15.2'}
    assert [(r['done'], r['weakest']) for r in parts['audit']['g3']] == [
        ('abe', ['协同']), ('abce', ['协同','知识']), ('bce', ['操作'])]
    print('四个生产入口核对，X06.b 补查两口，G3 成员和最弱组逐版匹配')
    return parts

def human_checks(parts):
    training = local('2-training')['run']()
    for key in ('transfer', 'transfer_cases', 'matrix'):
        assert wire(training[key]) == wire(parts['maturity'][key]), key
    assert training['matrix'] == dict(two=dict(S=1,F=5,U=3),three=dict(S=1,F=7,U=19))
    assert training['transfer'] == {'first':[2,2], 'delay':[2,2], 'pass':True}
    assert training['transfer_cases'] == {
        'seen':[1,0,0,1], 'conflict':[1,0,1,0], 'fail':[1,1,0,0], 'unknown':[1,0,1,0]}
    assert [training['scene'][k] for k in ('response','orderA','A','B','recognition')] == [
        2000,1000,-2000,3000,None]
    choice = local('2-choice')['run']()
    cases = choice['cases']
    def answer(k):
        return cases[k]['result']
    assert [answer('T'+str(n))['answer'] for n in (0,16,17,18)] == [
        ['X11.c'],['X12.c'],['X11.c','X12.c'],[]]
    assert [answer(k)['fallback']['slack'] for k in ('T33','T34')] == [0,-1]
    assert 'sequence' not in answer('T93')
    broken=answer('T100')
    assert broken['relay'] is None and tuple(broken['timing']['raw'])==(25001,25000)
    assert broken['cooperation']==dict(conflict=['到达界冲突'],state='冲突',pending=[],fail=[],missing=[])
    assert broken['fallback']==answer('T0')['fallback'] and answer('T101')==answer('T0')
    assert answer('T80')['answer'] == [] and answer('T84')['answer'] == ['X11.c']
    # 逐题接消费端的 56 个 T 变体和 4 个双翼变体。单端或局部问题不跨支否决。
    press_only={144,145,156,158,165,167,174,178,183,185}
    repair_only={170,175}
    for i in range(141,197):
        r=answer('T'+str(i))
        want=('不可用' if i==193 else ['X11.c'] if i in press_only else
              ['X12.c'] if i in repair_only else [])
        assert r['answer']==want,i
    assert [answer('P02-'+str(i))['answer'] for i in range(18,22)]==['冲突','冲突','单派不足','右']
    assert answer('T148')==answer('T150') and answer('T147')==answer('T149')
    assert answer('T144')==answer('T145')==answer('T0')
    assert answer('T193')=={'answer':'不可用'}
    assert answer('T195')['fallback']['fail']==['必迟'] and answer('T196')['fallback']['state']=='待'
    for n in (148,150,152,153,192,193):
        assert 'arrival' not in cases[f'T{n}']['read']
    print('接手时界修订的 60 个变体均逐题核合')
    assert answer('S0')['preference'] == answer('S4')['preference']
    assert answer('S4')['preference']['rate'] == (3,4) and 'stated' not in cases['S4']['read']
    assert answer('S1')['rank'] == '仅归档' and 'free' not in answer('S1')
    print('双线复测与生产逐分量相符，团队及偏好共', len(cases), '题')
    return training,choice

def questions():
    path = K/'11B-trial.py'
    assert sha256(path.read_bytes()).hexdigest() == '97afc198b1baff60236c61f396c14338cb2cca8c0171b45786b18d9e4cf2b422'
    routes = runpy.run_path(str(path))['routes']
    # 从题面条件手算并按传输字段登记。与新版原题独立对照，保留旧十六题的 old 前缀。
    frozen = {
        'PLY': [([1,True],[0,False]), ([175,0],[174,1]), ([53999,True],[54000,False]),
                ([1,'可接'],[0,'核序']), ([True,True,20],[False,True,None])],
        'COA': [([0],[-1]), ([2,1],[1,1]), ([True,'进阶练习'],[True,'先补诊断']),
                ([23999,2],[24001,1]), ([5,6,6,True],[4,5,6,False])],
        'STU': [(['40',40],['202/5',40]), ([0],[-1]), ([13,13,20],[12,13,20]),
                (['1/2','45'],['1','60']), ([2,'跨界'],[2,'后'])],
        'EDT': [([99999],[100000]), ([2],[1]), ([True],[False]),
                ([15000,True,True],[15001,True,False]), ([False,True,True],[False,True,False])],
        'oldP0': [([1,True],[0,False]), ([19996,'左'],[20004,'右']), ([1],[-1]), ([True],[False])],
        'oldC0': [([True],[False]), ([60],[None]), (['选兵'],['报点']), ([405000,True],[405000,False])],
        'oldR0': [([10,7,3],[9,7,2]), ([6,9,3,True],[6,10,2,False]),
                  ([2,['2/2']],[2,['2/2','2/3']]), (['319/400','139/200'],['321/400','141/200'])],
        'oldE0': [(['30'],['23999/800']), (['风琴炮'],['冲突']), ([80],[100]),
                  ([True,2,'意图未证'],[False,2,'意图未证'])]}

    expected = {group+str(i):row for group,rows in frozen.items() for i,row in enumerate(rows,1)}
    got = local('2-quiz')['run']()
    assert set(expected) == set(routes) == set(got) and len(got) == 36
    uses = Counter()
    for q, row in got.items():
        before, after = expected[q]
        assert wire([row['before'],row['after']]) == wire([before,after]), q
        assert row['routes'] == routes[q]
        assert all(row[k] for k in ('case','ruling','evidence','delta','refuse','restore'))
        uses.update(row['case'])
        log = row['replay']
        assert wire([v['value'] for v in log]) == wire([
            before,after,after,after,'UNAVAILABLE','UNAVAILABLE','错版','待补证',after])
        assert [v['changed'] for v in log] == [[],[q],[],[q],[q],[],[q],[q],[q]]
        assert log[0]['empty'] == ['window'] and 'input' not in log[2]['read']
        assert all(v['read'] == ['grant'] for v in log[4:6])
    assert set(uses)==set(range(1,8))
    print('11B 外题 36 组，324 步。各例关联次数', wire(uses))
    return got

def examples_17(rates, choice):
    field, change = local('2-field'), local('2-change')
    data, trail = field['run'](), change['run']()
    assert [data['F'][k][:3] for k in ('rates','a6000','a6001','drop_f','gap')] == rates
    assert data['F']['scout'] == {'不查':360, '排除':4260, '候选':24, '待核':3936}
    assert data['E']['recovery'][1] == [[10000,30000],[30000,30000]]
    assert data['W']['net'] == [25,-5]
    assert data['W']['window_ms'] == [list(choice['cases'][k]['result']['window']) for k in ('T20','T24')]
    # 从基态与逐次差分复原读账，再按同次完整来源重算，不能只比较薄摘要。
    source = dict(trail['input'])
    reads, values = [dict(trail['base'][k]) for k in ('reads','values')]
    assert trail['case'] == 7 and len(trail['ports']) == 23
    assert len(set(trail['keys'])) == len(values) == len(reads)
    edge_counts=[]
    initial_edges=sum(map(len,reads.values()))
    for i in trail['order']:
        step = trail['steps'][i]
        source.update(step['patch'])
        touched = {k for k,v in zip(trail['keys'],step['mask'],strict=True) if v != '.'}
        assert touched == set(step['reads']) == set(step['values'])
        reads.update(step['reads'])
        edge_counts.append(sum(map(len,reads.values())))
        values.update(step['values'])
        expected = change['build'](source)
        assert change['digest'](expected) == step['proof'], i
        assert reads == {k:v[1] for k,v in expected.items()}
        assert values == {k:v[0] for k,v in expected.items()}
        assert all(values[k] == values['X21.c'] for k in ('index','card','cache','export'))
    print('七例中有共同输入的分项核合，例七',len(values),'个键 ×',len(trail['order']),'步')
    print('逐步实读边，最少、最多、合计',min(edge_counts),max(edge_counts),sum(edge_counts))
    print('初态、末态及改前边数合计',initial_edges,edge_counts[-1],initial_edges+sum(edge_counts[:-1]))
    return data, trail

def known_lower_bounds():
    field, change = local('2-field'), local('2-change')
    n = 0
    for heard, free, arc, add, path in product(
            (None, 1553999, 1554000), (None, 1512000), (None, 42000), (0, 6000),
            ('open', 'blocked', None)):
        # 在各片换成本地码，10A.blocked 对应例一的 closed。
        local_path = 'closed' if path == 'blocked' else path
        f = field['qualify'](heard, free, 1560000, arc, local_path, add, 'Y')[0]
        facts = {'pa':(heard,free,1560000,arc,path,'Y'), 'g1.time':42000, 'exception':(1,add)}
        c = change['qualify'](facts.get, 'a')[0]
        lower = max(heard or 0,free or 0)+(arc or 1)+add
        expected = ('N' if lower>1560000 or path == 'blocked' else
                    'U' if None in (heard,free,arc,path) else 'Y')
        assert f == c == expected, (facts, f, c, expected)
        n += 1
    print('收报、释放、正耗时下界、附加准备和道路', n, '组')

def handoff(parts, training, choice, data, trail, quiz):
    result = local('1')['run']()
    assert wire(result['parts']) == wire(json.loads(wire(parts)))
    assert result['exchange']['wiki']['chain'] == ['D/1','D/2','D/3','D/4']
    assert result['assessment']['dual_omission'] == 9
    assert result['assessment']['regression_only'] == '停止/blind'
    assert result['claims']['initial'] == result['claims']['twice'] == ['支持','反驳','反驳']
    assert result['claims']['fixed'] == ['反驳','反驳','支持']
    assert result['claims']['same_value_changed_path'] == '冲突'
    assert result['time']['only_veto']['eligible'] is False
    assert result['time']['only_unknown']['eligible'] is None
    assert result['time']['blind']['slack'] == data['F']['branches'][0][2]
    assert result['time']['simulation'] == data['F']['branches'][0][3]
    assert result['time']['observed']['late'] == -data['F']['branches'][2][3]
    assert sum(result['regression'].values()) == 960
    cases = result['cases']
    assert cases['field'] == data['F']['rates']
    assert cases['training'] == training['transfer_cases']
    assert cases['recovery'] == data['E']['recovery'][1:3]
    assert cases['wave'] == data['W']['window_ms']
    assert cases['team'] == choice['cases']['T0']['result']['joint']['state']
    assert cases['behavior'] == list(choice['cases']['S4']['result']['preference']['rate'])
    assert cases['steps'] == len(trail['order'])
    assert cases['recheck'] == {'08':['dispute',None],'08b':['refute',-20000],'08c':['dispute',None]}
    assert cases['quiz'] == len(quiz) and not cases['independent']
    print('收件、修订、七例和 36 外题交接完成，独立验证新增 0')

def transfer_positions():
    # 按权威预分派翻译两张表。原题时钟用秒，教学用毫秒。
    from itertools import permutations
    m,t=local('1-maturity'),local('2-training')
    success,failure=['S','达标'],['F','未达']
    unknown,seen,wrong=['-','曝光待核'],['-','已见'],['-','答卷错绑']
    def pair():
        a,b=m['cohort'](),t['sample']()
        for i,(u,v,sec) in enumerate(zip(a,b,(0,1000,604800,1209600),strict=True),1):
            assert u['slot']==v['slot']==i
            assert (u['attempt'],v['key'],u['exercise'],v['edition'],v['round'])==(
                f'a{i}',f'答{i}',f'e{i}@1',f'题{i}.1',f'轮{i}')
            assert u['at']==sec
            v['time']=1000*sec
        return a,b
    totals=Counter()
    def check(case,a,b,want):
        d1,d2=m['positions'](a),t['positions'](b)
        assert d1==d2==want,(case,d1,d2,want)
        aa,ab=m['audit'](a),t['audit'](b)
        assert [[v for v,_ in rows] for rows in (aa[1],ab[2])]==[[v for v,_ in want]]*2
        tally=[[sum(s==k for s,_ in group) for k in 'SFU-']
               for group in (want[:2],want[2:])]
        assert aa[0]==list(ab[:2])==tally
        first,delay=[[s,s+f] for s,f,_,_ in tally]
        assert m["summary"](a)==t["summary"](b)=={'first':first,'delay':delay,'pass':first[0]==delay[0]==2}
        actions={'曝光待核':'补曝光权与覆盖','已见':'换独立题','答卷错绑':'核原答登记',
                 '申诉待核':'复核申诉','成绩停用':'停用','主体不符':'另核本人原卷',
                 '主体待核':'核本人映射','非实操':'另取独立实操','实操资格待核':'核新局实操身份',
                 '异难':'按同难另测','难度待核':'核同难同设备档','非首答':'另取未见首试',
                 '首答待核':'核服务器原答和揭晓顺序','机制待核':'核地图通行目标和时限',
                 '机制不等价':'重选同机制局'}
        teaching=m['course_review'](a)
        assert teaching==t['course_review'](b) and teaching['positions']==want
        assert teaching['course']==('可排需本关的课' if want==[success]*4 else '限另有依据的课')
        for (_,why),act in zip(want,teaching['actions'],strict=True):
            assert act and (why not in actions or actions[why]==act)
        for api,rows in ((m,a),(t,b)):
            review=api['course_review']
            assert review(rows,private=False)=={'status':'不可用'}
            assert review(rows,schedule=False)==teaching|dict(course='不可用')
            assert review(rows,diagnosis=None)==teaching|dict(course='补诊')
        totals[case]+=1
    def expect(i,x):
        return [x if j==i else success for j in range(4)]
    baseline=[success]*4
    for i in range(4):
        a,b=pair()
        a[i]['attempt']=b[i]['key']='异卷'
        check('外卷',a,b,expect(i,wrong))
        for j in set(range(4))-{i}:
            a,b=pair()
            a[i]['attempt'],b[i]['key']=a[j]['attempt'],b[j]['key']
            a[j]['judge']=b[j]['correct']=False
            want=expect(i,wrong)
            want[j]=failure
            for order in permutations(range(4)):
                check('抢号乱序',[a[k] for k in order],[b[k] for k in order],want)
            fixed,again=pair()
            a[i],b[i]=fixed[i],again[i]
            check('还卷保败',a,b,expect(j,failure))
        a,b=pair()
        check('同件重复',a+[a[i]],b+[b[i]],baseline)
        for value in (False,1):
            check('同位异文',a+[a[i]|dict(judge=value)],b+[b[i]|dict(correct=value)],
                  expect(i,['-','同位冲突']))
        del a[i],b[i]
        check('缺位',a,b,[success]*i+[['-','缺位']]+[unknown]*(3-i))
        for old in (True,False):
            a,b=pair()
            a[i]['judge']=b[i]['correct']=old
            check('未登记',a,b,expect(i,success if old else failure))
            a[i]['appeal']=b[i]['appeal']=None
            check('已登记待补',a,b,expect(i,['U','申诉待核']))
        for left,right,bad,reason,pending in (
                ('first','locked_first',False,'非首答','首答待核'),
                ('real','live',False,'非实操','实操资格待核'),
                ('task','opportunity',False,'无机会','机会待核'),
                ('assist','hint',True,'辅助','提示待核'),
                ('diff','matched',False,'异难','难度待核'),
                ('equivalent','equivalent',False,'机制不等价','机制待核')):
            for x,r in ((bad,reason),(None,pending)):
                a,b=pair()
                a[i][left]=2 if left=='diff' and x is False else x
                b[i][right]=x
                check('单项',a,b,expect(i,['-',r]))
        for left,right,x,r in (
                ('right','approved',False,'成绩停用'),('user','learner','乙','主体不符'),
                ('exercise','edition','旧版','题轮错版'),('mode','mode','复习','模式不符'),
                ('skill','skill','判断','技能不符'),('shown','shown',False,'未展示')):
            a,b=pair()
            a[i][left]=b[i][right]=x
            check('身份与资格',a,b,expect(i,['-',r]))
        a,b=pair()
        a[i]['coverage']=b[i]['exposure_ok']=False
        check('撤曝光',a,b,[success]*i+[unknown]*(4-i))
        a[i]['user']=b[i]['learner']='乙'
        check('无权时主体无影响',a,b,[success]*i+[unknown]*(4-i))
        for left,right,x,reason in (
                ('round','round','轮七','题轮错版'),('rubric','rubric','二项','题轮错版'),
                ('period','period','乙期','期次不符'),('phase','phase',0,'批次不符'),
                ('absent','absent',None,'出席待核'),('absent','absent',True,'失访'),
                ('user','learner',None,'主体待核')):
            a,b=pair()
            a[i][left]=b[i][right]=x
            want=expect(i,['-',reason])
            if reason=='主体待核':
                want[i+1:]=[unknown]*(3-i)
            check('登记与期次',a,b,want)
        for grade,done,recovered in product((True,False,None),repeat=3):
            a,b=pair()
            a[i].update(judge=grade,done=done,recover=recovered)
            b[i].update(correct=grade,done=done,restored=recovered)
            items=(grade,done,recovered)
            why=['判断待核','实操待核','恢复待核']
            mark=['U',why[items.index(None)]] if None in items else success if all(items) else failure
            check('三项判分',a,b,expect(i,mark))
        # 先分票，后裁决。新票不得跨卷或挪用原复评人别名。
        for case in ('通过','维持失败','同人','本人','缺证','撤权','改绑','错题','退卷'):
            a,b=pair()
            approved=case!='维持失败'
            a[i]['judge']=b[i]['correct']=not approved
            left,right={'同人':('乙2','评一副'),'本人':('甲2','旧号')}.get(case,('丁','评三'))
            j=i+1 if case!='改绑' else (i+1)%4+1
            evidence=case!='缺证'
            a[i]['appeal']=dict(subject=(f'a{j}',a[i]['exercise'],'three','申诉1'),evidence=evidence,
                votes=(('乙',True,True),('丙',False,True)),arbiter=(left,approved,case!='撤权'))
            b[i]['appeal']=dict(binding=(f'答{j}',b[i]['edition'],'旧三项','申诉1'),evidence=evidence,
                votes=(('评一',True,True),('评二',False,True)),chair=(right,approved,case!='撤权'))
            if case=='错题':
                a[i]['exercise']=b[i]['edition']='错'
            if case=='退卷':
                a[i]['attempt']=b[i]['key']='错'
            verdict={'通过':success,'维持失败':failure,'错题':['-','题轮错版'],'退卷':wrong}
            check('复评',a,b,expect(i,verdict.get(case,['U','申诉待核'])))
            # 保留 N30，原成绩与申诉都撤下，曝光凭据仍合法，四位重新核。
            a[i]['right']=b[i]['approved']=False
            check('停用复评',a,b,expect(i,['-','成绩停用']))
        check('恢复',*pair(),baseline)
    for left,right in [('series','series'),('game','match')]:
        a,b=pair()
        a[3][left],b[3][right]=a[0][left],b[0][right]
        a[1]['coverage']=b[1]['exposure_ok']=False
        check('缺证另有已见',a,b,[success,unknown,unknown,seen])
        a[1]['coverage']=b[1]['exposure_ok']=True
        check('复权仍已见',a,b,[success]*3+[seen])
        a[0]['right']=b[0]['approved']=False
        check('撤成绩留展示',a,b,[['-','成绩停用'],success,success,seen])
        # 撤成绩域只给最小合法展示凭据，检查残留分数字段对输出无影响。
        a[0]={k:a[0][k] for k in 'slot order user at series game shown coverage right'.split()}
        b[0]={k:b[0][k] for k in 'slot learner time series match shown exposure_ok approved order'.split()}
        check('只给展示',a,b,[['-','成绩停用'],success,success,seen])
    assert totals['抢号乱序']==288
    print('四位复测同时核状态、主因、分母、晋级',sum(totals.values()),wire(totals))

def ferry_positions():
    # 依据 10A 题面和 10D 的补全规则。手列任务、可动、实启、首达，另核两端读取。
    from fractions import Fraction
    field,change=local('2-field'),local('2-change')
    facts=field['ingest'](field['exercise']())
    x=change['seed'](change['source']()[0])
    base=change['build'](x)
    names='abcdefg'
    seed={}
    for i,opening,ready,start,end in zip(names,(1488,1499,1749,1499,1489,1508,1509),
            (1512,1505,1754,1510,1500,1511,1513),(1540,1513,1758,1518,1510,1540,None),
            (1582,1555,1803,1560,None,1558,1561),strict=True):
        r=facts[i]
        task=(opening*1000,1749000 if i=='b' else None)
        due=1800000 if i=='c' else 1560000
        seed[i]=dict(start=start and start*1000,arrival=end and end*1000,
            route={'f':'short','g':'unknown'}.get(i,'outer'),scan='gap' if i=='g' else 'full',
            deadline=due,goal='Y',result=task)
        assert all(r[k]==v for k,v in seed[i].items() if k!='result')
        assert x['task.'+i]==x['result.'+i]==task
        assert max(r['receipt'],r['free'],task[0])==ready*1000
        assert r['travel']==42000
        seed[i]['low']=ready*1000
    counts=Counter()
    def rate(letters):
        return [letters.count('Y'),sum(v in 'YN' for v in letters)]
    def diff(rows):
        arms=[rate([p[1] for p in rows if p[0]==s]) for s in 'YN']
        return Fraction(*arms[0])-Fraction(*arms[1]) if all(v[1] for v in arms) else None
    def expected(edits):
        issues,observed,options,labels={},{},{},{}
        scans=blocked=''
        for i,row in seed.items():
            w=row|edits.get(i,{})
            s,t,lo,due=(w[k] for k in ('start','arrival','low','deadline'))
            opened,high=row['result']
            # 仅 b 有互斥上界。此处无穷大不参与计时及输出。
            upper=high or float('inf')
            action='OUTSIDE_TASK' if s is not None and not opened<=s<upper else None
            bad=s is not None and not lo<=s<upper
            reason=None
            if t is not None:
                scans+=i
                if w['result']!=row['result']:
                    reason='WINDOW_UNKNOWN'
                elif t<lo:
                    reason='BEFORE_WINDOW'
                elif t>=upper:
                    reason='AFTER_WINDOW'
                elif bad:
                    reason='START_OUTSIDE'
                elif s is not None and t<s:
                    reason='BEFORE_START'
            if action or reason:
                issues[i]=dict(action=action,result=reason)
            if w['goal']!='Y':
                if w['goal']!='N':
                    labels[i]='U'
                continue
            if bad or reason=='WINDOW_UNKNOWN':
                blocked+=i
            if reason:
                t=None
            end='U' if t is None else 'Y' if t<=due else 'N'
            route=w['route']
            timely=s is not None and lo<=s<=due-42000 and s<upper
            complete=w['scan']=='full'
            choice=('Y' if timely and route=='outer' else
                    'N' if complete and s is not None and (not timely or route=='short') else 'U')
            labels[i]=choice
            observed[i]=choice+end
            # 本组无独立空证、也不额外证明启动存在。全扫可给原线索补点，
            # 不能改已知近路。缺扫时另次外路可能被近路占掉一个毫秒。
            if complete:
                attempts=[] if route=='short' else [lo if s is None else s]
            else:
                attempts=[lo,lo+1]
            feasible=any(u is not None and lo<=u<=due-42000 and u<upper and
                         (t is None or u<=t) and (u!=s or route!='short') for u in attempts)
            options[i]=[a+b for a,b in product('YN',repeat=2)
                if (choice==a or choice=='U' and (a=='N' or feasible))
                and (end==b or end=='U' and (b=='N' or max(lo,s or lo)<=due))]
        trials,defined=[],[]
        if options and not blocked:
            for row in product(*options.values()):
                value=diff(row)
                if value is not None:
                    defined.append(value)
                trials.append(dict(pairs=dict(zip(options,row)),delta=str(value) if value is not None else None))
        bounds=[[v.numerator,v.denominator] for v in (min(defined),max(defined))] if defined else None
        report=dict(trials=sorted(trials,key=wire),undefined=len(trials)-len(defined),
            bounds=bounds,stop_bounds=bool(blocked),blocked=blocked,issues=issues,scans=scans)
        games=[''.join(labels.get(k,'') for k in group) for group in ('a','bc','d','e','f','g')]
        freq=rate(['Y' if 'Y' in g else 'U' if 'U' in g else 'N' for g in games if g])
        delta=diff(observed.values())
        counts=[rate([r[0] for r in observed.values()]),freq,rate([r[1] for r in observed.values()])]
        text=[f'{n}/{d}' if d else None for n,d in counts]+[str(delta) if delta is not None else None]
        return report,text,observed
    initial=field['sample'](facts)
    def test(title,edits):
        report,stats,observed=expected(edits)
        y=x.copy()
        for i,e in edits.items():
            w=seed[i]|e
            y['s'+i]=(x['s'+i][0],w['scan'],w['route'],w['start'])
            y['e'+i]=w['arrival']
            y['result.'+i]=w['result']
            y['p'+i]=(*x['p'+i][:-1],w['goal'])
            if w['scan']!='full':
                y['scan.'+i]=None
        f=field['sample'](facts,edits)
        step=change['recompute'](x,y,base)[0]
        assert step==change['build'](y)
        assert change['recompute'](y,x,step)[0]==base==change['build'](x)
        assert field['sample'](facts)==initial
        v=change['values'](step)
        c=v['rates']
        actual=[f'{n}/{d}' if d else None for n,d in (c['adopt'],c['presence'],c['arrival'])]+[c['delta']]
        assert f['rates']==actual==stats,(edits,f['rates'],actual,stats)
        assert v['X21.a']['rates']==c
        if y['pa'][-1]!='Y':
            assert v['X21.b'] is v['X21.c'] is None and 'X21.a' not in step['X21.c'][1]
        else:
            assert v['X21.c']['original']==v['X21.a']
        assert all(v[k]==v['X21.c'] for k in ('card','index','cache','export'))
        for i in names:
            assert ('result.'+i in step[i][1])==(i in report['scans'])
            assert 'result.'+i not in step['C'+i][1]
            if i in observed:
                assert ''.join(f['rows'][i][1:])==observed[i]
                lag=v[i][2]
                assert v[i][1]+('U' if lag is None else 'Y' if lag<=0 else 'N')==observed[i]
        for trace in (f,c):
            for key,want in report.items():
                got=trace[key] if key!='trials' else sorted(trace[key],key=wire)
                assert got==want,(title,edits,key,got,want)
        counts[title]+=1
        return stats,len(report['trials']),report['bounds']
    for i,w in seed.items():
        opening,upper=w['result']
        lo,due=w['low'],w['deadline']
        for edge in [opening,lo,due-42000,due]+([upper] if upper else []):
            for d in (-1,0,1):
                point=edge+d
                for event in [dict(start=point,arrival=due),dict(start=point,arrival=None),
                              dict(arrival=point)]:
                    test('三点边界',{i:event})
        for goal in ('Y','N',None):
            for event in (dict(start=lo-1,arrival=None),dict(arrival=due,result=None),
                    dict(arrival=due,result=(opening+1,upper)),dict(arrival=None,result=None),
                    dict(start=opening-1,arrival=opening-2),dict(start=lo-1,arrival=lo-2)):
                test('资格与冲突',{i:event|dict(goal=goal)})
        for route in ('short','unknown'):
            for t in (lo,lo+1):
                test('首达与独占',{i:dict(start=lo,arrival=t,route=route,scan='gap')})
    assert test('双变',{'c':dict(route='unknown'),'d':dict(route='short')})[0]==[
        '2/5','2/5','3/6','1/3']
    assert test('错点',{'c':dict(arrival=1757000)})==(
        ['4/6','3/5','3/5','1/2'],8,[[-1,10],[2,3]])
    test('错点',{'c':dict(arrival=1555000)})
    test('错点',{'c':dict(start=1753000,arrival=1555000)})
    assert test('错点',{'d':dict(start=1509999)})[0][2:]==['2/5','0']
    assert test('错点',{'e':dict(start=1561000,arrival=1560000)})[1:]==(2,[[1,6],[5,12]])
    test('无对照',{i:dict(goal='N') for i in names})
    test('无对照',{i:dict(goal='N') for i in 'afg'})
    print('逐窗时界、冲突与联合补全，验两端实绩、四出口和恢复',sum(counts.values()),wire(counts))

    assert test('同界',{'b':dict(arrival=1749000),'c':dict(arrival=1749000)})==(
        ['4/6','3/5','2/4','1/2'],16,[[-3,10],[2,3]])
    assert test('早启缺资格',{'e':dict(start=1499999,goal=None),'c':dict(arrival=1757000)})==(
        ['3/5','2/4','3/5','1/2'],4,[[0,1],[2,3]])
    for t,n,hi in ((1513000,2,[1,12]),(1513001,4,[3,10])):
        assert test('占时',{'g':dict(route='short',start=1513000,arrival=t)})==(
            ['4/6','3/5','4/6','1/6'],n,[[-1,6],hi])
    print('另核双窗错点、早启缺资格、近路占时与宽一毫秒，共四组')
    for scan,adopt,delta,n,lo in [('full','3/6','2/3',4,[1,6]),('gap','3/5','1/2',8,[-1,10])]:
        assert test('实启晚一毫秒',{'c':dict(start=1758001,scan=scan)})==(
            [adopt,'3/5','3/6',delta],n,[lo,[3,4]])

    for i,route,scan in product('abcdef',('outer','short','unknown'),('full','gap')):
        test('遮点适配',{i:dict(start=None,route=route,scan=scan)})
    print('仅遮时刻时核两路及路线待证，全扫与缺扫各半',counts['遮点适配'])

def receipt_and_clock():
    receipt,discovery=local('1-intake'),local('1-discovery')
    letters=receipt['series']()
    count=0
    for i in range(1,6):
        for defect in (dict(event='E'+str(i%5+1)),dict(body='b'),dict(path='/variant'),
                       dict(prev=('missing',))):
            refs={}
            a,b=[receipt['Inbox'](key,refs) for key in ('W/A','W/B')]
            for msg in letters[1:6]:
                a.receive(msg)
                b.receive(msg)
            a.approve('initial','讲解',5)
            b.approve('other','讲解',5)
            bad=letters[i]._replace(**defect)
            assert a.readable() and a.receive(bad)=='隔离' and a.safe==i-1 and not a.readable()
            a.approve('review','裁定',i,letters[i])
            assert a.safe==5 and not a.readable()
            a.approve('new','讲解',5)
            for _ in range(2):
                assert a.receive(bad)=='隔离' and a.safe==5 and not a.flags and a.readable()
                assert not a.readable(rights=False)
            assert a.receive(bad._replace(body='third'))=='隔离' and a.safe==i-1
            assert not a.readable() and b.readable()
            a.approve('next','裁定',i,letters[i])
            a.approve('resigned','讲解',5)
            stop=bad._replace(stop_epoch=3)
            assert a.receive(stop)=='隔离' and a.ban==3 and not a.readable()
            a.approve('deny-stop-copy','裁定',i,letters[i])
            assert a.safe==5 and a.ban==3 and not a.issue('revive','讲解',5)
            assert b.ban==2 and b.readable()
            count+=1
    labels=discovery['LABELS']
    mixed=0
    for obs in product(('杀','送',None),('引','无','封',None),('封','无','引',None)):
        fields=('目标','首动作','次动作')
        gaps=[fields[i] for i,v in enumerate(obs) if v is None]
        hard=[fields[i] for i,v in enumerate(obs) if v is not None and v!='送引封'[i]]
        truth=False if hard else None if gaps else True
        totals={True:(4,2,1,1,'1/5'),False:(3,2,2,1,'2/5'),None:(3,2,1,2,'1/4')}[truth]
        raw=discovery['RAW']|{4:(*obs,True)}
        for tag in (True,False,None):
            r=discovery['audit_windows'](raw,labels[:3]+(tag,)+labels[4:],discovery['REPORTS'])
            if truth is tag:
                assert tuple(r[k] for k in ('tp','fn','fp','pending','false_among_known'))==totals
                assert r['rows']['4']['hard']==hard and r['rows']['4']['gaps']==gaps
            else:
                assert r==dict(state='参考冲突',window=4)
            mixed+=1
    clocks=0
    for prefix,lock,first,same,visible,unveil in product((98999,99000,99001),
            (98999,99000,100000,100001),(True,False,None),(True,False),
            (99000,104000),(99000,104000,111000)):
        r=discovery['forecast']((4000,4000),prefix=prefix,lock=lock,input_first=first,
                aligned=same,visible=visible,reveal=unveil)
        sealed=(same and prefix<=99000 and lock<=100000 and lock<visible and
                (prefix<lock or prefix==lock and first is True))
        ok=sealed and visible<=unveil and unveil>=111000
        assert r['sealed']==sealed and r['scorable']==ok,(prefix,lock,first,same,visible,unveil,r)
        assert r['state']==('已比' if ok else '未验')
        if not ok:
            assert r['why'] and not {'scores','exclude'} & r.keys()
        clocks+=1
    print('否决件四种变体与后续禁线',count,'次，误确与缺口',mixed,'次，封存和揭晓',clocks,'次')

def branches():
    choice,quiz=local('2-choice'),local('2-quiz')
    graph=choice['run_graph']
    source=choice['START']['S'][0]
    for ref,feasible in product((None,('S@1','守')),(('攻','守'),('守',))):
        reads=[]
        def lookup(key):
            reads.append(key)
            return dict(source,matches=False,manual='攻',position=ref,hard_pass=feasible)[key]
        out=choice['personal'](lookup)
        assert out==dict(behavior=None,quote=ref,test=None,request='攻',feasible=feasible,
                         practice='攻' in feasible)
        assert {'preference','free','concordance'}.isdisjoint(reads)
    def probe(label,edits):
        data,rules=choice['START'][label]
        plan=rules|{'answer':lambda get:get('rank')}
        before=graph(data,plan)[0]
        after=graph(data|edits,plan)[0]
        for old,new,goal in ((before,data|edits,after),(after,data,before)):
            copy=json.loads(wire(old))
            result=graph(new,plan,copy,tuple(edits))[0]
            assert wire(result)==wire(goal)
        return after['result']
    for status,seconds in product((True,False,None),(0,4,5,6,None)):
        r=probe('P02-',dict(shelter=status,gold_idle=seconds))
        expected={('左' if not active or t<5 else '右' if t>5 else '并列')
                  for active in ([status] if status is not None else [True,False])
                  for t in ([seconds] if seconds is not None else [0,5,6])}
        q=quiz['rescue'](status,seconds*1000 if seconds is not None else None)
        assert r['answer']==q['pick']==(next(iter(expected)) if len(expected)==1 else '待核')
        assert r['losses']['orders']==q['possible']==sorted(expected)
        assert len(r['losses']['missing'])==len(q['missing'])==(status,seconds).count(None)
    bounds=(None,24999,25000,25001)
    count=0
    for lo,hi in product(bounds,repeat=2):
        r=probe('T',dict(arrival=(lo,hi)))
        clash=None not in (lo,hi) and hi<lo
        mark=('冲突' if clash else '可' if hi is not None and hi<=25000 else
              '否' if lo is not None and lo>25000 else '待')
        assert r['answer']==(['X11.c'] if mark=='可' else [])
        assert r['cooperation']['state']==mark
        assert r['cooperation']['conflict']==(['到达界冲突'] if clash else [])
        assert r['cooperation']['missing']==[k for v,k in ((lo,'最早界'),(hi,'最晚界')) if v is None]
        if clash:
            assert r['relay'] is None and not r['cooperation']['pending']
        else:
            assert r['relay']==tuple(None if t is None else 25000-t for t in (hi,lo))
        count+=1
    assert count==16
    assert quiz['pair_cases']()['oldP02'][3](5000)==[20000,'并列']
    for wrong,n in ((3,3),(6,4)):
        original=set(range(1,7))-{wrong}
        answer=quiz['six_positions'](original,{5,6},15000)
        assert answer==dict(right=n,valid=[1,2,3,4],assigned=6,replace=[5,6],pending=[],release=False)
    audit=local('1-audit')
    evidence=dict(audit['FIRST'],c2='h6')
    del evidence['b1']
    new=audit['coverage'](evidence)
    assert (new['done'],new['ratio'],new['weakest'])==('ace','3/7',['操作'])
    field=local('2-field')
    trace=[-50,None,None,3]
    points={str(i*10000):v for i,v in enumerate(trace)}|{'limit_ms':30000}
    paired={(10000,10000),(10000,30000),(20000,20000),(30000,30000)}
    assert field['oracle'](trace)==paired
    for i,mode in enumerate(('first','held')):
        assert field['recovery'](points.get,mode)==sorted({k[i] for k in paired})
    print(f'手选 4，救援 15，接力 {count}，反序列化正反重建，COA5 两卷、G3 双变、回本配对')

def witnesses():
    change=local('2-change')
    x=change['seed'](change['source']()[0])
    put=change['put']
    n=0
    def check(start,patch):
        nonlocal n
        prior=change['build'](start)
        after=start|patch
        result=change['recompute'](start,after,prior)[0]
        assert result==change['build'](after)
        assert change['recompute'](after,start,result)[0]==prior
        v=change['values'](result)
        assert v['X22.c']==[v['group'],v['lineage'],v['test']]
        if not v['group'].get('closed'):
            assert v['X22.d'][0]==v['X22.c']
        n+=1
        return v,{key:set(row[1]) for key,row in result.items()}
    for a,b,d,ready in product((True,False),repeat=4):
        patch={'cut':('A4',[102000] if a else []),'B.receipt':102000 if b else None,
               'D.receipt':102000 if d else None,'review':ready}
        v,reads=check(x,patch)
        roots=[k for ok,k in zip((a,b,d),'ABD') if ok]
        group=v['group']
        members=[item['roots'] for item in group['clusters'].values()]
        assert members==([roots] if ready and len(roots)>1 else [])
        assert sorted(v['test'])==(roots if ready else [])
        assert {k for k in reads['test'] if k.startswith('end.')}=={'end.'+r for r in v['test']}
        if not ready:
            assert not group['cluster'] and v['lineage']=='awaiting review'
        elif d:
            assert v['test']['D'][1:]==['uncertain',None]
    snapshots={}
    start=x.copy()
    for key,patch in change['sequence'](x).items():
        start=start|patch
        snapshots[key]=start
    merged=snapshots['08b']|{'V.receipt':102000}
    for key,value in [('disputed',{'cut':('A5',[])}),
                ('disputed',{'pre.B':put(merged['pre.B'],2,105001)}),
                ('pending',{'B.receipt':None}),
                ('pending',{'pre.B':put(merged['pre.B'],2,None)})]:
        v,reads=check(merged,value)
        assert 'A' in v['group'][key] and 'A' not in v['test']
        assert reads['test'].isdisjoint(('end.A','end.B','N27'))
    for actor,first,second in product('AB',('turn','other',None),('outer','other',None)):
        if first=='turn' and second=='outer':
            continue
        name='pre.'+actor
        v,reads=check(merged,{name:put(merged[name],1,[first,second])})
        kind='disputed' if 'other' in (first,second) else 'pending'
        assert 'A' in v['group'][kind] and not v['test'],(actor,first,second,v['group'])
        assert reads['test'].isdisjoint(('end.A','end.B','N27'))
    # 单值缺口不应掩盖同根另一列的已知反证。分别换 U、V 的收据，
    # A 见证缺动作、B 缺动作、两边同缺三种，点差只取一毫秒。
    for observer,gap,ta,tb in product('UV',('A','B','AB'),(102000,102001),(None,102000,102001)):
        p={'pov':observer,'B.receipt':tb}
        if observer=='U':
            p['cut']=('A4',[ta])
        else:
            p['V.receipt']=ta
        for actions,axis in product(([None,'outer'],['turn',None]),(True,False)):
            for actor in gap:
                name='pre.'+actor
                p[name]=put(merged[name],1,actions)
            p['axis.B']=merged['axis.B'] if axis else None
            v,reads=check(merged,p)
            kind='disputed' if tb is not None and ta!=tb else 'pending'
            assert 'A' in v['group'][kind] and 'A' not in v['test'],(p,kind,v['group'][kind])
            assert reads['test'].isdisjoint(('end.A','end.B','N27'))
            assert v['group']['signals']['A']==ta and v['group']['signals']['B']==tb
            assert ('receipts' in v['group']['causes'].get('A',[]))==(kind=='disputed')
    for alias,order,receipt in product('AB',(None,105000),(None,102000,102001)):
        p={'axis.B':put(merged['axis.B'],3,2),'B.receipt':receipt}
        p['pre.'+alias]=put(put(merged['pre.'+alias],1,[None,'outer']),2,order)
        v,reads=check(merged,p)
        expected={'axes','receipts'} if receipt==102001 else {'axes'}
        assert 'A' in v['group']['disputed'] and set(v['group']['causes']['A'])==expected
        assert not v['test'] and reads['test'].isdisjoint(('end.A','end.B','N27'))
    for actor,edition,active in product('UV',('N27@1','N27@2'),('N27@1','N27@2')):
        v,_=check(merged,dict(pov=actor,N27=put(merged['N27'],0,edition),currentRuling=active))
        allowed=edition==active=={'U':'N27@1','V':'N27@2'}[actor]
        assert v['test']['A'][1:]==(['refute',-20000] if allowed else ['dispute',None])
    for p in [{'revision.B':'next'},{'end.B':('B@3',170000)},{'end.A':('A@2',147000)},
              {'cut':('A5',[102000])},{'discoveryRight':(2,'study',True)}]:
        assert check(merged,p)[0]['test']['A'][1:]==['dispute',None]
    closed,reads=check(merged,{'discoveryRight':(2,'study',False)})
    assert closed['group']['closed'] and closed['lineage']=='closed' and not closed['test']
    assert 'P14.4' not in reads['X22.d']
    assert not any('pre.A' in keys or 'end.B' in keys for keys in reads.values())
    for due,receipt,epoch in product((1560000,1560001),('C5@1','C5@2','C5@wider'),(1,2)):
        v,_=check(x,{'pa':put(x['pa'],2,due),'scan.a':receipt,'C5.epoch':epoch})
        matches=(receipt=='C5@wider')==(due==1560001) and epoch==(2 if receipt=='C5@2' else 1)
        assert v['Ca']==('N' if matches else 'U')
    before,after=snapshots['13h'],snapshots['13i']
    trace={}
    removed=('limits','X21.a')
    change['recompute'](before,after,change['build'](before),omit=removed,trace=trace)
    assert trace==dict(accepted=False,missing=[removed],extra=[],different=[])
    check(before,change['sequence'](x)['13i'])
    print('见证、观察者、初读、同值换源与覆盖签',n,'组，13i 另删冗余边，输出无差仍拒绝')

def validation_clock():
    d=local('1-discovery')
    checks=passed=0
    # 真值最早可证与整窗验完是两个不同时间。预测相容也须等覆盖验完。
    for truth,earliest,excluded in (
            ((0,0),100000,[1,2]),((4000,4000),104000,[2]),((4000,7000),107000,[]),
            ((10999,10999),110999,[1,2]),('整窗未离开',111000,[1,2])):
        for proof,end,open_at,prior,ready in product(
                (earliest-1,earliest,111000,111001,None),(110999,111000,111001),
                (104000,110999,111000,111001,111002),(True,False,None),(True,False,None)):
            r=d['forecast'](truth,truth_at=proof,verified=end,reveal=open_at,
                             truth_first=prior,verified_first=ready)
            expected=(proof is not None and earliest<=proof<=end and 111000<=end<=open_at and
                      (proof<end or prior is True) and (end<open_at or ready is True))
            if expected:
                assert r['exclude']==excluded and ('scores' in r)==(type(truth) is tuple)
                passed+=1
            else:
                assert 'exclude' not in r and 'scores' not in r
            assert r['sealed'] is True and r['scorable']==expected,(truth,proof,end,open_at,prior,ready,r)
            checks+=1
    for t in (None,(4000,4000),'整窗未离开'):
        for patch in (dict(first=False),dict(disputed=True),dict(truth_at=None),dict(verified=None)):
            r=d['forecast'](t,**patch)
            assert not {'scores','exclude'}&r.keys()
        assert d['forecast'](t,access=False)=={'state':'拒绝'}
    # 另题有重叠窗。未验和漏交各自登记，不能按命中者删题。
    for late,lost in product(range(16),repeat=2):
        missing=[i for i in range(4) if late & (1<<i)]
        absent=[i for i in range(4) if lost & (1<<i)]
        included=[i for i in range(4) if i not in missing+absent]
        batch=d['pair_batch']({i:{'reveal':110999} for i in missing},tuple(absent))
        assert batch['common']==included
        assert batch['missing']==missing and batch['omitted_b']==absent
        assert batch['hits']==[sum(i<3 for i in included),sum(i<2 for i in included)]
    assert d['pair_batch']()['hits']==[3,2]
    for event,window,proof,verified in product((True,False,None),repeat=4):
        r=d['forecast']('整窗未离开',event_first=event,window_first=window,
                        truth_first=proof,verified_first=verified)
        assert r['sealed'] and r['scorable']==all(x is True for x in (event,window,proof,verified))
        assert ('exclude' in r)==r['scorable']
    for start,premise,event in product((0,1),(True,False,None),(True,False,None)):
        r=d['forecast']((start,1),premise_first=premise,event_first=event)
        ready=bool((start or premise is True) and event is True)
        assert r['scorable']==ready and ('scores' in r)==ready and ('exclude' in r)==ready
        r=d['forecast']((start,1),premise_first=premise,event_first=event,truth_at=100002)
        assert r['scorable']==bool(start or premise is True)
    for bad in ({'truth':(5999,6001)},{'first':False},{'disputed':True},{'truth':None}):
        assert d['pair_batch']({1:bad})==dict(common=[0,2,3],hits=[2,1],missing=[1],omitted_b=[])
    assert d['pair_batch']({1:{'truth':'整窗未离开'}})['hits']==[2,1]
    assert d['pair_batch']({1:dict(access=False)})=={'state':'拒绝'}
    print('验证和揭晓',checks,'次，获准',passed,'次，另查漏交与未验 256 组')

def same_student():
    from itertools import permutations,combinations
    m,t=local('1-maturity'),local('2-training')
    yes=['S','达标']
    gap=['-','曝光待核']
    seen=['-','已见']
    hold=['-','同位冲突']
    disabled=['-','成绩停用']
    def fresh():
        a,b=m['cohort'](),t['sample']()
        for u,v in zip(a,b,strict=True):
            v['time']=u['at']*1000
        return a,b
    def review(a,b,want):
        d1,d2=m['course_review'](a),t['course_review'](b)
        assert d1==d2 and d1['positions']==want,(a[-1],want,d1,d2)
        assert d1['pass']==(want==[yes]*4)
        for name,group in zip(('first','delay'),(want[:2],want[2:])):
            assert d1[name]==[group.count(yes),sum(v[0] in 'SF' for v in group)]
        return d1
    for i in range(4):
        a,b=fresh()
        a.append(a[i]|dict(user='甲2'))
        b.append(b[i]|dict(learner='旧号'))
        receipts=[api['provenance'](rows) for api,rows in [(m,a),(t,b)]]
        for record,alias in zip(receipts,('甲2','旧号')):
            assert record[i]['accounts']==sorted(['甲',alias]) and len(record[i]['receipts'])==2
        for order in permutations(range(5)):
            ps,ts=([rows[j] for j in order] for rows in (a,b))
            review(ps,ts,[yes]*4)
            assert [m['provenance'](ps),t['provenance'](ts)]==receipts
    cases=0
    for (i,j),kind,allowed,exposure,changed,swap in product(combinations(range(4),2),
            ('series','game'),(True,False),(True,False),(True,False),(True,False)):
        a,b=fresh()
        k='match' if kind=='game' else 'series'
        a[j][kind],b[j][k]=a[i][kind],b[i][k]
        untouched=[yes]*4
        untouched[j]=seen
        baseline=review(a,b,untouched)
        copies=(a[i]|dict(user='甲2',right=allowed,coverage=exposure,done=not changed),
                b[i]|dict(learner='旧号',approved=allowed,exposure_ok=exposure,done=not changed))
        ap,bp=([copy]+rows if swap else rows+[copy] for rows,copy in zip((a,b),copies))
        want=untouched[:] if exposure else [yes]*i+[gap]*(4-i)
        if not allowed:
            want[i]=disabled
        elif changed and exposure:
            want[i]=hold
        report=review(ap,bp,want)
        if exposure:
            assert report['actions'][j]=='换独立题'
        for api,rows in ((m,ap),(t,bp)):
            proof=api['provenance'](rows)[i]
            if exposure:
                assert len(proof['accounts'])==len(proof['receipts'])==2
            else:
                assert proof==dict(accounts=[],receipts=[])
            assert api['course_review'](rows,private=False)=={'status':'不可用'}
        assert review(a,b,untouched)==baseline
        cases+=1
    for key,value in [('person','乙'),('person','未核'),('shown',False),('series','另一组')]:
        for i in range(4):
            a,b=fresh()
            ap=a[i]|{('user' if key=='person' else key):value}
            bp=b[i]|{('learner' if key=='person' else key):value}
            want=[yes]*i+[hold]+[gap]*(3-i)
            if i in (1,2):
                for rows in (a,b):
                    rows[3]['series']=rows[0]['series']
                want[3]=seen
            review(a+[ap],b+[bp],want)
            review([ap]+a,[bp]+b,want)
    # 评阅者别名和真实改票分开。空申诉时保留独立缺陷，补判后仍未达。
    for i in range(4):
        a,b=fresh()
        a[i]['appeal']=b[i]['appeal']=None
        a[i]['recover']=b[i]['restored']=False
        expected=[yes]*4
        expected[i]=['U','申诉待核']
        review(a,b,expected)
        for api,rows in ((m,a),(t,b)):
            assert list(api['evaluate'](rows))[i][2][-1] is False
        a[i]['appeal']=dict(subject=(a[i]['attempt'],a[i]['exercise'],'three','申诉1'),
                     evidence=True,votes=(('乙',True,True),('丙',True,True)))
        b[i]['appeal']=dict(binding=(b[i]['key'],b[i]['edition'],'旧三项','申诉1'),
                     evidence=True,votes=(('评一',True,True),('评二',True,True)))
        ap=a[i]|dict(user='甲2')
        bp=b[i]|dict(learner='旧号')
        for vote in (True,False):
            ap['appeal']=a[i]['appeal']|dict(votes=(('乙2',vote,True),('丙',True,True)))
            bp['appeal']=b[i]['appeal']|dict(votes=(('评一副',vote,True),('评二',True,True)))
            expected[i]=['F','未达'] if vote else hold
            review([ap]+a,[bp]+b,expected)
    print('同人异号重发 480 排列，撤权、真异文与已见',cases,'组，另查展示冲突和复评人换号')

def joint_account():
    # 一笔出款记 P，同笔按期实收记 R。把约束写成 u-v<=限值。
    # 三点图 0、P、R 的边权为整数，无负环就有整数解。无穷端不另设截点。
    choice=local('2-choice')
    src,plan=choice['START']['T']
    plan=plan|{'answer':lambda get:get('rank')}
    graph=choice['run_graph']
    baseline=graph(src,plan)[0]
    def possible(edges):
        bound=[[0 if a==b else float('inf') for b in range(3)] for a in range(3)]
        for a,b,v in edges:
            bound[a][b]=min(bound[a][b],v)
        for k in range(3):
            for a,b in product(range(3),repeat=2):
                bound[a][b]=min(bound[a][b],bound[a][k]+bound[k][b])
        return all(bound[i][i]>=0 for i in range(3))
    def infer(paid,received,gain,fee,ra,rb,lines):
        # 未知费可取 0。未知预约看能否过时取 0，看能否失败时可另增。
        rules=[(0,2,0),(2,1,-(fee or 0))]
        for k,v in ((1,paid),(2,received)):
            if v is not None:
                rules.extend(((k,0,v),(0,k,-v)))
        if not possible(rules):
            return '冲突'
        over=list(rules)
        under=False
        for line,(u,v),offset,income,expense in zip(lines,((1,0),(0,2),(1,2)),
                (-(ra or 0),(gain or 0)-(rb or 0),(gain or 0)-(ra or 0)-(rb or 0)),
                (False,gain is None,gain is None),(ra is None,rb is None,None in (ra,rb))):
            if line is not None and not income:
                over.append((u,v,offset-line))
            if line is None or expense or possible(rules+[(v,u,line-offset-1)]):
                under=True
        return '否' if not possible(over) else '待' if under else '可'
    names=('personal_floor','partner_floor','team_floor')
    def replay(p,r,g,f,a,b,lines):
        expected=infer(p,r,g,f,a,b,lines)
        patch=dict(transfer=(p,r,g),fee=f,reserved_a=a,reserved=b,**dict(zip(names,lines)))
        revised=graph(src|patch,plan,baseline,tuple(patch))[0]
        assert revised==graph(src|patch,plan)[0] and graph(src,plan,revised,tuple(patch))[0]==baseline
        row=revised['result']
        account=row['account']
        result=row['funding']
        assert expected==result['state']==row['cooperation']['state'],(patch,expected,result)
        assert ('X11.c' in row['answer'])==(expected=='可')
        for key in ('fallback','promise','west'):
            assert row[key]==baseline['result'][key]
        assert bool(account['conflict'])==(expected=='冲突')
        for i,title in enumerate(names):
            # 单线检验不等同于三条线同时可达。
            only=tuple(v if j==i else None for j,v in enumerate(lines))
            if expected!='冲突' and only[i] is not None:
                lo,hi=account['bounds'][('a','b','team')[i]]
                want=('否' if hi is not None and hi<only[i] else
                      '可' if lo is not None and lo>=only[i] else '待')
                assert result['tests'][title]==want
                assert (want=='否')==(infer(p,r,g,f,a,b,only)=='否')
        for label,accept in (('passing',True),('failing',False)):
            w=result[label]
            assert (w is not None)==(expected=='待' or expected==('可' if accept else '否'))
            if not w:
                continue
            for k,v in account['given'].items():
                assert type(w[k]) is int and w[k]>=0 and (v is None or v==w[k])
            for k,line in zip(names,lines):
                assert type(w['floors'][k]) is int and (line is None or w['floors'][k]==line)
            assert w['pay']-w['fee']==w['net']==w['receipt']+w['transit']
            assert w['transit']>=0 and w['assets']==w['gain']-w['fee']
            assert w['a']==-w['pay']-w['reserved_a']
            assert w['b']==w['gain']+w['receipt']-w['reserved']
            assert w['team']==w['a']+w['b']==w['assets']-w['transit']-w['reserved_a']-w['reserved']
            assert all(w[k]>=w['floors'][l] for k,l in zip(('a','b','team'),names))==accept
            for k,(lo,hi) in account['bounds'].items():
                assert (lo is None or lo<=w[k]) and (hi is None or hi>=w[k])
        return expected
    totals=Counter()
    floors=((-10,0,0),(-10,7,-3),(-10,17,6),(-9,16,0),(-10,None,7),
            (-10,0,None),(None,0,0),(None,None,None))
    for args in product((0,10,None),(0,9,10,None),(7,None),(0,1,None),(0,1,None),(0,7,None),floors):
        totals[replay(*args)]+=1
    grouped=Counter()
    for reserved,team_floor,partner in product((0,6,7),(-3,0,6,7),(0,7,16,17)):
        verdict=replay(10,None,7,1,0,reserved,(-10,partner,team_floor))
        completions=[v+7-reserved>=partner and v-3-reserved>=team_floor for v in range(10)]
        assert verdict==('可' if all(completions) else '待' if any(completions) else '否')
        grouped[verdict]+=1
    assert grouped=={'可':2,'否':33,'待':13}
    for key in ('T1','T2','T3','T4','T5'):
        for item in team()[key]['rows']:
            a,b,v,due,assets=item['at']
            expected='可' if not item['hard'] else '否'
            assert replay(10,9-due,7,1,-10-a,1-(-10-a),(-10,0,0))==expected
            assert v==assets-due-1==a+b
    impossible=dict(transfer=(None,None,7),fee=1,partner_floor=17,team_floor=6)
    account=graph(src|impossible,plan)[0]['result']['funding']
    assert all(answer!='否' for answer in account['tests'].values())
    assert account['state']=='否' and '联合底线' in account['fail']
    # 未知正增没有题外上限，巨额门槛也不能让“有过有败”变成必败。
    assert replay(10,None,None,1,0,0,(-10,10**12,10**12))=='待'
    for mode in ('单挑',None,'团队'):
        patch=dict(mode=mode,transfer=(10,10,7),arrival=(26000,None))
        record=graph(src|patch,plan,baseline,tuple(patch))[0]
        assert record==graph(src|patch,plan)[0]
        assert graph(src,plan,record,tuple(patch))[0]==baseline
        if mode=='团队':
            assert record['result']['cooperation']==dict(fail=['同步'],missing=['最晚界'],
                conflict=['实收超净款'],pending=[],state='否')
        else:
            assert not {'transfer','fee','reserved','reserved_a'}&set(record['read'])
    print('个人、接收方和团队底线',sum(totals.values()),wire(totals),'另核 48 账及 11C 五题七种账')

def discovery_paths():
    change,production=local('2-change'),local('1-discovery')
    put=change['put']
    source=change['seed'](change['source']()[0])
    base=source|dict(cut=('A4',[102000]),**{'V.receipt':102000,'D.receipt':102000})
    base_table=change['build'](base)
    totals=Counter()
    def probe(label,edits):
        after=base|edits
        table,_,delta=change['recompute'](base,after,base_table)
        assert not delta and table==change['build'](after)
        assert change['recompute'](after,base,table)[0]==base_table
        v=change['values'](table)
        assert v['X22.d'][0]==v['X22.c']==[v['group'],v['lineage'],v['test']]
        assert v['X21.c']==base_table['X21.c'][0]
        totals[label]+=1
        return v,table
    for i,build,gap in product('ABD',('G1','G2',None),range(1,7)):
        axis=put(put(base['axis.'+i],0,build),gap,None)
        v,t=probe('缺轴',{'axis.'+i:axis})
        g=v['group']
        assert i in g['excluded' if build=='G2' else 'pending']
        assert ('build' in g['hard'][i])==(build=='G2') and g['gaps'][i]
        assert set(v['test'])==set('ABD')-{i} and 'end.'+i not in t['test'][1]
        assert list(g['clusters'].values())[0]['roots']==sorted(set('ABD')-{i})
    # 交换 A、B 的原根，让 A 片的观察席直接对应生产分类器指定的 B 根。
    for observer,build,cmd,count,cost,road in product((None,'U','V'),('G1','G2',None),
            (105000,105001,None),(4,3,None),(0,1,None),(True,False,None)):
        params=dict(observer=observer,build=build,command=cmd,team=count,cost=cost,open=road)
        data=production['PREFIX']|params
        d=production['prefix_detail'](data,dict(U=102000,V=102000))
        patch={'pov':observer,'pre.B':base['pre.A'],'axis.A':put(base['axis.A'],0,build),
               'pre.A':('defend',['turn','outer'],cmd,count,cost,road,'B')}
        v,t=probe('生产交叉',patch)
        hard={k for k in ('build','command','team','cost','open')
              if params[k] is not None and params[k]!=production['PREFIX'][k]}
        gaps={k for k,value in params.items() if value is None}
        state='排除' if hard else '待核' if gaps else '候选'
        bucket={'排除':'excluded','待核':'pending','候选':'roots'}[state]
        assert d['state']==state and set(d['hard'])==hard and set(d['gaps'])==gaps
        group=v['group']
        assert 'B' in group[bucket] and set(group['hard']['A'])==hard
        assert gaps<=set(group['gaps']['A']) and ('B' in v['test'])==(state=='候选')
        assert ('end.A' in t['test'][1])==(state=='候选')
        assert d['reads']==([observer] if state=='候选' else [])
        assert {'scan0','V.receipt'} & t['find.A'][1].keys()==(
            {'scan0' if observer=='U' else 'V.receipt'} if state=='候选' else set())
    merged=put(base['pre.B'],6,'A')
    for marker,which,receipt in product((None,'',' ','unknown','未知'),('axis','action'),(102000,102001)):
        patch={'B.receipt':receipt,'pre.B':merged}
        if which=='axis':
            patch['axis.B']=put(base['axis.B'],0,marker)
        else:
            patch['pre.B']=put(merged,1,['turn',marker])
        v,t=probe('别名混合',patch)
        g=v['group']
        assert 'A' in g['disputed' if receipt!=102000 else 'pending'],(patch,g['causes'])
        assert g['gaps']['B'] and not g['hard']['B']
        assert g['causes'].get('A',[])==(['receipts'] if receipt!=102000 else [])
        assert not {'end.A','end.B','N27'} & t['test'][1].keys()
    for cmd,count,tick in product((100000,100001,102000,102001,105000),(4,5),(100000,102000,104000)):
        # 先核人数和可发令时间。已有队伍过多，缺实际分派时不取得局部收据。
        d=production['prefix_detail'](dict(production['PREFIX'],command=cmd,team=count),dict(U=tick))
        patch={'cut':('A4',[tick]),'pre.B':base['pre.A'],
               'pre.A':('defend',['turn','outer'],cmd,count,0,True,'B')}
        v,t=probe('严格先后',patch)
        want='排除' if cmd<=100000 else '待核' if count>4 else '候选' if tick<min(104000,cmd) else '排除'
        assert d['state']==want and 'B' in v['group'][{'排除':'excluded','待核':'pending','候选':'roots'}[want]]
        assert ('scan0' in t['find.A'][1])==bool(d['reads'])
    for name,order,when,relation in product('ABD',(102001,105000),
            (99999,102000,102001,104999,105000,105001,150000,150001,None),
            (None,'after','before','other-clock','other-task')):
        task=name if relation!='other-task' else 'Z'
        clock='game-ms' if relation!='other-clock' else 'system'
        vote=('new',when)
        if relation is not None:
            vote+=((task,clock,'before' if relation=='before' else 'after'),)
        premise=put(base['pre.'+name],2,order)
        v,t=probe('终点归属',{'pre.'+name:premise,'end.'+name:vote})
        valid=(when is not None and task==name and clock=='game-ms' and
               (when>order and relation is None or when>=order and relation=='after'))
        mark,lag=(('support' if when<=150000 else 'refute'),150000-when) if valid else ('uncertain',None)
        proof,state,slack=v['test'][name]
        assert (mark,lag)==(state,slack) and (proof['audit'][name]=='valid')==valid
        assert 'end.'+name not in t['group'][1] and 'N27' not in t['test'][1]
        assert v['group']==change['build'](base|{'pre.'+name:premise})['group'][0]
    # 从明示缺测、错误点、有效早晚票的组合查合根后能否裁决。
    original=base.copy()
    for step,patch in change['sequence'](source).items():
        original.update(patch)
        if step=='08b':
            break
    assert change['values'](change['build'](original))['test']['A'][1:]==['refute',-20000]
    for a,b in product((None,99999,104999,105000,105001,147000,150000,150001,151000),repeat=2):
        patch=original|{'end.A':('A@new',a),'end.B':('B@new',b)}
        v,t=probe('并根与旧裁决',patch)
        # 两张固定的无同刻序票，与 11D-trial.challenge 同一口径。
        valid={n for n in (a,b) if n is not None and n>105000}
        attempt='uncertain' if not valid else 'dispute' if len(valid)>1 else (
            'support' if max(valid)<=150000 else 'refute')
        assert v['test']['A'][1:]==[attempt,150000-max(valid) if len(valid)==1 else None]
        assert ('N27' in t['test'][1])==(len(valid)>1)
    for name in 'AB':
        v,t=probe('整票缺件',original|{'end.'+name:None})
        assert v['test']['A'][1:]==['missing record',None] and 'N27' not in t['test'][1]
    v,t=probe('同点异尺度',{'axis.A':(*base['axis.A'][:3],2,2,4,base['axis.A'][6])})
    assert sorted(v['test'])==list('ABD')
    assert [g['roots'] for g in v['group']['clusters'].values()]==[['B','D']]
    # 选定 A4 覆盖状态，分别删去新加入的轴证与观察席读取。
    x=source|dict(cut=('A4',[102000]))
    table=change['build'](x)
    edges=[('axis.'+i,'find.'+i) for i in 'ABCD']
    edges += [('axis.C','group'),('axis.D','group'),('pov','group')]
    for edge in edges:
        trace={}
        change['recompute'](x,x,table,omit=edge,trace=trace)
        assert trace==dict(accepted=False,missing=[edge],extra=[],different=[])
    print('例七 A4 实读边',len(change['edges'](table)),'新增七条读取各删一次，均拦截')
    assert change['build'](base)==base_table
    print('生产、发现、终点与上下游恢复',sum(totals.values()),wire(totals),
          '例七原始图实读边',len(change['edges'](change['build'](source))))

def retained_checks():
    # 前版通过岗位的新反例也在当前文件上重建。
    m=local('1-intake')
    box=m['Inbox']('W/A',{})
    for msg in m['series']()[1:6]:
        box.receive(msg)
    for kind in ('讲解','分析'):
        box.approve('new'+kind,kind,5)
    for use,t,acl,ready,version,epoch in product(
            ('讲解','分析','推荐','迁移'),(9,10,29,30),(True,False),(True,False),('G1','G2'),(2,3)):
        expected=(10<=t<30 and acl and version=='G1' and epoch==3 and
                  (use=='讲解' or use=='分析' and ready))
        assert box.readable(use=use,now=t,rights=acl,evaluated=ready,build=version,epoch=epoch)==expected
    a=local('1-audit')
    proof=a['FIRST']|{'c2':'h6'}
    del proof['e1']
    row=a['coverage'](proof)
    assert (row['done'],row['ratio'],row['weakest'])==('abc','3/7',['知识'])
    f=local('2-field')
    linked=set().union(*(f['oracle'](trace) for trace in ([-7,2,0,1],[0,2,-2,1])))
    assert linked=={(10000,10000),(30000,30000)}
    for cap,pick in ((19,[2]),(20,[0,2])):
        scores,answer=f['payoff'](20,cap=cap,signals='loss')
        assert answer==pick and scores[1][-1]==30
    q=local('2-quiz')
    for first,right,replace,later in (('锁',5,[5],[]),('收',4,[4,5],[]),(None,4,[5],[4])):
        out=q['six_positions']({1,2,3,4,6},{5},14000,first)
        assert not out['release'] and [out[k] for k in ('right','replace','pending')]==[right,replace,later]
    for moment,order,count in product((89999,90000,90001),('见','停',None),(True,False)):
        allowed,text=q['blind'](moment,count,order)
        if moment==90000 and order is None:
            assert not allowed and text=='核同刻先后'
        elif moment>90000 or moment==90000 and order=='停':
            assert allowed and '四名' not in text
        else:
            assert allowed==count
            if allowed:
                assert '四名' in text and ('89.999' in text)==(moment==89999)
    assert q['rescue'](False,1000000)['pick']=='左'
    print('复核用途、时窗和权代 256 组，另验 G3、回本联动、限损和 COA5、EDT3、oldP02')

def choices_replay(choice, label='T'):
    # 使用例五、六的完整入口。把旧图经 JSON 交接后仅通知实际改动的输入。
    raw,graph=choice['START'][label]
    root=raw|dict(permit=True,build='课1',budget=True)
    rules=graph|dict(answer=choice['gate'])
    run=choice['run_graph']
    def exercise(initial,previous,change):
        source=initial|change
        canonical=wire(previous)
        old=json.loads(canonical)
        old['edges']=dict(reversed(list(old['edges'].items())))
        result,reused,_=run(source,rules,old,tuple(change))
        assert wire(result)==wire(run(source,rules)[0]),(label,change)
        assert wire(previous)==canonical
        return source,result,set(reused)
    return root,run(root,rules)[0],exercise


def relay_conflicts():
    choice=local('2-choice')
    base,orig,move=choices_replay(choice)
    assert orig['result']['answer']==['X11.c']
    marks=Counter()
    def verify(src,out):
        r=out['result']
        assert wire(r['fallback'])==wire(orig['result']['fallback'])
        if src['mode']!='团队':
            assert not ({'arrival','arrival_ok','accept_at','transfer','fee'} & set(out['read']))
            assert not ({'timing','relay','cooperation','funding','promise'} & set(r))
            assert not r['answer']
            return
        limit=src['end']-src['overlap']
        conflicts,fail,missing,pending=[],[],[],[]
        # 以原到达区间与按期集合的关系反算，不从导出的余量认错序。
        proof=r['timing']
        allowed=src['arrival_ok'] is True
        assert ('arrival' in out['read'])==allowed
        if not allowed:
            assert proof==dict(state='不可用',bounds=None,conflict=[],missing=[])
            assert r['relay'] is None
            pending.append('同步不可用')
        else:
            first,last=src['arrival']
            assert tuple(proof['raw'])==(first,last)
            if None not in (first,last) and first>last:
                conflicts.append('到达界冲突')
                assert r['relay'] is None and proof['bounds'] is None and proof['state']=='冲突'
            else:
                assert tuple(proof['bounds'])==(first,last)
                assert tuple(r['relay'])==tuple(None if v is None else limit-v for v in (last,first))
                if first is None:
                    missing.append('最早界')
                if last is None:
                    missing.append('最晚界')
                assert proof['state']==('缺证' if missing else '已知')
                if first is not None and first>limit:
                    fail.append('同步')
                elif last is None or last>limit:
                    pending.append('同步待核' if missing else '同步跨界')
            assert proof['conflict']==conflicts and proof['missing']==missing
        if src['accept_at'] is None or src['accept_at']>src['cut']:
            pending.append('确认')
            missing.append('确认')
        cap=src['capacity']
        if cap is None:
            pending.append('单派')
            missing.extend(['单派','容量'])
        elif cap<4:
            fail.append('单派')
        assert r['west']['state']==('待' if cap is None else '否' if cap<4 else '可')
        # 此组 T0 只改回单。净款九木，团队可用为实收减三。
        paid=src['transfer'][1]
        if paid is None:
            missing.append('receipt')
            pending.append('team_floor')
        elif paid>9:
            conflicts.append('实收超净款')
        elif paid<3:
            fail.append('team_floor')
        want='否' if fail else '冲突' if conflicts else '待' if pending else '可'
        co=r['cooperation']
        assert co['state']==want and co['conflict']==conflicts,(src,co)
        for k,items in (('fail',fail),('missing',missing),('pending',pending)):
            assert sorted(co[k])==sorted(items),(k,src,co,items)
        assert r['answer']==(['X11.c'] if want=='可' else [])
        return want
    for stop in (24999,25000,25001):
        times=(None,stop-1,stop,stop+1)
        for first,last,receipt,cap,accept,right in product(
                times,times,(None,2,3,9,10),(3,4,None),(None,20000,20001),(False,True)):
            patch=dict(arrival=(first,last),transfer=(10,receipt,7),capacity=cap,accept_at=accept,
                       arrival_ok=right,overlap=30000-stop)
            src,out,_=move(base,orig,patch)
            marks[verify(src,out)]+=1
            assert wire(move(src,out,{k:base[k] for k in patch})[1])==wire(orig)
    print('截止与重叠、授权、双界、确认、容量、实收及反改',sum(marks.values()),wire(marks))


    # 相同任务先引入两种矛盾，再分别纠正最早、最晚或金额。每一步只给该项变化。
    from itertools import permutations
    changes=0
    raw=dict(arrival=(25001,25000),transfer=(10,10,7))
    for cap,receipt,fix,first in product((3,4,None),(None,19000),
                                          ((25000,25000),(25001,25001)),(True,False)):
        start,frame,_=move(base,orig,dict(capacity=cap,accept_at=receipt))
        a,b=start,frame
        order=('arrival','transfer') if first else ('transfer','arrival')
        for key in order:
            a,b,_=move(a,b,{key:raw[key]})
            verify(a,b)
        assert len(b['result']['cooperation']['conflict'])==2
        for step,k in enumerate(order):
            a,b,kept=move(a,b,{k:fix if k=='arrival' else start[k]})
            verify(a,b)
            assert {'west','fallback','promise'}<=kept
            assert ({'account','funding','ledger'} if k=='arrival' else {'relay','timing'})<=kept
            assert len(b['result']['cooperation']['conflict'])==1-step
        assert wire(move(a,b,{'arrival':start['arrival']})[1])==wire(frame)
        changes+=1
    for order in permutations(('arrival','transfer','capacity','accept_at')):
        a,b,_=move(base,orig,raw|dict(capacity=3,accept_at=None))
        verify(a,b)
        for name in order:
            a,b,_=move(a,b,{name:base[name]})
            verify(a,b)
        assert wire(b)==wire(orig)
        changes+=1
    # 撤单项权，失权期间换原件，复权只能取新的修订。未读替换不得泄露。
    for key,value in (('arrival',(25000,25000)),('arrival',(25002,25000)),('arrival',(None,25001))):
        a,b,_=move(base,orig,raw|dict(capacity=3,accept_at=None))
        for auth in (False,None):
            c,d,_=move(a,b,dict(arrival_ok=auth))
            verify(c,d)
            e,f,kept=move(c,d,{key:value})
            assert wire(f)==wire(d) and set(kept)==set(d['result'])
            g,h,_=move(e,f,dict(arrival_ok=True))
            verify(g,h)
            assert tuple(h['result']['timing']['raw'])==value
            changes+=1
    a,b,_=move(base,orig,raw)
    for mode in ('单挑',None):
        src,out,_=move(a,b,dict(mode=mode))
        verify(src,out)
        assert wire(move(src,out,dict(mode='团队'))[1])==wire(b)
    for key,value,expected in [('permit',False,'不可用'),('build','课2','错版'),('budget',False,'超时')]:
        src,out,_=move(a,b,{key:value})
        assert out['result']=={'answer':expected}
        assert {'arrival','transfer','timing','fallback','jobs'}.isdisjoint(out['read'])
        assert wire(move(src,out,{key:base[key]})[1])==wire(b)
    for revoked,status in [('comms_ok','确认待核'),('recipient','本席回执待核')]:
        src,out,_=move(a,b,{revoked:False,'capacity':3})
        assert 'accept_at' not in out['read'] and 'arrival' in out['read']
        assert out['result']['cooperation']==dict(state='否',fail=['单派'],conflict=['到达界冲突','实收超净款'],
                                                 missing=[status],pending=[status])
        assert wire(move(src,out,{revoked:True,'capacity':4})[1])==wire(b)
    for invalid in ((False,1),(0,1.0),(-1,0),(1,),(),True):
        src,out,_=move(base,orig,dict(arrival=invalid))
        r=out['result']
        assert r['relay'] is None and not r['answer']
        assert r['cooperation']['conflict']==['到达界格式冲突']
        assert wire(move(src,out,dict(arrival=base['arrival']))[1])==wire(orig)
    print('单端、双冲突及修复顺序，含失权换源',changes,'条路径，另验外层关停、确认和错形')


def adjacent_windows():
    choice=local('2-choice')
    base,orig,move=choices_replay(choice)
    counts=Counter()
    def test(group,patch):
        new,out,_=move(base,orig,patch)
        assert wire(move(new,out,{k:base[k] for k in patch})[1])==wire(orig)
        counts[group]+=1
        return out['result'],set(out['read'])

    def inverted(x):
        return None not in x and x[0]>x[1]
    def gaps(v,label):
        return [label+pos for t,pos in zip(v,('下端','上端')) if t is None]
    def diff(x,y):
        return tuple(None if u is None or v is None else u-v for u,v in zip(x,reversed(y)))
    def proof(key,x,y,names,record):
        fields=names[key]
        bad=[label+'冲突' for pair,label in zip((x,y),fields) if inverted(pair)]
        assert record['conflict']==bad
        assert sorted(record['missing'])==sorted(gaps(x,fields[0])+gaps(y,fields[1]))
        return bool(bad)

    # 续压要求严格先手，相持时另有一条独立修复路。
    names={'p':('起效界','恢复界'),'m':('己方进度界','敌方进度界')}
    points=list(product((None,1225999,1226000,1226001),repeat=2))
    for x,y in product(points,repeat=2):
        r,reads=test('续压',dict(effect=x,recovery=y,press=True,enemy=(9,12)))
        bad=proof('p',x,y,names,r['pressure_time'])
        if bad:
            state='冲突'
            assert r['window'] is None and r['sequence'][0]==state
        else:
            # 有效时间在非负域，未知下端可用零作保守界，原证仍缺端。
            lo,hi=diff((y[0] or 0,y[1]),(x[0] or 0,x[1]))
            assert tuple(r['window'])==(lo,hi)
            state='停压' if hi is not None and hi<=0 else '续压' if lo is not None and lo>0 else '待核'
            assert r['sequence'][0]==state
        assert r['answer']==(['X11.c','X12.c'] if state=='续压' else ['X12.c'])
        assert tuple(r['pressure_time']['raw']['effect'])==x
        assert tuple(r['pressure_time']['raw']['recovery'])==y
    points=list(product((None,7,9,10),repeat=2))
    for x,y in product(points,repeat=2):
        r,reads=test('局势',dict(ours=x,enemy=y))
        bad=proof('m',x,y,names,r['progress'])
        if bad:
            assert tuple(r['situation'])==('冲突',None)
            state='冲突'
        else:
            lo,hi=diff(x,y)
            state=('领先' if lo is not None and lo>2 else '落后' if hi is not None and hi< -2
                   else '相持' if None not in (lo,hi) and -2<=lo<=hi<=2 else '未知')
            assert r['situation'][0]==state and tuple(r['situation'][1])==(lo,hi)
        assert r['answer']=={'领先':['X11.c'],'落后':['X12.c'],'相持':['X11.c','X12.c']}.get(state,[])
        assert ('convert' in r)==(state in ('领先','相持'))
        assert ('repair_gap' in r)==(state in ('落后','相持'))
    broken={'effect':(1226000,1222000),'recovery':(1235000,1228000)}
    for cond in ({'press':False},{'press':True,'enemy':(14,15)},{'press':True,'floor':7}):
        r,reads=test('未开续压',broken|cond)
        assert set(broken).isdisjoint(reads) and {'sequence','window','pressure_time'}.isdisjoint(r)
        assert r['answer']==([] if 'floor' in cond else ['X12.c'] if 'enemy' in cond else ['X11.c'])
    r,_=test('续压另有硬否',broken|dict(press=True,flows=(8,9),reserve=None))
    assert len(r['pressure_time']['conflict'])==2 and r['window'] is None
    assert wire(r['sequence'])==wire(('停压',['净增'],['后线']))

    # 只取可核证的独立下界。触发晚于末限时即使耗时两端相反也已知必迟。
    costs=list(product((None,9999,10000,10001),repeat=2))
    for pair,ok,trigger,ready in product(costs,(True,False,None),
                                        (20000,30000,30001,None),(20000,30000,30001,None)):
        r,reads=test('独退',dict(signal=trigger,ready=ready,retreat_cost=pair,fallback_ok=ok))
        bad=inverted(pair)
        back=r['fallback']
        assert back['conflict']==(['撤改耗时冲突'] if bad else [])
        assert wire(r['cooperation'])==wire(orig['result']['cooperation'])
        assert tuple(back['raw'])==pair
        known=[v for v in (trigger,ready) if v is not None]
        upper=None if bad else pair[1]
        lower=0 if bad or pair[0] is None else pair[0]
        last=None if upper is None else 30000-upper
        slack=None if last is None or len(known)<2 else last-max(known)
        fail=['独守'] if ok is False else []
        if max(known,default=0)+lower>30000:
            fail.append('必迟')
        state=('否' if fail else '冲突' if bad else
               '可' if ok and slack is not None and slack>=0 else '待')
        assert back['latest']==last and back['slack']==slack
        assert back['fail']==fail and back['state']==state,(trigger,ready,pair,ok,back,fail,state)
        assert r['answer']==(['X11.c'] if state=='可' else [])
    # 左右救援要同时可派才可排序。西路单派只受西路自己的占用证据约束。
    p0,po,pstep=choices_replay(choice,'P02-')
    windows=[(20000,32000),(32000,20000),(20000,20000),(None,32000),(20000,None)]
    for west,east,cap in product(windows,windows,(3,4,None)):
        jobs=(('西',*west,choice['FOUR']),('东',*east,choice['FOUR']))
        change=dict(jobs=jobs,capacity=cap)
        r,_=test('占用',change)
        p,p1,_=pstep(p0,po,change)
        counts['双翼']+=1
        s=p1['result']
        assert wire(pstep(p,p1,{k:p0[k] for k in change})[1])==wire(po)
        clashes=[name+'占用时段冲突' for name,span in zip('西东',(west,east)) if inverted(span)]
        def solo(span):
            return ('否' if cap==3 else '冲突' if inverted(span) else
                    '可' if cap==4 and span==windows[0] else '待')
        assert sorted(r['joint']['conflict'])==sorted(clashes)
        assert wire(s['joint'])==wire(r['joint'])
        assert s['left']==r['west']['state']==solo(west) and s['right']==solo(east)
        assert r['cooperation']['state']==solo(west)
        assert r['cooperation']['conflict']==(['西占用时段冲突'] if inverted(west) else [])
        assert r['answer']==(['X11.c'] if solo(west)=='可' else [])
        expected=('单派不足' if cap==3 else '冲突' if clashes else
                  '右' if solo(west)==solo(east)=='可' else '待核')
        assert s['answer']==expected,(s['answer'],expected,change)
    # 同时有原件矛盾、余量矛盾、错账、缺确认和容量不足，按每种顺序逐一修复。
    from itertools import permutations
    delta=dict(transfer=(10,10,7),arrival=(25001,25000),capacity=3,accept_at=None,
               jobs=(('西',32000,20000,choice['FOUR']),choice['E']))
    units={'arrival':'到达界冲突','transfer':'实收超净款','jobs':'西占用时段冲突'}
    start,record,_=move(base,orig,delta)
    paths=0
    for order in permutations(delta):
        a,b=start,record
        remaining=set(order)
        for key in (*order,None):
            co=b['result']['cooperation']
            conflict=sorted(v for k,v in units.items() if k in remaining)
            missing=['确认'] if 'accept_at' in remaining else []
            status='否' if 'capacity' in remaining else '冲突' if conflict else '待' if missing else '可'
            assert sorted(co['conflict'])==conflict and co['missing']==co['pending']==missing
            assert co['fail']==(['单派'] if 'capacity' in remaining else [])
            assert co['state']==status and b['result']['answer']==([] if remaining else ['X11.c'])
            assert (b['result']['relay'] is None)==('arrival' in remaining)
            assert wire(b['result']['fallback'])==wire(orig['result']['fallback'])
            if key is not None:
                remaining.remove(key)
                a,b,_=move(a,b,{key:base[key]})
        assert wire(b)==wire(orig)
        paths+=1
    # 更长的重叠要求独立超出整段可用时间，或非负时间只能恰好取 0。
    for auth,pair in product((True,False),((0,0),(None,None),(1,0))):
        r,_=test('重叠超末限',dict(overlap=30001,arrival=pair,arrival_ok=auth))
        assert r['cooperation']['fail']==['同步'] and not r['answer']
        assert r['cooperation']['conflict']==(['到达界冲突'] if auth and pair==(1,0) else [])
    for pair,expected in (((0,0),'可'),((1,1),'否'),((None,None),'待'),((1,0),'冲突')):
        r,_=test('重叠恰末限',dict(overlap=30000,arrival=pair))
        assert r['cooperation']['state']==expected
    print('五项交错修复',paths,'种次序，各自单项重算和复原')
    print('相邻界的时序、缺端、独立项与反序恢复',sum(counts.values()),wire(counts))


def joint_readers():
    # 回到四个联审场景，不用原评语替代复算。
    d=local('1-discovery')
    for proof,reveal in product((106272,106273),(110999,111000)):
        result=d['forecast']((4141,6273),truth_at=proof,reveal=reveal)
        if proof>=106273 and reveal>=111000:
            assert result['scores']==[['待核',0,1273,[3000]],['待核',0,1859,[3000]]]
            assert not result['exclude']
        else:
            assert not result['scorable'] and 'exclude' not in result and 'scores' not in result
    m=local('2-training')
    for time,result in [(159999,'S'),(160000,'F')]:
        scene=m['scene'](m['BASE']|dict(camera=False,broken=149875,a=time))
        assert scene['recognition'] is scene['back'] is scene['visit'] is None
        assert (scene['recovery'],scene['A'],scene['both'])==(time-149875,160000-time,result)
    a=local('1-audit')
    add=a['FIRST']|dict(d1='h6')
    del add['b1']
    record=a['coverage'](add)
    assert (record['ratio'],record['done'],record['weakest'])==('3/7','ade',['操作'])
    c=local('2-choice')
    s0,so,smove=choices_replay(c,'S')
    inputs,manual,_=smove(s0,so,dict(matches=False,manual='攻',ask_quote=False))
    assert manual['result']['answer']['practice'] is True
    assert {'arrival','transfer','stated','options'}.isdisjoint(manual['read'])
    t0,to,tmove=choices_replay(c)
    patch=dict(transfer=(11,7,9),fee=2,personal_floor=-11,reserved=5)
    a,f,_=tmove(t0,to,patch)
    assert tuple(f['result']['ledger'])==(-11,11,0)
    for values,want in ((dict(reserved=6),[]),(dict(reserved=5),['X11.c']),
                        (dict(arrival=(25001,25000)),[]),(dict(arrival_ok=False),[]),
                        (dict(arrival_ok=True),[]),(dict(arrival=(25000,25000)),['X11.c'])):
        a,f,_=tmove(a,f,values)
        assert f['result']['answer']==want and f['result']['ledger'][2]==5-a['reserved']
        # 仅检查两个题域分离。练攻请求不读接力证，不从练攻反推接力可行。
        assert smove(inputs,manual,{})[1]['result']['answer']['practice'] is True
    assert wire(tmove(a,f,{k:t0[k] for k in [*patch,'arrival']})[1])==wire(to)
    print('四组联审回查，真值揭晓、实操时界、覆盖同率、接力复权和手选独立')


def ferry_reconstruction():
    # 用能逐项揭晓的完整材料建集合，再投影到每个挡住部分时点的读口。
    # 每一行串按 a…g 顺序写“采用、按期”。同一根的两次补点只算两个假设。
    from fractions import Fraction
    field,change=local('2-field'),local('2-change')
    facts=field['ingest'](field['exercise']())
    x=change['seed'](change['source']()[0])
    base=change['build'](x)
    names='abcdefg'

    def fraction(letters):
        return [letters.count('Y'),sum(v in 'NY' for v in letters)]

    def difference(row):
        a,b=[fraction([v for u,v in zip(row[::2],row[1::2]) if u==label]) for label in 'YN']
        if a[1] and b[1]:
            return str(Fraction(*a)-Fraction(*b))

    def check(edit,observed,worlds):
        y=x.copy()
        for i,part in edit.items():
            if 'start' in part:
                ident,scan,route,_=x['s'+i]
                y['s'+i]=(ident,part.get('scan',scan),part.get('route',route),part['start'])
            if 'arrival' in part:
                y['e'+i]=part['arrival']
        if 'g' in edit:
            y['scan.g']='closed@1'
        assert [y['s'+i][0] for i in names]==['m1','m2+m2r','m3','m4','m5','m6','']
        f=field['sample'](facts,edit)
        now=change['recompute'](x,y,base)[0]
        assert now==change['build'](y)
        assert change['recompute'](y,x,now)[0]==base
        assert all(now[k]==base[k] for k in ('X21.b','X22.c','X22.d'))
        v=change['values'](now)
        assert v['X21.a']['rates']==v['rates'] and v['X21.c']['original']==v['X21.a']
        assert all(v[k]==v['X21.c'] for k in ('index','cache','card','export'))
        assert ''.join(''.join(f['rows'][i][1:]) for i in names)==observed
        assert ''.join(v[i][1]+('U' if v[i][2] is None else 'Y' if v[i][2]<=0 else 'N')
                       for i in names)==observed
        use=observed[::2]
        bc='Y' if 'Y' in use[1:3] else 'N' if use[1:3]=='NN' else 'U'
        counts=[fraction(use),fraction(use[0]+bc+use[3:]),fraction(observed[1::2])]
        assert f['rates']==[f'{n}/{d}' if d else None for n,d in counts]+[difference(observed)]
        assert [v['rates'][k] for k in ('adopt','presence','arrival')]==counts
        assert v['rates']['delta']==difference(observed)
        expect={row:difference(row) for row in worlds}
        defined=[Fraction(d) for d in expect.values() if d is not None]
        bounds=[[z.numerator,z.denominator] for z in (min(defined),max(defined))] if defined else None
        for sheet in (f,v['rates']):
            pairs={''.join(t['pairs'][i] for i in names):t['delta'] for t in sheet['trials']}
            assert not sheet['issues'] and not sheet['stop_bounds']
            assert len(sheet['trials'])==len(pairs) and pairs==expect,(edit,expect.keys()-pairs.keys())
            assert sheet['undefined']==len(expect)-len(defined) and sheet['bounds']==bounds
        return f['rates'],bounds,f['undefined']

    # a～e 各给两种实启。每一对都包含原时点。f 为已证近路，不因遮住时点变为外路。
    points={'a':(1512000,1540000),'b':(1513000,1518001),'c':(1758000,1758001),
            'd':(1518000,1518001),'e':(1510000,1518001),'g':(1513000,1518001)}
    source={k:x['s'+k][3] for k in 'abcdef'}
    assert source==dict(a=1540000,b=1513000,c=1758000,d=1518000,e=1510000,f=1540000)
    assert x['sf'][2]=='short'
    complete={}
    for picks in product(*points.values(),(1560000,1560001)):
        starts=dict(zip(points,picks[:-1],strict=True))|{'f':1540000}
        edit={k:dict(start=starts[k]) for k in points}
        edit['e']['arrival']=picks[-1]
        edit['g'].update(scan='full',route='outer')
        result=''
        for k in names:
            start=starts[k]
            end=x['e'+k] if k!='e' else picks[-1]
            deadline=1800000 if k=='c' else 1560000
            assert max(x['p'+k][:2])<=start<=end
            result+=('Y' if k!='f' and start+42000<=deadline else 'N')+('Y' if end<=deadline else 'N')
        rates,*_=check(edit,result,{result})
        if picks==(1540000,1513000,1758000,1518000,1510000,1513000,1560001):
            assert rates==['5/7','4/6','3/7','-1/10']
        complete[result]=starts
    assert len(complete)==128

    groups={}
    for bits in product((0,1),repeat=6):
        gone=''.join(k for k,mask in zip('abcdef',bits) if mask)
        worlds={row for row,starts in complete.items()
                if all(starts[k]==t for k,t in source.items() if k not in gone)}
        observed=''.join('U' if j%2==0 and names[j//2] in gone else c
                         for j,c in enumerate('NNYYYNYYYUNYUN'))
        rates,bounds,undefined=check({k:dict(start=None) for k in gone},observed,worlds)
        for i in gone:
            assert groups[gone.replace(i,'')]<=worlds
        groups[gone]=worlds
        if gone=='c':
            assert rates==['3/5','3/5','3/6','1/2'] and bounds==[[-1,10],[3,4]]
        if gone=='d':
            assert bounds[1]==[5,12]
        if gone=='bcde':
            assert len(worlds)==64 and undefined==2 and bounds==[[-4,5],[4,5]]
    original=[s for k,s in groups.items() if 'a' not in k and 'f' not in k]
    assert len(original)==16 and sum(map(len,original))==324
    assert len(groups)==64 and sum(map(len,groups.values()))==1944
    print('七窗完整见证 128，按 64 种遮点逐项核 1944 项，含全审 16 种 324 项')


def ferry_certificates():
    # 独立铺开 d 的同一次实启，再在有缺段时另试未覆盖的及时点。
    # 窄窗逐毫秒。原 8001 毫秒窗取首、次、末、晚一及首达点，
    # 因题内只有一道及时界和至多一个互斥占点，这些代表值覆盖所有布尔结果。
    from fractions import Fraction
    field,change=local('2-field'),local('2-change')
    facts=field['ingest'](field['exercise']())
    x=change['seed'](change['source']()[0])
    base=change['build'](x)
    def move(src,old,patch):
        y=src|patch
        state=change['recompute'](src,y,old)[0]
        assert state==change['build'](y)
        assert change['recompute'](y,src,state)[0]==old
        return y,state
    lo=1510000
    counts=Counter()
    for width,route,required in product((0,1,8000),('outer','short','unknown'),(False,True)):
        hi=lo+width
        due=hi+42000
        token={0:'d-point@2',1:'d-pair@2',8000:'closed@1'}[width]
        signs={'覆盖':token,'缺扫':token,'未扫':None,
               '异窗':'closed@1' if width!=8000 else 'd-point@2','缺证':None,
               '排及时':'empty timely@2','排全部':'none ever@2'}
        for mode,cap in product(signs,(0,1,2,8000,8001,None)):
            arrival=lo+cap if cap is not None else None
            scan={'缺扫':'gap','未扫':'unscanned'}.get(mode,'full')
            matched=mode=='覆盖' or width==8000 and mode in ('排及时','排全部')
            scope=('d','G1',lo,hi if matched else hi+1)
            edit=dict(start=None,route=route,started=required,deadline=due,arrival=arrival,
                      scan=scan,scope=scope,empty=mode=='排及时',never=mode=='排全部')
            patch={'sd':('m4',scan,route,None),'started.d':required,'scan.d':signs[mode],
                   'pd':(*x['pd'][:2],due,*x['pd'][3:]),'ed':arrival}
            _,state=move(x,base,patch)
            v=change['values'](state)
            assert 'ed' not in state['Cd'][1] and 'result.d' not in state['Cd'][1]
            assert ('scan.d' in state['Cd'][1])==(scan=='full')
            assert ('result.d' in state['d'][1])==(arrival is not None)
            assert all(state[k]==base[k] for k in ('X21.b','X22.c','X22.d'))
            assert v['X21.c']['original']==v['X21.a'] and v['rates']==v['X21.a']['rates']
            assert all(v[k]==v['X21.c'] for k in ('index','cache','card','export'))
            sheet=field['sample'](facts,{'d':edit})
            witness=set()
            end=arrival if arrival is not None else due
            slots=[t for t in {lo,lo+1,hi,hi+1,end} if t<=end]
            starts=slots if required else slots+[None]
            for path,first in product(('outer','short') if route=='unknown' else (route,),starts):
                if matched and mode=='排全部' and first is not None:
                    continue
                later=[] if matched else [t for t in slots if t!=first and t<=hi]
                for extra in [None]+later:
                    adopted=extra is not None or first is not None and first<=hi and path=='outer'
                    if adopted and matched and mode=='排及时':
                        continue
                    for hit in ('NY' if arrival is None else 'Y'):
                        witness.add(('Y' if adopted else 'N')+hit)
            # 除 d 之外，e 可按期或不按期，g 可采用或不采用，均有前题完整见证。
            expected={}
            for pair,e,g in product(witness,'YN','YN'):
                row=('NN','YY','YN',pair,'Y'+e,'NY',g+'N')
                def frac(u):
                    return Fraction(row.count(u+'Y'),sum(p[0]==u for p in row))
                expected[row]=frac('Y')-frac('N')
            extrema=[min(expected.values()),max(expected.values())] if expected else []
            bounds=[[r.numerator,r.denominator] for r in extrema] or None
            conflict=not witness
            blank=matched and mode in ('排及时','排全部')
            prefix='N' if blank and not (mode=='排全部' and required) else 'U'
            obs='U' if conflict else prefix
            hit='U' if arrival is None else 'Y'
            assert v['Cd']==prefix and v['d'][1]==obs and v['d'][2]==(None if arrival is None else arrival-due)
            assert sheet['rows']['d']==('Y',obs,hit)
            issues={'d':{'action':'START_CONFLICT','result':None}} if conflict else {}
            for report in sheet,v['rates']:
                assert report['blocked']==('d' if conflict else '') and report['stop_bounds']==conflict
                assert report['issues']==issues and report['undefined']==0
                rows={tuple(t['pairs'][k] for k in 'abcdefg'):Fraction(t['delta']) for t in report['trials']}
                assert rows==expected and len(rows)==len(report['trials']) and report['bounds']==bounds,patch
            counts[mode]+=1
            counts['冲突']+=conflict
    assert sum(counts.values())-counts['冲突']==756
    print('d 同次与缺扫另次逐点检验 756，含证据相冲',counts['冲突'])

    # 复权先重核新题，不能沿用撤权前的签章。查空和“覆盖但缺点”不能相互替代。
    assert field['sample'](facts,omit='f')['rates']==['4/5','3/4','2/5','2/3']
    for denied in (False,None,1,'yes'):
        assert field['sample'](None,permit=denied)==dict(status='DENIED')
    for grant in ((2,False),(1,1),(3,None),(True,True),(2,True),None):
        off,stopped=move(x,base,{'f.license':grant})
        assert stopped['Qf'][0] is None
        assert not {'pf','sf','ef','scan.f','started.f','task.f','result.f'}&{u for u,_ in change['edges'](stopped)}
        assert stopped['rates'][0]['bounds']==[[2,5],[3,4]]
        changed,frozen=move(off,stopped,{'sf':('m6','full','short',None),'started.f':True})
        assert frozen==stopped
        restored,gap=move(changed,frozen,{'f.license':(3,True)})
        _,full=move(restored,gap,{'scan.f':'closed@3'})
        for state,scope,admissible,bounds in ((gap,None,{'NY','YY'},[[-1,10],[4,5]]),
                (full,('f','G1',1511000,1518000),{'NY'},[[-1,10],[5,12]])):
            f=field['sample'](facts,{'f':dict(start=None,started=True,scope=scope)})
            assert f['rows']['f']==('Y','U','Y') and state['f'][0][1]=='U'
            assert 'started.f' in state['rates'][1]
            for report in f,state['rates'][0]:
                assert report['bounds']==bounds and {p['pairs']['f'] for p in report['trials']}==admissible
    print('弃旧签章，撤权六种，封闭改源，复权补新证，逐步反算')

    # c 迟到。补一张“确有此启”不改变数值，却会替换缺件摘要。
    # 剪掉另一路的读边可能连摘要都不影响，仍须用实读图识别。
    src,before=move(x,base,{'sc':('m3','full','outer',None)})
    next_src,after=move(src,before,{'started.c':True})
    refreshed={'rates','limits','X21.a','X21.c','export','index','card','cache'}
    assert change['values'](before)==change['values'](after)
    assert {k for k in after if after[k]!=before[k]}==refreshed
    for edge,out in ((('started.c','rates'),refreshed),(('scan.c','Cc'),set())):
        trace={}
        change['recompute'](src,next_src,before,omit=edge,trace=trace)
        assert trace==dict(accepted=False,missing=[edge],extra=[],different=sorted(out))
    print('仅增实启存在证，八处换证不换答，删边两处均检出')


def ferry_adapter():
    # 10D 的单窗函数只接已核行。覆盖标志不足以判否的 11D 新题不送该函数。
    path=K.parent/'10-cross-match/10D.py'
    assert sha256(path.read_bytes()).hexdigest()=='40d9d8e7b514dfb279e3f1ce46dc79f047602781e03858de34f52a19915d95ed'
    upstream=runpy.run_path(str(path))
    field,change=local('2-field'),local('2-change')
    facts=field['ingest'](field['exercise']())
    x=change['seed'](change['source']()[0])
    tally=Counter()
    for i,route in product('abcdefg',('outer','short','unknown')):
        key=upstream['DESIGN']['task_windows'][i]['key']
        opened,upper=upstream['ACTION_WINDOWS'][tuple(key)]
        assert (opened,upper)==x['task.'+i]
        ready,free,due,*_=x['p'+i]
        last=due-42000
        for proof in ('查空','缺扫','未扫','仅覆盖','路线未证'):
            if proof=='路线未证' and route!='unknown':
                continue
            scan={'缺扫':'gap','未扫':'unscanned'}.get(proof,'full')
            point=last if proof=='路线未证' else None
            known_empty=proof=='查空'
            stamp=None if scan!='full' else 'empty timely@2' if known_empty else 'C5@1' if i=='a' else 'closed@1'
            # 给已证首达，限定为本任务且不早于可动。无其他同刻约束。
            assert max(ready,free,opened)<=last<due and (upper is None or due<upper)
            sheet=field['sample'](facts,{i:dict(scan=scan,empty=known_empty,start=point,route=route,arrival=due)})
            y=x|{'s'+i:(x['s'+i][0],scan,route,point),'scan.'+i:stamp,'e'+i:due}
            report=change['build'](y)['rates'][0]
            options={'NY'} if known_empty or proof=='仅覆盖' and route=='short' else {'NY','YY'}
            assert report['labels'][i]==sheet['rows'][i][1]==('N' if known_empty else 'U')
            for result in sheet,report:
                assert {t['pairs'][i] for t in result['trials']}==options
            if proof=='仅覆盖':
                tally['仅本题']+=1
                continue
            row=dict(zip(upstream['KEY'],key,strict=True))
            row.update(key=key,eligible=True,receipt_ms=ready,free_ms=free,goal_ms=opened,latest_ms=last,
                       deadline_ms=due,arrival_ms=due,on_time=True,start_ms=point,route=route,scan=scan,
                       refs={},adopt=False if known_empty else None)
            assert upstream['attributed_start'](row)==point and upstream['result_reason'](row,due) is None
            actual={('Y' if u else 'N')+('Y' if h else 'N') for u,h in upstream['completion_options'](row)}
            assert actual==options
            tally['共同域']+=1
    assert tally=={'共同域':70,'仅本题':21}
    print('七窗交接，单独查验 10D 适用域',wire(tally))


def teaching_intervals():
    # 例一的余量原算式只用于完整非负整数秒。正式演算保留单边约束。
    field,training,choice=local('2-field'),local('2-training'),local('2-choice')
    timing,check,keep=map(field.get,('timing','timing_proof','keep'))
    row=training['c04']
    points=(None,21,22,26,27,28,35)
    for s,e,a,b in product(points,repeat=4):
        span=None
        if any(lo is not None and hi is not None and hi<lo for lo,hi in ((s,e),(a,b))):
            status='冲突'
        elif None in (s,e,a,b):
            status='待核'
        else:
            status='完整'
            span=[1000*(s-b),1000*(e-a)]
        proof=check((s,e),(a,b))
        assert proof['status']==status and proof['window_ms']==timing((s,e),(a,b))==span
        gate=keep(span,25,5,True,True)
        assert gate[0]==('待核' if span is None else '候选' if span[0]>0 else '停' if span[1]<=0 else '待核')
        if span is None:
            assert keep(None,-1,5,True,True)==('停',['净增'],['时机'])
    for malformed in ([28],(28,29,30),(-1,42),(True,28),(21.0,27),('7',8),(0,2**63),'23'):
        for args in ((malformed,(22,26)),((28,35),malformed)):
            assert check(*args)['status']=='拒收' and timing(*args) is None
        assert row(malformed)==[None,None,None,None,'拒收',None,False]
    assert keep((6000,5000),25,5,True,True)==('待核',[],['时机'])
    for denied in (False,None,1,'yes'):
        assert check(object(),permit=denied)==dict(status='不可用',window_ms=None)
        assert timing(object(),permit=denied) is None and row(object(),right=denied)==BLOCK
    root,base,move=choices_replay(choice)
    for s,e,press in product(points,points,(False,True)):
        source,old,_=move(root,base,dict(press=press))
        t=tuple(1200000+1000*n if n is not None else None for n in (s,e))
        changed,new,_=move(source,old,dict(recovery=t))
        assert wire(move(changed,new,dict(recovery=source['recovery']))[1])==wire(old)
        if not press:
            assert wire(old)==wire(new) and 'recovery' not in new['read']
            continue
        r=new['result']
        reverse=None not in (s,e) and s>e
        assert bool(r['pressure_time']['conflict'])==reverse
        if reverse:
            assert r['window'] is None
        else:
            assert list(r['window'])==[(t[0] or 0)-1226000,None if e is None else t[1]-1222000]
        assert bool(r['answer'])==(not reverse and s is not None and s>26)
    # 把 C04 原窗用可见毫秒集合表示，先验原窗，再与目标有效期及截止相交。
    stamps=(None,399999,400000,405000,407000,407001,460000,460001)
    for s,e,full in product(stamps,stamps,(True,False,None)):
        visible=[]
        if None in (s,e):
            status='待核'
        elif s>e:
            status='冲突'
        else:
            visible=[p for p in range(400000,407001) if s<=p<e]
            status=('现见' if 407000 in visible else '时效待核') if visible else '未见' if full else '待核'
        want=[None,None,None,None,status,None,False]
        if visible:
            want[:4]=[visible[0] if full else None,visible[0],visible[-1],407000-visible[-1]]
        assert row((s,e),full=full)==want
    assert row((405000,404999))[4]=='冲突' and row((405000,405000))[4]=='未见'
    assert row(None)[4]=='待核'
    print('课堂时机 2401 组，正式分支 98 组，C04 可见集合 192 组，另核域错与禁读')



# 固定原件审计。原件装载区只在这里持有整行，按 09F 子句定位分别取时点。
# time/1 只演示信号一项的受限投影，计划、可调、路表另用 10A 复算。
TIME_TASK='W/F1/time/1'
AUDIT_TASK='W/F1/receipt-audit/1'
SIGNAL_KEYS=('E06.seen','E06.d')
SIGNAL_CONTEXT=dict(match='FG-01',build='G1',task='FG-01/A/1',signal='risk',seat='A',question='FG-01/A/1/S',
                    branch='observed',clock='game-ms',edition='F1')


def signal_source(raw,lines,name):
    import re
    # 限定本合成原件的两个不可互换的子句。拒收错行、错持有者和错用途。
    fields={
        'E06.seen':('scout','仅侦察单位观察',
                    r'^\| d \| (\d\d:\d\d) 玩家一的侦察单位观察到玩家二的三名骑兵向 F 移动，'),
        'E06.d':('A','决策端收到三骑动向且有效',r'，(\d\d:\d\d) 该信息送达决策端且仍有效。')}
    scope,part,pattern=fields[name]
    locator=raw['atoms'][name]
    if locator!=dict(scope=scope,part=part,line=71):
        return None
    times=re.findall(pattern,lines[locator['line']-1])
    if len(times)!=1:
        return None
    minute,second=map(int,times[0].split(':'))
    if second>=60:
        return None
    return dict(match=raw['fixture']['match'],build=raw['fixture']['build'],
                task=raw['case']['task_root'],signal='risk',seat=raw['case']['seat'],question=raw['case']['question'],branch=raw['branch'],
                clock=raw['clock'],edition='F1',atom=name,scope=scope,
                stamp=(minute*60+second)*1000)


def signal_view(read,question,rights):
    """rights 代表本用途、本代次已验明的读权。揭晓、消息内容和全局许可均不在此授权。"""
    if question not in (TIME_TASK,AUDIT_TASK) or question not in rights:
        return None
    keys=SIGNAL_KEYS if question==AUDIT_TASK else ('E06.d',)
    if not set(keys)<=rights:
        return None
    values=[]
    for key in keys:
        record=read(key)
        value=record.get('stamp') if isinstance(record,dict) else None
        expected=dict(SIGNAL_CONTEXT,atom=key,scope='scout' if key=='E06.seen' else 'A')
        if type(value) is not int or not 0<=value<=1512000 or record!=dict(expected,stamp=value):
            return None
        values.append(value)
    if question==TIME_TASK:
        return dict(delivered_ms=values[0])
    seen,receipt=values
    # 本卡无等时先序补证。只在原观察严格在前时报告差值。
    if seen>=receipt:
        return None
    return dict(seen_ms=seen,delivered_ms=receipt,elapsed_ms=receipt-seen)


def signal_review(raw,lines):
    def read(name):
        return signal_source(raw,lines,name)
    base={name:read(name) for name in SIGNAL_KEYS}
    allowed={TIME_TASK,AUDIT_TASK,*SIGNAL_KEYS}
    audit=signal_view(read,AUDIT_TASK,allowed)
    assert audit==dict(seen_ms=1510000,delivered_ms=1512000,elapsed_ms=2000)
    seat=signal_view(read,TIME_TASK,allowed)
    assert seat==dict(delivered_ms=1512000)
    # 同一人即使可揭晓、获准审计，也须按本问取证，不能把并集发给盲答或模型。
    flags=[TIME_TASK,AUDIT_TASK,*SIGNAL_KEYS,'reveal','C1.msg','E08.start','E08.arrive','E07.block']
    count=0
    for bits in product((False,True),repeat=len(flags)):
        grants={k for k,b in zip(flags,bits) if b}
        for task in (TIME_TASK,AUDIT_TASK,'reveal','unknown'):
            trace=[]
            def traced(name):
                trace.append(name)
                return read(name)
            out=signal_view(traced,task,grants)
            if task==TIME_TASK and bits[0] and bits[3]:
                assert trace==['E06.d'] and out==seat
            elif task==AUDIT_TASK and all(bits[1:4]):
                assert trace==list(SIGNAL_KEYS) and out==audit
            else:
                assert trace==[] and out is None
            count+=1
    assert count==2048
    malformed=0
    for key,record in base.items():
        for attr in record:
            wrong=('A' if record[attr]=='scout' else 'scout') if attr=='scope' else 'other'
            samples=(None,False,'1510000',-1,1510000.0) if attr=='stamp' else (None,wrong)
            for value in samples:
                damaged=base|{key:record|{attr:value}}
                assert signal_view(damaged.get,AUDIT_TASK,allowed) is None
                assert signal_view(damaged.get,TIME_TASK,allowed)==(seat if key=='E06.seen' else None)
                malformed+=1
        for attr,value in [('scope','A' if key=='E06.seen' else 'scout'),('line',72),('part','另句')]:
            copy=deepcopy(raw)
            copy['atoms'][key][attr]=value
            def damaged_source(k):
                return signal_source(copy,lines,k)
            assert signal_view(damaged_source,AUDIT_TASK,allowed) is None
            assert signal_view(damaged_source,TIME_TASK,allowed)==(seat if key=='E06.seen' else None)
            malformed+=1
        missing=base|{key:None}
        assert signal_view(missing.get,AUDIT_TASK,allowed) is None
        assert signal_view(missing.get,TIME_TASK,allowed)==(seat if key=='E06.seen' else None)
        malformed+=1
    # 两项同错钟或同串场也不接受。缺证与顺序冲突均不生成时差。
    for field in SIGNAL_CONTEXT:
        swapped={k:v|{field:'other'} for k,v in base.items()}
        assert signal_view(swapped.get,AUDIT_TASK,allowed) is None
        assert signal_view(swapped.get,TIME_TASK,allowed) is None
        malformed+=1
    producer=local('1')
    for x,y in product((1509999,1510000,1511999,1512000,1512001),repeat=2):
        moved={k:base[k]|{'stamp':t} for k,t in zip(SIGNAL_KEYS,(x,y))}
        expected=None if x>=y or y>1512000 else dict(seen_ms=x,delivered_ms=y,elapsed_ms=y-x)
        assert signal_view(moved.get,AUDIT_TASK,allowed)==expected
        assert signal_view(moved.get,TIME_TASK,allowed)==(dict(delivered_ms=y) if y<=1512000 else None)
        both=producer['AUDIT_BINDING']
        proofs={k:both|dict(source=k,at_ms=v['stamp']) for k,v in moved.items()}
        check=producer['evidence_clock'](proofs.get,rights=['audit-seen','observed-prefix'],audit=True)
        assert (check['state']=='OK')==(expected is not None)
        assert check.get('gap_ms')==(y-x if expected else None)
    # 直接改原件的可见子句与相邻隐藏子句，验证同处第 71 行也不会由一个读口拿到两点。
    # 原始文件不变，此处只改课堂取件器的内存输入。
    cases=0
    for (a,x),(b,y) in product([('25:10',1510000),('25:11',1511000),('25:12',1512000),
                                ('25:13',1513000),('25:60',None),('缺',None)],
                               [('25:09',1509000),('25:11',1511000),('25:12',1512000),
                                ('25:13',1513000),('25:60',None),('缺',None)]):
        variant=lines.copy()
        variant[70]=variant[70].replace('25:12',b).replace('25:10',a)
        def replay_signal(k):
            return signal_source(raw,variant,k)
        for k,stamp in zip(SIGNAL_KEYS,(x,y)):
            assert replay_signal(k)==(base[k]|{'stamp':stamp} if stamp is not None else None)
        sent=y is not None and y<=1512000
        pair=sent and x is not None and x<y
        assert signal_view(replay_signal,TIME_TASK,allowed)==(dict(delivered_ms=y) if sent else None)
        assert signal_view(replay_signal,AUDIT_TASK,allowed)==(
            dict(seen_ms=x,delivered_ms=y,elapsed_ms=y-x) if pair else None)
        cases+=1
    assert cases==36
    print('送达与侦察分取，分题读迹',count,'组，错证或缺证',malformed,'组，时序 25 组，原句交叉 36 组')
    return audit,seat


# 四处可投递原句及其紧邻限制语。固定教材逐字复验，不用关键词筛“2 秒”误伤“42 秒”。
TIME_LINES={
    '11D-shared':('只用 25:12 本席的材料',
        '|只用 25:12 本席的材料|25:12 本人收到有效消息，整队可动。南外路保证可通，整队耗时四十二秒。计划最晚 26:00 到东门交接，含等时。最晚 25:18 启动，尚余 6 秒。|时间够用。能否离岗还要核警戒、接替与代价。仅凭这份时限答复，不能展开消息内容或断定近路被封|'),
    '11D1':('给讲解者的时限答复',
        '**给讲解者的时限答复。** 25:12 已有效收报，整队可动。南外路在期限内保证可通，含启动耗时 42 秒。交接期限 26:00 含等，最晚 25:18 启动，按时间还余 6 秒。留守未核。'),
    '11D2':('事前只问来不来得及',
        '- **事前只问来不来得及。** [时限题 W/F1/time/1](11A1.md)只取整队交接目标、有效送达、整队可动和外路条件。可答“25:12 已收到有效消息，整队可动。外路最晚 25:18 启动，尚余 6 秒。”这项答复不读消息正文、原始观察时刻、时龄或后续行动。提示、评分、模型输入和无障碍通道也不得借差值或引用带出这些内容。'),
    '11D2-change':('25:12 玩家一知道什么',
        '|25:12 玩家一知道什么|25:12 已收到有效消息，整队此时可动。按外路通行保证，要在 26:00 前完成交接（含等时），最晚 25:18 启动，尚余 6 秒。|[时限题](11A1.md)只取目标、有效送达、可动与外路条件。[09C](../09-ai-review/09C.md) 的 C1.msg 内容、原始观察审计、事后揭晓、行动、结果和全局材料分别验权。送达凭据不授权展开消息内容，揭晓不授权审计。原观察及时龄不进本题、解释、评分或模型。若问能否离岗，另核警戒、接替和代价|')}


def time_wording():
    def verified(name,page):
        marker,expected=TIME_LINES[name]
        # 只核选中的教学行，整份讲解者底稿不属于可投递投影。
        return page.count(marker)==1 and [r for r in page.split('\n') if marker in r]==[expected]
    trials=0
    for name,(_,template) in TIME_LINES.items():
        page=(K/(name+'.md')).read_text(encoding='utf-8')
        assert verified(name,page),name
        changes=[template.replace('25:18','25:17'),template.replace('6 秒','8 秒'),
                 '',template+'\n'+template,template+'|25:10|',template+'<!--1510000-->']
        for extra in ('25:10。','25 分 10 秒。','侦察时刻 1510000。','观察后 2 秒。','已过两秒。','早 2000 毫秒。',
                      '收报前二千毫秒。','观察到最晚启动相隔八秒。','原卡 E06.seen。','消息是三骑向 F 移动。',
                      '近路已封。','25:34 控制。','25:36 确认。','25:40 启动。','26:22 实到。',
                      '[原始时间](#25:10)','<br>原观察时间','\n补充观察时刻。'):
            changes.append(template.replace('25:18',extra+'25:18'))
        for changed in changes:
            assert not verified(name,page.replace(template,changed)),(name,changed)
            trials+=1
        assert verified(name,page)
    print('时限答句逐字核',len(TIME_LINES),'处，纯正文换值、混入、重复或删除拒绝',trials,'次')


def time_grants(study):
    # 直接复取同一版 10A 前缀。除时点外完整比对其余值，防止把差值藏进别栏。
    expected=dict(goal_ms=1488000,deadline_ms=1560000,inclusive=True,delivered_ms=1512000,
                  release_ms=1512000,route='S',travel_ms=42000,guaranteed=True,
                  evidence=['E06.a','E06.b','E06.c','E06.d'])
    totals=[]
    for fact,state in [('F1','base'),('F1-withdraw','withdraw'),('F1','recover')]:
        grant=study['data']['issued_grants'][state]
        scope=sorted(grant['scope'])
        permitted=denied=0
        for bits in product((False,True),repeat=len(scope)):
            rights=[key for key,on in zip(scope,bits) if on]
            trace={}
            try:
                row=study['ask'](grant|{'scope':rights},fact,'prefix',trace)
            except ValueError as err:
                assert str(err)=='DENIED' and 'observed-prefix' not in rights and not trace
                denied+=1
                continue
            assert 'observed-prefix' in rights
            withdrawn=state=='withdraw'
            valid=expected|dict(delivered_ms=None,evidence=expected['evidence'][:3]) if withdrawn else expected
            assert wire(row)==wire(valid)
            latest=row['deadline_ms']-row['travel_ms']
            ready=None if row['delivered_ms'] is None else max(row['delivered_ms'],row['release_ms'])
            assert (latest,None if ready is None else latest-ready)==(1518000,None if withdrawn else 6000)
            permitted+=1
        totals.append((permitted,denied))
    assert totals==[(8,8),(4,4),(8,8)]
    print('事前前缀发证、撤回、重取，许可与拒绝',totals)


def arrival_sources():
    """仅核本版合成原题。先逐项还原句义，再与摘要绑定的外部登记对照。"""
    import csv
    import re

    def read(path,expected):
        source=path.read_bytes()
        assert sha256(source).hexdigest()==expected,path.name
        return source.decode('utf-8')

    files=K.parent/'09-ai-review'
    raw=json.loads(read(files/'09F-input.json',
        '06fc182eb25e0d3dad441d9e679fed91efe0cd39c74cf61a8e0c3f511d176a3c'))
    assert raw['source']=='docs/architecture/ai-review/evidence.md'
    lines=read(K.parents[2]/raw['source'],raw['sha256']).splitlines()
    clock=json.loads(read(files/'bridge.json',
        '3baa8069441e1f3564b52f61fa5b47f70f32f54ea584972dfb1e97e5cea1c16d'))
    research=json.loads(read(K.parent/'10-cross-match/10A-data.json',
        '4210e4a3ee89723dc660d39779e2f14535599d53228f3ccf4cacdde929fe48c7'))
    lesson=json.loads(read(K.parent/'12-wiki-data/12F-window.json',
        'b73340aea69abb873bfde168944ff3606ec54b2e265f8e8bc5f85ca83b9959da'))['teaching']

    def item(name,scope):
        assert name not in (*SIGNAL_KEYS,'E06.open')  # 此行禁走整行回传
        locator=raw['atoms'][name]
        assert locator['scope']==scope
        return lines[locator['line']-1]

    def ms(stamp):
        m,s=map(int,stamp.split(':'))
        assert m>=0 and 0<=s<60
        return (60*m+s)*1000

    def pick(key,pattern,scope='process'):
        match=re.search(pattern,item(key,scope))
        assert match,key
        return match.groups()

    assert '西坡 W、渡口 F、南外路 S、东门 G、内侧 I' in item('E01.game','public')
    assert '道路 W–F–G 和 W–S–G 分开。末端集合点在门内' in item('E01.game','public')
    assert 'a9–a12 自 24:40 在 W 警戒' in item('E06.c','A')
    set_at,limit=pick('E06.a',r'(\d\d:\d\d) 玩家一的训练计划要求西坡四骑整队最晚 (\d\d:\d\d) 到东门交接，允许等时','A')
    audit,seat=signal_review(raw,lines)
    # 本段只在受托原件区合查，审计原件和本席输出必须分别取回。
    assert audit['seen_ms']==clock['prior']['seen_ms']==raw['case']['seen_ms']
    receipt_ms=seat['delivered_ms']
    assert receipt_ms==audit['delivered_ms']==clock['prior']['delivered_ms']==raw['case']['delivered_ms']
    control,end=pick('E07.block',r'(\d\d:\d\d) 到 (\d\d:\d\d) 玩家二控制 F，近路有实际阻断')
    notice,=pick('E07.receipt',r'玩家一的通行确认在 (\d\d:\d\d) 送达')
    start,road=pick('E08.start',r'(\d\d:\d\d) 同序列下令、受理并启动，查询确认近路被封，选择 (\w)。')
    arrived,target,side=pick('E08.arrive',r'四骑 (\d\d:\d\d) 到 (\w) (内侧|外侧)，')
    breach,=pick('E09.breach',r'门体破坏事件 (\d\d:\d\d)，玩家二取得入口控制权')
    assert (road,target,side)==('S','G','内侧')
    point=ms(arrived)
    late=point-ms(limit)
    delay=point-ms(breach)
    assert (point,late,delay)==(1582000,22000,12000)
    assert audit['seen_ms']<receipt_ms<ms(control)<ms(notice)<ms(start)<ms(limit)<ms(breach)<point<ms(end)
    assert clock['branch']==raw['branch']=='observed' and clock['clock']==raw['clock']=='game-ms'
    case=raw['case']
    assert clock['match']==raw['fixture']['match']=='FG-01'
    assert clock['actor']==case['seat']=='A' and clock['task_root']==case['task_root']=='FG-01/A/1'
    assert clock['members']==case['actors']==['a9','a10','a11','a12']
    for leg,stamps in [('prior',dict(goal_ms=set_at,deadline_ms=limit)),
                       ('after',dict(ordered_ms=start,accepted_ms=start,started_ms=start,
                                     arrived_ms=arrived,breach_ms=breach))]:
        for name,value in stamps.items():
            assert ms(value)==clock[leg][name]==case[name]
    assert raw['basis']['E07.block']==[ms(control),ms(end)]
    assert clock['after']['blocked_ms']==ms(control) and clock['after']['confirmed_ms']==ms(notice)
    assert clock['prior']['inclusive'] is case['inclusive'] is True
    assert raw['basis']['E08.start']['selected_route_at_start']==case['route']==road
    assert raw['basis']['E08.journey']=={'uninterrupted':True}
    assert '未提供全程路径' in raw['atoms']['E08.journey']['part']

    # 同一场的研究映射只覆盖 a，12 的教材是事前课，不用于证明原局到场。
    assert research['route_binding']==dict(match=clock['match'],source='a',task_root=clock['task_root'],
        members=clock['members'],route=road,order='m1',start='E08/start',target=target+'/inside')
    assert research['task_windows']['a']['key']==['FG-01','U',1,'a',1]
    assert clock['research_alias']==dict(protocol='R-FERRY',item='V01',actor='U',slot=1,
                                          source='a',window=1,orders='m1',route='outer')
    assert clock['question']==case['question']==research['prior_binding']['question']=='FG-01/A/1/S'
    card=lesson['case-rule']
    assert card['association']=='FG-01/A' and card['track']=='observed'
    assert card['perspective']=='seat1' and card['at_ms']==card['cutoff_ms']==receipt_ms
    assert card['build']['id']==clock['build']==raw['fixture']['build']=='G1'
    lesson_path=lesson['case-material']['course']
    rules=lesson_path['rules']
    assert rules['party']==4 and lesson_path['ref']==card['rule'] and rules['endpoint']=='inclusive'
    travel=rules['preparation_ms']-(-1000*lesson_path['distance']//rules['speed_u_per_s'])
    assert travel==case['travel_ms']==clock['prior']['travel_ms']==42000
    assert ms(limit)-travel-max(case['release_ms'],receipt_ms)==6000
    assert point-ms(start)==42000  # 另算实启到实到，两者恰好数值相等。

    # 逐行查主张号、主语、来源和句子，不能把同一行的动作当成同一条证据。
    claims=list(csv.DictReader(read(files/'09F-claims.csv',
        'b7afef46a34b283fb73a64976922cb026d7802f33374276d0778a5ede7974d83').splitlines()))
    texts=list(csv.DictReader(read(files/'09F-sentences.csv',
        '3ba4bfb36f10b28b47fa593768090175360e95d0a7a0317854773ad7338c35cd').splitlines()))
    for ident,origin,phase,clause in [
            ('F402.1','E06.seen','process','25:10 侦察单位看到三名敌骑向渡口移动，'),
            ('F402.2','E06.d','prior_A','25:12 玩家一收到仍有效的消息，'),
            ('F402.3','E06.open','prior_A','已知近路当时可用，')]:
        rec,=[r for r in claims if r['claim']==ident]
        assert (rec['support'],rec['subject'],rec['phase'],rec['segment'])==(origin,'A',phase,clause)
    place='东门'+side
    target_rows={
        'F411.1':('A','E08.arrive',f'四骑于 {arrived} 抵达{place}，'),
        'F411.2':('A','E08.journey','途中记录显示四骑没有中断行军。'),
        'F412.1':('scene','E09.breach',f'东门于 {breach} 被突破，'),
        'F412.2':('A','E08.arrive E09.breach',f'四骑晚于破口 {delay//1000} 秒到达。'),
        'F413.1':('A','E06.a E08.arrive',f'四骑比计划交接时刻晚到 {late//1000} 秒。')}
    for claim,(who,proof,text) in target_rows.items():
        record,=[r for r in claims if r['claim']==claim]
        assert (record['subject'],record['support'],record['segment'],record['phase'])==(who,proof,text,'process')
        assert record['sentence']==claim[:4]
    for key in ('F411','F412','F413'):
        row,=[r for r in texts if r['id']==key]
        parts=[r for r in claims if r['sentence']==key]
        assert ''.join(r['segment'] for r in parts)==row['text']
        assert set(row['atoms'].split())=={v for r in parts for v in r['support'].split()}
    return dict(site=place,arrived_ms=point,deadline_ms=ms(limit),arrival_delta_ms=late,
                breach_ms=ms(breach),breach_delta_ms=delay)


def arrival_removal():
    # 上游算式只重建数字。地点另以原叙述、同队和措辞核验。
    path=K.parent/'09-ai-review/09F-recompute.py'
    assert sha256(path.read_bytes()).hexdigest()=='643727d40990fbaaa70437d3cef3cd57e405fd3f9c13494b5b131f981a0b47e0'
    source=runpy.run_path(str(path))
    original=source['original']()
    required={
        'F409.1':('E08.query',(1512000,1540000,True)),
        'F409.2':('E08.order',1540000),'F409.3':('E08.accept',1540000),
        'F409.4':('E08.start',1540000),
        'F409.5':('E08.order E08.accept E08.start E08.sequence',True),
        'F410.1':('E06.d E08.start',28000),'F410.2':('E07.receipt E08.start',4000),
        'F411.1':('E08.arrive',1582000),'F411.2':('E08.journey',True),
        'F412.2':('E08.arrive E09.breach',12000),'F413.1':('E08.arrive E06.a',22000),
        'F414.1':('E08.start E08.arrive',42000),
        'F414.2':('E08.start E08.arrive E08.query E08.journey',42000),
        'F414.3':('E08.start E08.arrive E08.query E08.journey E06.b',True),
        'F414.4':('E08.start E08.arrive E06.b',True)}
    keys=sorted({k for refs,_ in required.values() for k in refs.split()})
    assert len(keys)==12 and set(keys)<=original.keys()
    for flags in product((False,True),repeat=len(keys)):
        omitted={k for k,off in zip(keys,flags) if off}
        partial={k:v for k,v in original.items() if k not in omitted}
        got=source['rebuild'](partial)
        expected={key:v for key,(refs,v) in required.items() if omitted.isdisjoint(refs.split())}
        assert wire({k:got[k] for k in required if k in got})==wire(expected),omitted
        assert source['journey'](partial)[2] is None
    for a,b,c in product((-1,0,1),repeat=3):
        # 只改实到和两个参考点。独立核早晚一毫秒及三项平移时差值不变。
        v=source['rebuild'](original|{'E08.arrive':1582000+a,'E06.a':(1488000,1560000+b),
                                     'E09.breach':1570000+c})
        assert v['F413.1']==22000+a-b and v['F412.2']==12000+a-c
        assert v['F414.1']==42000+a and v['F411.1']==1582000+a
    assert source['original']()==original
    print('撤证与复原，12 项证据 4096 子集逐项核 15 个结论，另交叉实到和两项比较界 27 组')


def arrival_access(facts):
    path=K.parent/'10-cross-match/10A.py'
    assert sha256(path.read_bytes()).hexdigest()=='b60fa771a219b18fd1f18bd253710d4743d50b8eff486b68544c4d12e79bce89'
    study=runpy.run_path(str(path))
    grant=study['data']['issued_grants']['base']
    parts={}
    for stage,requested,licensed in product(('prefix','action','result'),('prefix','action','result'),(False,True)):
        auth=grant|{'scope':['observed-'+requested] if licensed else []}
        token=study['phase'].set(stage)
        seen={}
        try:
            try:
                row=study['ask'](auth,'F1',requested,seen)
            except ValueError as err:
                assert str(err)==('BLIND_ORDER' if licensed else 'DENIED') and not seen
                assert not licensed or stage!=requested
            else:
                assert licensed and stage==requested
                parts[stage]=row
        finally:
            study['phase'].reset(token)
    time_grants(study)
    assert set(parts['prefix']['evidence'])=={'E06.a','E06.b','E06.c','E06.d'}
    assert parts['prefix']['deadline_ms']==facts['deadline_ms']
    assert 'started_ms' not in parts['prefix'] and 'arrived_ms' not in parts['prefix']
    assert parts['action']['started_ms']==1540000 and 'arrived_ms' not in parts['action']
    # 研究口结果投影只给时刻和引用，不能单独提供抵达地点。
    assert parts['result']==dict(arrived_ms=facts['arrived_ms'],evidence=['E08.arrive'])
    point=dict(fact='F1',locator='E08/start',kind='effective_start',at_ms=1540000,
               side='A',units=['a9','a10','a11','a12'],route='S',target='G/inside',
               task_root='FG-01/A/1',whole_start=True)
    attempts=[dict(target=t) for t in ('F','G','G/outside','I','S','双汊渡口',None)]
    attempts+=[dict(side='B'),dict(units=['b4','b5','b6']),dict(task_root='FG-01/B/1'),
               dict(route='F'),dict(kind='arrival'),dict(at_ms=1582000),dict(whole_start=False)]
    for edit in attempts:
        try:
            study['check_binding'](grant,point|edit,parts['action'],'F1')
        except ValueError as err:
            assert str(err)=='CONFLICT'
        else:
            raise AssertionError(edit)
        assert study['check_binding'](grant,point,parts['action'],'F1')==('m1','outer')
    print('研究三步按权取证 18 条路径，原时刻换地点等 14 项拒绝并逐项恢复')


def arrival_wording(facts):
    # 八篇内选取 10 处原局到场句，另 1 处有明确前提的预计值。逐处重建，不靠相邻句相似。
    def stamp(ms):
        assert ms%1000==0
        m,s=divmod(ms//1000,60)
        return f'{m:02}:{s:02}'
    at=facts['arrived_ms']
    when=stamp(at)
    exact=f'{when}（{at} 毫秒）'
    place=facts['site']
    late=facts['arrival_delta_ms']//1000
    goal=stamp(facts['deadline_ms'])
    gap=facts['breach_delta_ms']//1000
    quoted=f'四骑于 {when} 抵达{place}，晚于计划交接 {late} 秒。'
    pieces={
        '11D-shared':(f'玩家一的西坡四骑于 {when} 抵达{place}。按交接计划晚 {late} 秒，按东门破口时刻晚 {gap} 秒。',),
        '11D-trial':(f'玩家一的西坡四骑于 {when} 到{place}。',),
        '11D1':(f'复盘时，玩家一的西坡四骑于 {when} 实到{place}，比 {goal} 的交接期限晚 {late} 秒。',
                f'F411.1 对应 E08.arrive，四骑于 {exact}抵达{place}。结合 E06.a 得晚交接 {late} 秒'),
        '11D1-discovery':(f'玩家一的西坡四骑 a9–a12 于 {exact}整队抵达{place}。',
                          f'拟启算出预计 {1522000+42000} 抵达{place}，较交接期限晚 4000 毫秒。'),
        '11D1-intake':(f'E08.arrive 只证玩家一的西坡四骑于 {exact}实到{place}。',),
        '11D2':(quoted,),
        '11D2-change':('原局'+quoted,f'从西坡 W 启动，启程时选南外路 S。{when} 抵达{place}。'),
        '11D2-field':(f'启动时选南外路 S。西坡四骑于 {when}（{at} 游戏毫秒）**抵达{place}**',)}
    pages={name:(K/(name+'.md')).read_text(encoding='utf-8') for name in pieces}
    def failures(docs):
        return {(name,j) for name,quotes in pieces.items() for j,text in enumerate(quotes)
                if docs[name].count(text)!=1}
    assert not failures(pages),failures(pages)
    cases=0
    for name,quotes in pieces.items():
        for j,sentence in enumerate(quotes):
            for changed in ('渡口','东门','东门外侧','西坡','南外路'):
                revised=pages[name].replace(sentence,sentence.replace(place,changed))
                assert failures(pages|{name:revised})=={(name,j)}
                cases+=1
    assert len(failures({k:v.replace(place,'渡口') for k,v in pages.items()}))==11
    print('八篇 11 处固定摘录，错地逐处检出',cases,'组，八篇同时写错均检出')

def arrival_review():
    facts=arrival_sources()
    arrival_removal()
    arrival_access(facts)
    arrival_wording(facts)
    time_wording()
    local('1')['prefix_check']()
    local('-trial')['prefix']()
    school=local('1')
    primary=school['location_check']()
    assert {k:primary[k] for k in facts}==facts
    assert len(primary['rejected'])==41
    # 明确换地但不换时间，避免用正确的 22 秒误收一项错误地点。
    exercise=school['location_input']()
    wrong=deepcopy(exercise)
    wrong['pages']['11D1.md']=wrong['pages']['11D1.md'].replace('26:22 实到东门内侧','26:22 实到渡口')
    try:
        school['verify_location'](**wrong)
    except ValueError:
        pass
    else:
        raise AssertionError('错误到达地点未被识别')
    assert school['verify_location'](**exercise)=={k:v for k,v in primary.items() if k!='rejected'}
    local('-trial')['arrival']()
    print('复核原任务',wire(facts),'生产侧反例',len(primary['rejected']))


if __name__ == '__main__':
    assert __debug__
    rows = replay()
    checks_c3()
    rates = trial_d()
    arrival_review()
    compare_ferry()
    known_lower_bounds()
    transfer_positions()
    ferry_positions()
    ferry_reconstruction()
    ferry_certificates()
    ferry_adapter()
    teaching_intervals()
    receipt_and_clock()
    validation_clock()
    same_student()
    joint_account()
    branches()
    relay_conflicts()
    adjacent_windows()
    joint_readers()
    witnesses()
    discovery_paths()
    retained_checks()
    parts = production_checks()
    training, choice = human_checks(parts)
    data, trail = examples_17(rates, choice)
    quiz = questions()
    handoff(parts, training, choice, data, trail, quiz)
    if sys.argv[1:]:
        print(wire({k: rows[k] for k in sys.argv[1:]}))
