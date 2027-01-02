"""13A1 第二版。合成验收投影，核步骤、结果、实读与 S04 反查，不调模型或服务。"""
import csv
import runpy
from pathlib import Path

here = Path(__file__).resolve().parent
timing = runpy.run_path(str(here.parent / '11-knowledge' / 'timing.py'))['time_check']


def identities():
    with (here / 'ownership-entities.csv').open(encoding='utf8') as f:
        actual = {x['实体ID']:x['类型'] for x in csv.DictReader(f)}
    expected = dict(zip(
        '34 52 53 54 55 56 58 60 ER03 N23 67 N24 N25 ER04 N21 N22 65 66 N26 68 N27 64 N28'.split(),
        ('Assessment Dimension Strategy Method Executor FeatureDefinition FeatureValue Template '
         'AnalysisBatch AnalysisTask Run ExecutionAttempt ModelCall CostEntry AnalysisPlan '
         'DimensionResult Evidence Dependency Finding Evaluation ReviewDecision Manifest Release').split(),
        strict=True))
    assert all(actual.get(code) == kind for code,kind in expected.items())
    text = (here / '13A1.md').read_text(encoding='utf8')
    assert 'N21.nodes 步骤号、53 策略、54 方法、55 执行器' in text
    assert '步骤 54' not in text and '方法 55' not in text
    print('23 处实体类型与归属表一致，正文步骤取 N21.nodes')


# 仅列本题需要的字段。g1、g2 是计划分支，大小写与游戏构建 G1/G2 分离。
goals = {'甲@1':1554000, '乙@1':1553999}
ports = {'g1':'甲@1', 'g2':'乙@1'}
nodes = [dict(step='s1',branch='g1',method='T1.06',executor='E2',goal='甲@1'),
         dict(step='s2',branch='g2',method='T1.06',executor='E2',goal='乙@1')]
methods = {'T1.06': {'inputs': ('ready','travel','goal'), 'outputs': ('decision.slack_ms',),
                     'executors': ('E2',)}}


def plan(items):
    assert len(items) == len({n['step'] for n in items}) == 2
    assert set(ports) == {n['branch'] for n in items}
    for n in items:
        assert n['method'] in methods
        method = methods[n['method']]
        assert 'goal' in method['inputs'] and n['executor'] in method['executors']
        assert n['goal'] == ports[n['branch']]
    return {n['step']:n for n in items}


def evaluate(items, withdrawn=()):
    # 两支都需要相同前缀，但各取独立目标。只检验已授权逐支交付。
    by_step = plan(items)
    results = {}
    for step, n in by_step.items():
        reads = {'ready@1','route@1',n['goal']}
        if reads.intersection(withdrawn):
            continue
        goal = goals[n['goal']]
        due = timing(goal=goal)
        assert due['slack'] == goal-42000-1512000
        key = ('R@1','Q@1','时限@1',n['branch'])
        attempts = [('R@1','全局',step,1)]
        assert key not in results
        results[key] = (due['slack'], due['eligible'], attempts, reads)
    return results



def inspect_result(key, value, items):
    run, subject, question, branch = key
    _, _, attempts, reads = value
    assert (run, subject, question) == ('R@1','Q@1','时限@1')
    steps = plan(items)
    for index, (ref, shard, step, no) in enumerate(attempts, start=1):
        assert ref == run and shard == '全局' and no == index
        assert steps[step]['branch'] == branch
        assert reads == {'ready@1','route@1',steps[step]['goal']}
    return run, step, ports[branch]


def reject(f, *args):
    try:
        f(*args)
    except AssertionError:
        return
    raise AssertionError('未拒绝不相容的教学向量')


def two_goals():
    first, second = nodes
    values = evaluate(nodes)
    a,b = values
    assert values[a][:2] == (0,True) and values[b][:2] == (-1,False)
    assert values == evaluate(nodes[::-1])
    wrong = {node['method']:row[0] for node,row in zip(nodes,values.values())}
    assert wrong == {'T1.06':-1}  # 旧错误确实丢失一项
    for k in ('method','executor'):
        assert len({node[k] for node in nodes}) < len(values)
    assert inspect_result(a,values[a],nodes) == ('R@1','s1','甲@1')
    assert inspect_result(b,values[b],nodes) == ('R@1','s2','乙@1')
    reject(plan, [first,dict(second,step='s1')])
    reject(plan, [first,dict(second,branch='g1')])
    reject(plan, [first,dict(second,method='E2')])
    reject(plan, [first,dict(second,executor='T1.06')])
    reject(plan, [dict(first,goal='乙@1'),dict(second,goal='甲@1')])
    reject(inspect_result,b,values[a],nodes)
    reject(inspect_result,b,(*values[b][:2],values[a][2],values[b][3]),nodes)
    reject(inspect_result,b,(*values[b][:3],values[a][3]),nodes)
    assert evaluate(nodes,['甲@1']) == {b:values[b]}
    assert evaluate(nodes,['乙@1']) == {a:values[a]}
    assert not evaluate(nodes,['ready@1']) and not evaluate(nodes,['route@1'])
    assert evaluate(nodes) == values
    print('同方法覆盖复现丢失 0，按步骤和分支保留 0 / −1。撤甲、撤乙、撤共同前缀或路线、重取正确')


# 另题的模拟账目投影。原凭证关联由教学题给定，全表仅一币种。
call = ('供给方','发送1')
attempt = ('解释运行@1','全局','解释步骤',1)
tasks = {'解释运行@1':'解释任务@1'}
calls = {call:attempt}
ledger = [
    ('a','预留',10,None,None),
    ('b','实结',7,call,'a'),
    ('c','释放',3,None,'a'),
    ('d','冲正',2,call,'b')
]


def totals(raw, by_send=calls, task='解释任务@1'):
    seen, balance, net = {}, {}, {}
    for ident, event, amount, send, ref in raw:
        key = ('计费域一','账源一',ident)
        record = (event,amount,send,ref)
        if key in seen:
            assert seen[key] == record
            continue
        seen[key] = record
        assert type(amount) is int and amount >= 0
        if event in ('实结','冲正'):
            assert send in by_send and tasks.get(by_send[send][0]) == task
        if event == '预留':
            balance[ident] = amount
        elif event in ('实结','释放'):
            assert ref in balance and amount <= balance[ref]
            balance[ref] -= amount
            if event == '实结':
                net[ident] = amount
        else:
            assert event == '冲正' and ref in net and net[ref] >= amount
            assert seen[('计费域一','账源一',ref)][2] == send
            net[ref] -= amount
    return sum(balance.values()), sum(net.values())


def costs():
    assert calls[ledger[1][3]] == attempt
    assert totals(ledger[:1]) == (10,0)  # 此处 0 只是已记实结之和，不能替代未决账单
    assert totals(ledger) == totals(ledger*2) == (0,5)
    reject(totals, ledger+[('b','实结',6,call,'a')])
    reject(totals, ledger+[('e','释放',1,None,'a')])
    reject(totals, ledger+[('e','冲正',6,call,'b')])
    reject(totals, ledger, {})
    reject(totals, ledger, calls, '其他任务@1')
    print('S04 另题，原实结回发送与尝试，预留剩 0，净结 5，重放不增。异体、超额、缺实发和错任务均拒绝')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('请使用未开启优化的 Python')
    identities()
    two_goals()
    costs()
