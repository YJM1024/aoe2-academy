"""10E/F 的交接反验。只读练习数据，均不调用真实服务。"""

import csv
import json
import runpy
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import ceil, factorial, prod
from pathlib import Path


K = Path(__file__).resolve().parent
P = K.parent / '09-ai-review'
H = K.parents[2] / 'outputs/design-pilot/kpx-01/10/0001/out'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def same(actual, expected, location):
    # JSON 的布尔、整数与浮点要区分，键序不参与。
    def value(obj):
        return json.dumps(obj, sort_keys=True, allow_nan=False)
    if value(actual) != value(expected):
        raise ValueError((location, actual, expected))


def raw_ferry():
    """独立取数。FG-01 只接当次登记的 09 观察与另验的 C5，不取历史 CSV 的 full。"""
    packet = read(P / 'outbound.json')
    ticket = read(K / '10A-data.json')
    proof = read(P / '09C-vectors.json')['search']
    who = packet['sessions']['s1']
    grant, ref = ticket['c5_grant'], ticket['route_binding']
    for key in ('tenant', 'subject', 'purpose', 'epoch'):
        same(grant[key], who[key], key)
    for key in ('study', 'question', 'fact', 'build'):
        same(grant[key], packet['request'][key], key)
    assert {'observed-prefix', 'observed-action', 'observed-result'} <= set(who['scope'])
    assert grant['purpose'] == 'study' and grant['index'] == proof['indexRev']
    assert grant['view'] == proof['view'] == 'A' and grant['fact'] == proof['fact']
    values = []
    for name, token in [('response', 'q1'), ('action', 'q2'), ('result', 'q8')]:
        item = packet[name]
        assert item['key'] == token and item['code'] == 'OK' and not item['gaps']
        same(item['epoch'], grant['epoch'], name)
        assert item['edition'] == 'FG-01/F1'
        row = item['row']
        assert row['clock'] == 'game-ms' and row['subject'] == grant['view']
        assert row['question'] == grant['question'] and row['task_root'] == ref['task_root']
        assert row['members'] == ref['members']
        values.append(row['prior' if name == 'response' else 'after'])
    prior, action, result = values
    assert prior['inclusive'] is prior['guaranteed'] is True
    lo, hi = proof['closed_ms']
    same([lo, hi], [max(prior['delivered_ms'], prior['release_ms']),
                    prior['deadline_ms'] - prior['travel_ms']], 'window')
    for ends in (proof['coverage_closed_ms'], action['coverage_closed_ms']):
        assert ends[0] <= lo <= hi <= ends[1]
    assert proof['complete'] is True and proof['unresolved'] == 0
    assert set(proof['shards']) == set(proof['scanned']) == {'E08'}
    assert proof['records'] and {x['id'] for x in proof['records']} == {ref['start']}
    start = proof['proofs'][ref['start']]
    assert start['whole_start'] and start['side'] == grant['view'] and start['fact'] == grant['fact']
    assert start['task_root'] == ref['task_root'] and start['units'] == ref['members']
    assert start['route'] == ref['route'] == prior['route'] == 'S'
    assert all(x['ms'] == start['at_ms'] == action['started_ms'] > hi for x in proof['records'])
    records = {'a': ('FG-01', 1, lo, hi, 'outer', action['started_ms'],
                     result['arrived_ms'], prior['deadline_ms'], True)}
    with (H / 'signals.csv').open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            if row['match'] == 'FG-01':
                continue
            assert row['actor'] == 'U' and row['slot'] == '1' and row['path'] == 'open'
            assert row['source'] not in records
            received, free, deadline, travel, began, arrived = [
                int(row[field]) * 1000 if row[field] else None
                for field in ('receipt', 'free', 'deadline', 'travel', 'start', 'arrival')]
            records[row['source']] = (row['match'], int(row['window']), max(received, free),
                                      deadline - travel, row['route'], began, arrived, deadline,
                                      row['order_covered'] == 'full')
    assert sorted(records) == list('abcdefg')
    return records


def reference(records, change):
    # 本练习仅对登记的七窗做变参。撤证保留独立行动、到场，失权移除该原局。
    rows = {}
    games = {}
    adoption, arrival, for_yes, for_no = [], [], [], []
    for src, (match, win, ready, latest, route, start, end, due, full) in records.items():
        if src == 'f' and change == 'omit5':
            continue
        if src == 'a' and change == 'late':
            ready = 1522000
        if src == 'a' and change == 'gap':
            full = False
        eligible = None if src == 'a' and change == 'withdraw' else ready <= latest
        adopted = None
        if eligible:
            timely = start is not None and ready <= start <= latest
            if timely and route == 'outer':
                adopted = True
            elif full and not (timely and route == 'unknown'):
                adopted = False
        ok = None if end is None else end <= due
        rows[src] = [match, 'U', 1, win, eligible, adopted, start, end]
        if eligible is not True:
            continue
        games.setdefault(match, []).append(adopted)
        adoption.append(adopted)
        arrival.append(ok)
        if adopted is not None:
            (for_yes if adopted else for_no).append(ok)

    def count(items):
        return [items.count(True), len(items) - items.count(None)]

    presence = [True if True in x else None if None in x else False for x in games.values()]
    delta = Fraction(*count(for_yes)) - Fraction(*count(for_no))
    rates = dict(adoption=count(adoption), appearance=count(presence), arrival=count(arrival),
                 use_arrival=count(for_yes), other_arrival=count(for_no),
                 delta=[delta.numerator, delta.denominator])
    return rows, rates


def recompute(f):
    records = raw_ferry()
    observed = f['exercise']()
    for change in ['base', 'late', 'omit5', 'withdraw', 'gap']:
        actual = observed[change]
        assert actual['equal'] is True
        rows, rates = reference(records, change)
        same(len(actual['rows']), len(rows), change)
        fields = 'match actor slot window eligible adopt start_ms arrival_ms'.split()
        got = {r['source']: [r[k] for k in fields] for r in actual['rows']}
        same(got, rows, change)
        same({k: actual['d'][k] for k in rates}, rates, change)
        print(change, rates['adoption'], rates['appearance'], rates['arrival'], rates['delta'])

    # 成员与汇总都相同，单撤一处证据，或将时刻从整数偷换成浮点。
    base = observed['base']
    compare = f['compare']
    a, d = base['a'], base['d']
    assert compare(a, d, {k: a[k] for k in reversed(a)}, d) is True
    for name in ['coverage', 'evidence', 'unit', 'decision', 'actor']:
        fake = deepcopy(a)
        r = next(x for x in fake['rows'] if x['source'] == 'a')
        if name == 'coverage':
            r['refs']['scan']['coverage_closed_ms'][-1] = r['latest_ms'] - 1
        elif name == 'evidence':
            r['refs']['prefix'].remove('E06.d')
        elif name == 'unit':
            r['start_ms'] = float(r['start_ms'])
        elif name == 'decision':
            r['adopt'] = 0
        else:
            r['actor'] = 'V'
        assert compare(fake, d, a, d) is False, name
    same(reference(records, 'late')[1], reference(records, 'withdraw')[1], 'same rates')
    assert compare(observed['late']['a'], observed['late']['d'],
                   observed['withdraw']['a'], observed['withdraw']['d']) is False
    print('F: equal totals, changed premise / references / type / identity rejected')

    # 记录实际投影及两次冻结。禁用全量入口后，按父快照独立组合所有局部结果。
    issuer = runpy.run_path(str(K / '10A.py'))
    analysis = runpy.run_path(str(K / '10D.py'))
    def forbidden(*args, **kwargs):
        raise AssertionError('full replay during incremental phase')
    def logged(name):
        def call(*args):
            if name in ('freeze','seal_choices'):
                for row in args[1]:
                    refs = row['refs']
                    assert {'prefix_revision','goal_revision'} <= set(refs)
                    assert ('action_revision' in refs)==(name=='seal_choices')
                    assert 'result_revision' not in refs
            value = issuer[name](*args)
            if name == 'signals':
                trace.append((args[0], sorted(k[3] for k in args[1])))
            else:
                trace.append(value['freeze'] if name == 'freeze' else value)
            return value
        return call
    projection = issuer['get_rows'].__globals__
    for name in ('signals','freeze','seal_choices'):
        projection[name] = logged(name)
    local_a = dict(issuer, get_row=forbidden, build=forbidden)
    local_d = dict(analysis, evaluate=forbidden)
    locations = {'a':'late withdraw gap unscanned extra omit5 lateReceipt', 'af':'recover',
                 'bc':'mixed', 'c':'partial once outcomeGap', 'd':'positive', 'f':'surveyGap',
                 'g':'silent bothGap', '':'whatif', 'abcdefg':'base'}
    changes = {name:list(keys) for keys,names in locations.items() for name in names.split()}
    assert set(changes) == set(observed)
    for left,right in product('YNU', repeat=2):
        changes['goal'+left+right] = [k for k,v in zip('bc',[left,right]) if v != 'Y']
    changes['fGap'] = ['f']
    checks = {}
    for name,fresh in sorted(changes.items(),key=lambda x: {'base':0,'recover':2}.get(x[0],1)):
        trace = []
        previous = checks.get('omit5' if name == 'recover' else 'base')
        result = f['incremental'](local_a, local_d, name, previous)
        record = result['a']
        same(trace, [('prefix',fresh), record['freeze'], ('action',fresh),
                     record['choice_digest'], ('result',fresh)], name+' actual order')
        if name.startswith('goal'):
            pair = {r['source']:r for r in result['rows'] if r['source'] in 'bc'}
            for k,v in zip('bc',name[-2:]):
                truth = {'Y':True,'N':False,'U':None}[v]
                assert pair[k]['eligible'] is pair[k]['goal'] is truth
            same(pair['b']['refs']['goal'], ['intake.csv','V02','goal'], name+' b')
            same(pair['c']['refs']['goal'], ['10A-data.json','window_goals','c','goal'], name+' c')
        checks[name] = result
    for name in ('signals','freeze','seal_choices'):
        projection[name] = issuer[name]
    for name, result in checks.items():
        full = issuer['build'](name)
        assert compare(result['a'], result['d'], full, analysis['evaluate'](full,issuer=issuer),issuer=issuer,analysis=analysis), name
    first = [checks[k] for k in observed]
    same([sum(len(r['rows']) for r in first),sum(len(r['changed']) for r in first),
          sum(len(r['changed']) for k,r in checks.items() if k not in observed)],
         [125,25,13], 'local reads')
    # 同局两窗同判仍不得互换目标材料。
    actual = deepcopy(checks['base']['a'])
    b,c = (next(r for r in actual['rows'] if r['source'] == k)['refs'] for k in 'bc')
    b['goal'],c['goal'] = c['goal'],b['goal']
    assert not compare(actual,d,a,d)
    print('A → D → F: 18+10 ordered deltas, 25+13 fresh rows, b/c goal swap denied')


def validate_prefixes(e, state):
    """把 E 盲标材料交给 C 的识别判据，分别检查前缀、判别和参考意见。"""
    c = runpy.run_path(str(K / '10C.py'))
    data = e['D']
    frames = e['expand'](data)
    labels = {}
    seen = set()
    for name, row in frames.items():
        group, index = name.split('-')
        pos = int(index)-1
        prefix = c['prefix'](row)
        same(c['prefix'](dict(row, c2={'result':'intercepted'})), prefix, name+' outcome')
        assert not ({'result', 'c2'} & prefix.keys())
        signature = json.dumps(prefix, sort_keys=True)
        assert signature not in seen, ('duplicate prefix', name)
        seen.add(signature)
        flags = c['judge'](prefix)
        early, block = flags['early'], flags['block']
        assert early != 'YES' or block != 'YES'
        prediction = ('B' if block == 'YES' else 'E' if early == 'YES' else
                      'U' if 'UNKNOWN' in (early, block) else
                      'Z' if prefix['c1']['start'] is None else 'N')
        if group in data['calibration']:
            expected = data['calibration'][group][pos]
        else:
            votes = {line[pos] for line in (data['blind'] | data['monitorBlind'])[group]}
            expected = next(iter(votes)) if len(votes) == 1 else data['ruling'][name]['result']
        same(prediction, expected, name+' reference')
        if group in data['blind']:
            labels[name] = prediction
    same(labels, state['predictions'], 'C vs E on V')
    same([len(seen), *(list(labels.values()).count(x) for x in 'EBNZU')],
         [60, 9, 8, 7, 6, 6], 'verification')
    print('C → E: 60 prefixes, V has 9 early, 8 blocked, 7 negative, 6 empty, 6 unknown')
    paired(labels, frames, state['v68']['compare'])


def paired(labels, frames, scores):
    """按整组重复次数与排列数算尾部。保留重复抽中的组，不能转为集合。"""
    def group_masses(stratum):
        selected = {}
        for key, label in labels.items():
            rec = frames[key]
            if rec['stratum'] == stratum:
                selected.setdefault(rec['group'], Counter())[label] += 1
        assert len(selected) == 3
        mass = Counter()
        for choice in combinations_with_replacement(selected, 3):
            ways = factorial(3) // prod(factorial(n) for n in Counter(choice).values())
            e = sum(selected[k]['E'] for k in choice)
            b = sum(selected[k]['B'] for k in choice)
            mass[e, b] += ways
        return mass

    p, q = group_masses('P'), group_masses('Q')
    both = Counter()
    for (e1, b1), (e2, b2) in product(p, q):
        both[e1+e2, b1+b2] += p[e1, b1] * q[e2, b2]
    for name, distribution in [('P', p), ('Q', q), ('both', both)]:
        values = sorted(Fraction(e, e+b) for (e,b), n in distribution.items() for _ in range(n))
        bounds = [str(values[ceil(len(values) * Fraction(i,100))-1]) for i in [5,95]]
        same(len(values), scores[name]['n'], name+' mass')
        same(bounds, scores[name]['bands'][6], name+' paired recall difference')
    same([len(values), bounds], [729, ['7/17','5/8']], 'all')
    print('V: stratified group multiplicities 27 × 27, central 90% of recall differences', bounds)


def trial(e, state, action, status):
    before = deepcopy([state[k] for k in ('pointer', 'active', 'parts')])
    request = state['requests'][action]
    reply = e['transact'](state, deepcopy(request))
    assert set(reply) == {'wire','key','status','code','data','snapshot'}
    same([reply['wire'], reply['key']], ['study/1', request['key']], action+' envelope')
    same(reply['status'], status, action)
    if status != 200:
        same([reply['code'], reply['data'], reply['snapshot']],
             [{403: 'DENIED', 409: 'CONFLICT', 410: 'RETIRED'}[status], None, None], action)
        same([state[k] for k in ('pointer', 'active', 'parts')], before, 'partial write')
    else:
        same([reply['code'],reply['snapshot']], ['OK',request['snapshot']], action+' scope')
        saved = deepcopy(state)
        same(e['transact'](state, deepcopy(state['requests'][action])), reply, action+' retry')
        assert state == saved, ('duplicate side effect', action)
    return reply


def replay_changes(e, state, action):
    # 同一请求在旧内容/旧授权失效后重放，不能取出历史许可或重复切换。
    for key in ('decision_valid','evidence_ok','next','check','watermark','now_ms',
                'authorized','grant','scope'):
        changed = deepcopy(state)
        if key in ('next','check','scope'):
            changed[key] = {}
        elif type(changed[key]) is bool:
            changed[key] = False
        else:
            changed[key] += 10000
        trial(e, changed, action, 403 if key in ('authorized','grant') else 410)


def release(e, f):
    """实际交接形状由 E 和 F 给出，期望取自独立的状态不变量。"""
    start = e['exercise']()
    rows = e['isolate'](e['D'],e['C']['source']['handoff'])
    assert len(rows)==48 and all(k.startswith(('K','V')) for k in rows)
    first = read(K / '10C.json')['handoff']
    same([first[k] for k in ('study', 'rev', 'snapshot', 'draft', 'status', 'members',
                              'negative', 'unknown', 'counter')],
         ['R-EARLY', 'V1', 'Early-1', 'ER02@1', 'PROPOSE_ONLY', ['EY-01', 'EY-02'],
          ['EY-03'], ['EY-04'], 'EY-02'], 'C discovery')
    ok = f['admissible']
    check, binding, limits = start['check'], start['binding'], start['limits']
    same([check['study'], check['rev'], check['snapshot']],
         [first['study'], 'V2', 'Early-2'], 'distinct review')
    assert check['prior'] == start['active'] != check['candidate']
    assert ok(check, binding, check['validUntil']-1, limits) is True
    assert ok(check, binding, check['validUntil'], limits) is False
    # 不能修改在途状态后借原凭据切换。这一方向仅测试完整回执损坏是测不到的。
    pending = f['fixture']()['receipt']
    fake = dict(pending, gaps=[], complete=True)
    cap = dict(unit='demo', cap=46, p95_ms=80, timeout=0)
    assert not pending['complete'] and pending['gaps']
    assert ok(fake, pending, pending['validUntil']-1, cap) is False
    for key, val in [('complete', False), ('equal', False),
                     ('gaps', ['O0']), ('blocked', ['revoked'])]:
        assert ok(check, dict(binding, **{key:val}), start['now_ms'], limits) is False, key
    trial(e, deepcopy(start), 'activate', 409)
    ready = deepcopy(start)
    trial(e, ready, 'review', 200)
    replay_changes(e, ready, 'review')
    same(ready['active'], start['active'], 'review alone')
    # 逐格动一次交接件。即使只改核账或延迟，也不能把当前签收移给另一件。
    count = 0
    for field, val in check.items():
        state = deepcopy(ready)
        changed = state['check']
        if field in ('equal', 'complete'):
            changed[field] = False
        elif field in ('gaps', 'blocked'):
            changed[field] = ['pending']
        elif field == 'cost':
            changed[field]['net'] += 1
        elif field == 'latency':
            changed[field]['total'] += 1
        elif type(val) is int:
            changed[field] += 1
        else:
            changed[field] += '-changed'
        assert ok(changed, state['binding'], state['now_ms'], state['limits']) is False, field
        trial(e, state, 'activate', 409)
        count += 1
    # 所有五项门槛各有正反。失权先于其他错误，只有五项全真可一次切两分区。
    accepted = 0
    for reviewed, content, leased, allowed, current in product([False, True], repeat=5):
        state = deepcopy(ready if reviewed else start)
        if not content:
            state['next']['environment']['prompt'] = 'changed'
        if not leased:
            state['lease_until'] = state['now_ms']
        if not allowed:
            state['authorized'] = False
        if not current:
            state['pointer'] = 'other'
        status = 403 if not allowed else 200 if reviewed and content and leased and current else 409
        trial(e, state, 'activate', status)
        accepted += status == 200
    same(accepted, 1, 'switch')
    trial(e, ready, 'activate', 200)
    replay_changes(e, ready, 'activate')
    same([ready['pointer'], ready['fenced'], ready['active'], ready['parts']],
         ['r8', False, check['candidate'], [check['candidate']] * 2], 'activate')
    trial(e, ready, 'observe', 200)
    replay_changes(e, ready, 'observe')
    assert ready['fenced'] is True
    trial(e, ready, 'recheck', 200)
    replay_changes(e, ready, 'recheck')
    for field in ('authorized', 'compatible', 'old_valid'):
        state = deepcopy(ready)
        state[field] = False
        trial(e, state, 'revert', 403 if field == 'authorized' else 409)
        assert state['fenced'] is True
    trial(e, ready, 'revert', 200)
    replay_changes(e, ready, 'revert')
    same([ready['pointer'], ready['fenced'], ready['active'], ready['parts']],
         ['r9', False, start['active'], start['parts']], 'revert')
    trial(e, ready, 'activate', 410)
    trial(e, ready, 'recheck', 410)
    # 整套材料只供事后复验，不能成为上面的准入条件。
    validate_prefixes(e, start)
    same(ready['events'], ready['outbox'], 'delivery intent')
    same([r['prior'] for r in ready['events']], ['r7', 'r8'], 'predecessors')
    print('F → E:', count, 'changed fields blocked, time boundary closed to new work')
    print('C → E: switches 1/32, fenced, unsafe reversions 0/3, r9 back to r7 content')
    print('E: five immediate replays preserved, 45 changed contexts denied or retired')


def exercise_from_disk():
    return runpy.run_path(str(K / '10E.py'))


def adjudication():
    """首轮坏件在原始数据而不是审批结果上动一处，防止自动给错内容重签。"""
    for change in ['prompt', 'reply', 'collision', 'counter', 'missing', 'joint']:
        e = exercise_from_disk()
        if change == 'prompt':
            e['C']['model']['prompt']['rows'][0][1] = 'gather'
        elif change == 'reply':
            e['C']['model']['reply']['support'] = ['p', 'r']
        elif change == 'collision':
            e['C']['source']['rows'][0]['c1']['empty'] = True
        elif change in ('counter','joint'):
            e['D']['after']['V1-3'] = 'delivered'
            if change == 'joint':
                e['D']['resultWitnesses']['V1-3']['status'] = 'delivered'
        else:
            del e['D']['after']['V1-3']
        try:
            state = e['exercise']()
        except ValueError as exc:
            assert change in ('prompt','reply','collision') and str(exc) == 'C-package', (change, exc)
        else:
            trial(e, state, 'review', 409)
            assert state['pointer'] == 'r7' and not state['decisions']
    # 另逐窗交换未知、否定和完整空窗。不得用召回率没变作放行依据。
    e = exercise_from_disk()
    rows = e['expand'](e['D'])
    data = e['exercise']()['v68']
    c = e['C']
    for unit,track,patch in [('V1-1','c1',dict(close=[8500,9500,1])),
                             ('V1-2','c1',dict(empty=True)),
                             ('V1-2','c0',dict(open=False)),
                             ('V1-5','c1',dict(close=[8500,9500,1]))]:
        original = rows[unit]
        damaged = deepcopy(original)
        damaged[track].update(patch)
        prefix = c['prefix'](damaged)
        assert c['conflicts'](prefix)
        assert c['judge'](prefix)['block'] != 'YES'
        for early in [False, True]:
            assert e['classify'](prefix,early) == 'U'
            restored = e['classify'](c['prefix'](original),early)
            assert restored == data['pred' if early else 'baseline'][unit]
    count = 0
    for unit, label in data['ref'].items():
        if label not in ('N','Z','U'):
            continue
        for other in sorted({'N','Z','U'} - {label}):
            pred = dict(data['pred'], **{unit:other})
            scores = e['compare'](rows, data['baseline'], pred, data['ref'], e['V'])
            for stratum in [rows[unit]['stratum'], 'both']:
                assert not scores[stratum]['ok'], (unit, label, other, stratum)
            count += 1
    same(count, 38, 'N-Z-U swaps')
    print('C → E: 3 package changes, 3 outcome changes, 4 contradictions and 38 class swaps blocked')

    # 受理后撤证。旧回执已退休，新切换也不能直接复用旧评测。
    ready = e['exercise']()
    trial(e, ready, 'review', 200)
    d = e['D']
    for source,key,bad in [(d['sealedSets'],'shared',['V1']),(d['calibration'],'K1','UUUUUU'),
                           (d['registry']['K2'][5],2,63),(d['registry']['V1'][5],0,47),
                           (d['old']['environment'],'prompt','different'),
                           (d['performance']['shadow'],'fixed',21),
                           (e['C']['model']['reply'],'support',['p','r']),
                           (e['C']['source']['rows'][0]['c1'],'close',[8500,9500,1])]:
        saved = source[key]
        try:
            source[key] = bad
            trial(e, deepcopy(ready), 'review', 410)
            trial(e, deepcopy(ready), 'activate', 409)
        finally:
            source[key] = saved
    trial(e, ready, 'activate', 200)
    print('E: 8 post-review input changes retired old approval and blocked activation')


def interrupted():
    """独立的告警不等回退材料齐备。验证缺 M 票时仍先停读，旧回执不能替补。"""
    e = exercise_from_disk()
    active = e['exercise']()
    trial(e, active, 'review', 200)
    trial(e, active, 'activate', 200)
    evidence = read(K / '10E.json')
    assert len(evidence['restoreO0']['items']) == 10
    variants = []
    def difference(key):
        changed = deepcopy(evidence[key])
        variants.append((key,changed))
        return changed
    for left, right in [('NEENZU','NEENZU'), ('BEENZU','BEUNZU'),
                        ('BEENZN','BEENZN'), ('BEEZZU','BEEZZU')]:
        difference('monitorBlind')['M1'] = [left,right]
    difference('monitorBlind').pop('M1')
    difference('performance').pop('restore')
    difference('performance')['restore']['elapsed'][-1][0] = 251
    difference('performance')['restore']['elapsed'][-1][1] += 1
    difference('performance')['restore']['fixed'] = 401
    difference('performance')['restore']['retry'] = True
    difference('performance')['restore']['elapsed'][-1][0] = '160'
    difference('restoreO0')['binding']['watermark'] = 2
    difference('restoreO0')['binding']['job'] = 'J8'
    for pos in range(10):
        difference('restoreO0')['items'].pop(pos)
        difference('restoreO0')['items'][pos] = deepcopy(evidence['o0']['items'][pos])
        copy = difference('restoreO0')['items']
        copy[pos][-1] = copy[(pos+1)%10][-1]
    restored = deepcopy(active)
    trial(e, restored, 'observe', 200)
    trial(e, restored, 'recheck', 200)
    assert restored['binding']['job'] == 'J9' and restored['fenced']
    for index,(key,change) in enumerate(variants):
        # 每案从原 r8 起。篡改的只是 M 或 J9 独立材料，告警依据不变。
        state = deepcopy(active)
        e['D'][key] = change
        try:
            response = trial(e, state, 'observe', 200)
            assert response['data']['p95_ms'] == 251 and state['fenced'], index
            trial(e, state, 'recheck', 409)
            trial(e, state, 'revert', 409)
            assert state['pointer'] == 'r8' and state['fenced'] and 'd9' not in state['decisions']
            assert len(state['events']) == 1 and len(state['outbox']) == 1
            late = deepcopy(restored)
            trial(e, late, 'recheck', 410)
            trial(e, late, 'revert', 409)
            assert late['fenced'] and late['pointer'] == 'r8'
        finally:
            e['D'][key] = evidence[key]
    # 原票补齐后重新复核，仍须另办切换。
    state['requests']['recheck']['key'] = 'retry-with-valid-inputs'
    trial(e, state, 'recheck', 200)
    assert state['fenced']
    trial(e, state, 'revert', 200)
    assert state['pointer'] == 'r9' and not state['fenced']
    print('E: alarm fenced before', len(variants), 'unusable recovery inputs, late loss also blocked')


def chronology():
    e = exercise_from_disk()
    state = e['exercise']()
    for review, publish in [('review','activate'), ('recheck','revert')]:
        if review == 'recheck':
            trial(e, state, 'observe', 200)
            before = dict(deepcopy(state), now_ms=4001)
            trial(e, before, 'recheck', 409)
        state['now_ms'] += 100
        trial(e, state, review, 200)
        earlier = dict(deepcopy(state), now_ms=state['now_ms']-50)
        trial(e, earlier, review, 410)
        trial(e, earlier, publish, 409)
        trial(e, state, publish, 200)
    times = [ev['effective'] for ev in state['events']]
    assert times[1] >= times[0]+86400000
    cycle = e['issue_cycle']
    event = (1,'n1','root','series')
    args = ('scope',1,'Route')
    first = cycle([event],0,{},*args)
    assert cycle([event],first[0],first[1],*args) == first
    bad = [(1,'n1','other','series'), (1,'n2','root','series'), (2,'n1','root','other')]
    for record in bad:
        for events, cursor, sink in [([event,record],0,{}),([record],first[0],first[1])]:
            try:
                cycle(events,cursor,deepcopy(sink),*args)
            except ValueError:
                continue
            raise AssertionError(('conflict accepted', events, cursor))
    print('E: approval and event time lower bounds, exact replay and six event conflicts checked')


def closure_boundaries():
    """c0 是整刻末，实启瞬间另核实际封路、可知先后和本人状态。"""
    e = exercise_from_disk()
    c = e['C']
    cases = [(False, [9999,11500,1], 'B'), (False, [10000,11500,1], 'B'),
             (False, [10001,11500,1], 'U'), (True, [11999,12500,1], 'N'),
             (True, [12001,12500,1], 'U'), (True, [12000,12000,1], 'B'),
             (True, [12000,12000,2], 'U'), (True, [12000,12000,3], 'N'),
             (True, [12000,12500,1], 'N')]
    for start_open, close, expected in cases:
        row = deepcopy(c['source']['rows'][0])
        row['c0']['open'] = start_open
        row['c1'].update(open=False,trapped=True,close=close)
        p = c['prefix'](row)
        assert bool(c['conflicts'](p)) == (close[0] in (10001,12001)), close
        same([e['classify'](p,mode) for mode in (False,True)], [expected]*2, close)
    print('C → E: nine closure and receipt order boundaries checked in both versions')


def missing_passage():
    """从甲的原题改通行见证。发现与留出共用物理判据，模型只得原投影。"""
    e = exercise_from_disk()
    c = e['C']
    rows = read(K / '10C.json')['rows']
    assert rows[0]['match'] == 'EY-01'
    launch = rows[0]['c1']['start']
    same(launch, [12000,12000,2], 'observed launch')
    # 基线只认受困后的解围。封路与实启同刻时用生效序，不能借获悉序。
    cases = [(11999,None,'N','N'), (12000,1,'N','N'), (12000,3,'N','E'),
             (12000,2,'U','U'), (12000,None,'U','U'), (12001,None,'N','E')]
    for actual,seq,base,current in cases:
        for received in (12500,20000,20001):
            group = deepcopy(rows)
            row = group[0]
            row['c1'].update(open=None, close=[actual,received,4], closeSeq=seq)
            p = c['prefix'](row)
            assert c['opportunity'](p)=='YES' and c['judge'](p)['eligible']=='YES'
            want = [base,current] if received<=20000 else ['N','U']
            same([e['classify'](p,mode) for mode in (False,True)], want, (actual,seq,received))
            assert c['discover'](group)[0]['EY-01']==c['judge'](p)
            if not c['conflicts'](p):
                seen = c['packet'](group)
                original = deepcopy(c['packet'](rows))
                original['rows'][0][original['columns'].index('openAtStart')] = None
                same(seen,original,'physical inference is not a new observation')
            row['c2'] = dict(result='intercepted',at=16000)
            same(c['prefix'](row),p,'independent outcome')
    for order,expected in [(None,'UNKNOWN'),(10500,'UNKNOWN'),(10501,'NO'),(11000,'NO')]:
        row = deepcopy(rows[0])
        row['c1'].update(order=order,start=None,open=None,trapped=None,close=[10500,12900,4])
        p = c['prefix'](row)
        assert c['judge'](p)==dict(eligible='YES',early=expected,block='UNKNOWN')
        same([e['classify'](p,mode) for mode in (False,True)], ['U','U'], 'one veto, other open')
    print('C → E: 18 closure observations, 4 constraints on unobserved departure, original model columns')


def distinct_reviews():
    """同一组、同一得分、同一启用时刻。两次复核各自只属于一个决定。"""
    e = exercise_from_disk()
    ready = []
    for decided in (5000,5001):
        state = e['exercise']()
        state['now_ms'] = decided
        trial(e,state,'review',200)
        state['now_ms'] = 5002
        for step in ('activate','observe','recheck'):
            trial(e,state,step,200)
        ready.append(state)
    a,b = ready
    same(a['seal'],b['seal'],'same initial evaluation')
    for k in ('anchor','pred','back','scores','restore'):
        same(a['b68'][k],b['b68'][k],k)
    assert a['signed']['d8'] != b['signed']['d8']
    assert a['check']['receiptSet'] != b['check']['receiptSet']
    assert a['signed']['d9'] != b['signed']['d9']
    for first,second in ((a,b),(b,a)):
        for selected in product((False,True),repeat=3):
            attempt = deepcopy(first)
            for use_other,key in zip(selected,('b68','binding','check')):
                if use_other:
                    attempt[key] = deepcopy(second[key])
            trial(e,attempt,'revert',409 if any(selected) else 200)
            if any(selected):
                assert attempt['pointer']=='r8' and attempt['fenced'] and len(attempt['events'])==1
            else:
                assert attempt['pointer']=='r9' and len(attempt['events'])==2
    print('E → F: two independent reviews, both legitimate returns, 14 mixed results declined')


def consecutive_decisions():
    """同样的审批、事件时间和显示值。逐个改变一处受理键，核对紧接它的步骤。"""
    e = exercise_from_disk()
    actions = ('review','activate','observe','recheck','revert')
    def walk(which):
        s = e['exercise']()
        states = []
        for i,action in enumerate(actions):
            if i==which:
                s['requests'][action]['key'] = 'another-'+str(i+1)
            trial(e,s,action,200)
            assert e['history_ok'](s)
            states.append(deepcopy(s))
        return states
    base = walk(None)
    different = 0
    for position in range(4):
        alt = walk(position)
        same(base[-1]['events'],alt[-1]['events'],'same publication times')
        next_step = position+1
        action = actions[next_step]
        req = base[next_step]['requests'][action]
        token = req['op']+'/'+req['key']
        same(base[next_step]['receipts'][token][1],alt[next_step]['receipts'][token][1],action)
        for local,other in ((base,alt),(alt,base)):
            for stop in range(next_step,5):
                s = deepcopy(local[stop])
                for group in ('accepted','receipts'):
                    s[group][token] = deepcopy(other[stop][group][token])
                assert not e['history_ok'](s), (position,stop)
                trial(e,s,actions[stop],410)
                if stop==2:
                    trial(e,s,'recheck',409)
                if stop==3:
                    trial(e,s,'revert',409)
                if stop<4:
                    assert s['fenced'] and s['pointer']=='r8'
                same(s['events'],local[stop]['events'],'historical facts')
                same(s['outbox'],local[stop]['outbox'],'historical delivery')
                different += 1
    same(different,20,'four boundaries, both directions, all later steps')
    print('E → F: 5 lawful dossiers, 20 mismatches at consecutive decisions, no new publication')


def hard_limits():
    """分别从总费用和时延构造等限、低、高、缺值，再交叉缺失的恢复资料。"""
    e = exercise_from_disk()
    active = e['exercise']()
    for step in ('review','activate'):
        trial(e, active, step, 200)
    source = e['D']['performance']
    original = deepcopy(source)
    results = Counter()
    for net,p95,available in product([399,400,401,None], [249,250,251,None], (False,True)):
        observation = dict(fixed=None if net is None else net-72,each=6,retry=0,
                           elapsed=None if p95 is None else [[60,10],[p95,2]])
        source['alarm'] = observation
        if not available:
            del source['restore']
        state = deepcopy(active)
        alarm = trial(e, state, 'observe', 200)['data']
        hold = net in (None,401) or p95 in (None,251)
        safe = available and net in (399,400) and p95 == 251
        same([alarm['net'],alarm['p95_ms'],alarm['state'],state['fenced']],
             [net,p95,'fenced' if hold else 'stable',hold], (net,p95,available))
        limits = [('cost',net,400), ('latency',p95,250)]
        same(sorted(alarm['gaps']), [k for k,v,_ in limits if v is None], 'unknown')
        same(sorted(alarm['breaches']), [k for k,v,n in limits if v is not None and v>n], 'over')
        # 无论停读或正常，期间原件变化均不能继续沿用旧监测票。
        source['alarm']['retry'] = 1
        trial(e, deepcopy(state), 'observe', 410)
        source['alarm']['retry'] = 0
        for action in ('recheck','revert'):
            trial(e, state, action, 200 if safe else 409)
        same([state['pointer'],state['fenced']], ['r9' if safe else 'r8',hold and not safe],
             ('recovery',net,p95,available))
        results['clear' if not hold else 'restored' if safe else 'held'] += 1
        source.clear()
        source.update(deepcopy(original))
    same(results,dict(clear=8,held=22,restored=2),'independent alarm grid')
    defects = 0
    for key in ('each','fixed','retry','elapsed'):
        for invalid in ['omit',None,False,-1,'unknown']:
            malformed = deepcopy(original['alarm'])
            if key=='elapsed':
                malformed['fixed']=329
            if invalid=='omit':
                del malformed[key]
            else:
                malformed[key]=invalid
            source['alarm'] = malformed
            state = deepcopy(active)
            alarm = trial(e,state,'observe',200)['data']
            same([alarm['net'],alarm['p95_ms'],state['fenced']],
                 [401,None,True] if key=='elapsed' else [None,251,True], (key,invalid))
            trial(e,state,'recheck',409)
            trial(e,state,'revert',409)
            assert state['fenced'] and len(state['events'])==1
            assert ('cost' if key=='elapsed' else 'latency') in alarm['breaches']
            assert ('latency' if key=='elapsed' else 'cost') in alarm['gaps']
            defects += 1
    source['alarm'] = dict(original['alarm'],fixed=329,retry=None)
    state = deepcopy(active)
    alarm = trial(e,state,'observe',200)['data']
    same([alarm['net'],sorted(alarm['breaches']),alarm['gaps']],
         [None,['cost','latency'],['cost']],'cost lower bound')
    assert state['fenced']
    trial(e,state,'recheck',409)
    del source['alarm']
    state = deepcopy(active)
    alarm = trial(e,state,'observe',200)['data']
    same([alarm['net'],alarm['p95_ms'],state['fenced']],[None,None,True],'missing receipt')
    trial(e,state,'recheck',409)
    print('E: 32 alarm/restore combinations, 8 stable, 22 held, 2 recoverable,',
          defects,'malformed observations still fenced')


def chain_integrity():
    """前序、审批与原始投递分别在收件前及每次提交后破坏。"""
    e = exercise_from_disk()
    actions = ('review','activate','observe','recheck','revert')
    chain = [e['exercise']()]
    for action in actions:
        state = deepcopy(chain[-1])
        if action in ('activate','revert'):
            state['now_ms'] += 10
        trial(e, state, action, 200)
        chain.append(state)
    counters = Counter()
    def check_bad(stage, state, tag):
        events = deepcopy(state['events'])
        outbox = deepcopy(state['outbox'])
        try:
            if stage:
                trial(e, state, actions[stage-1], 410)
            if stage < 2:
                trial(e, state, actions[stage], 409)
            if stage == 2:
                # 回查 u2 已发现链损，保护必须先于 u3 的期末结账。
                same([state['fenced'],state['protection']['first_ms']], [True,5010], tag)
                alarm = trial(e, state, 'observe', 200)['data']
                assert 'chain' in alarm['gaps']
                same([alarm['first_stop_ms'],state['alarm']['first_stop_ms'],alarm['observed_ms']],
                     [5010,5010,86405010], 'r8 stop and observation clocks')
            if stage in (2,3):
                trial(e, state, 'recheck', 409)
            if stage in (2,3,4):
                trial(e, state, 'revert', 409)
                assert state['fenced'] and state['pointer']=='r8'
            assert state['events']==events and state['outbox']==outbox
        except (ValueError,AssertionError) as exc:
            raise AssertionError((stage,tag,exc)) from exc
        counters[stage] += 1
    copies = [('events',), ('outbox',), ('events','outbox')]
    for stage, initial in enumerate(chain):
        for locations in copies:
            if stage < 2:
                state = deepcopy(initial)
                for loc in locations:
                    state[loc].append(deepcopy(chain[2]['events'][0]))
                check_bad(stage,state,('premature',locations))
                continue
            for ix,event in enumerate(initial['events']):
                # 即使同时篡改两份且时点仍在审批和租期之间，也得对照原提交。
                for field in [*event, 'missing', 'shifted']:
                    state = deepcopy(initial)
                    for loc in locations:
                        if field=='missing':
                            state[loc].pop(ix)
                        elif field=='shifted':
                            state[loc][ix]['effective'] -= 1
                        else:
                            state[loc][ix][field] = {'sequence':9-ix,'effective':4010}.get(field,'wrong')
                    check_bad(stage,state,(locations,ix,field))
        for name in initial['decisions']:
            for fault in ['missing','signature','backdated','substitution']:
                state = deepcopy(initial)
                vote = state['decisions'][name]
                if fault=='missing':
                    del state['decisions'][name]
                elif fault=='signature':
                    state['signed'][name] = 'wrong'
                else:
                    if fault=='backdated':
                        vote['decided_at'] = vote['issued'] - 1
                    else:
                        vote['check'] = 'foreign'
                    state['signed'][name] = e['digest'](vote)
                check_bad(stage,state,(name,fault))
    same([counters[i] for i in range(6)],[3,7,37,37,41,74],'history mutation counts')
    # 两项指标均合格也不能用损坏的历史证明当前服务安全。
    e['D']['performance']['alarm']['elapsed'][-1][0] = 250
    state = deepcopy(chain[2])
    state['outbox'][0]['sequence'] = 9
    check_bad(2,state,'healthy metrics, conflicting history')
    print('E:', sum(counters.values()), 'altered histories blocked, including replay after each commit')
    # 两份副本都正确时，反向破坏独立保存的决定、提交原件及原回复。
    e['D']['performance']['alarm']['elapsed'][-1][0] = 251
    counters.clear()
    for stage,action in enumerate(actions,1):
        state = deepcopy(chain[stage])
        request = state['requests'][action]
        token = request['op']+'/'+request['key']
        state['receipts'][token][1]['data']['extra'] = 'unbound'
        trial(e,state,action,410)
        for ident in chain[stage]['attest']:
            for key in ['binding','vote','stamp']:
                state = deepcopy(chain[stage])
                row = state['attest'][ident]
                if key=='stamp':
                    row[key] = 'stale'
                else:
                    row[key]['grant'] = 2
                check_bad(stage,state,('attest',ident,key))
        for ident in chain[stage]['commits']:
            for key in ['event','stamp']:
                state = deepcopy(chain[stage])
                row = state['commits'][ident]
                if key=='stamp':
                    row[key] = 'stale'
                else:
                    row[key]['effective'] = 999999999
                check_bad(stage,state,('commits',ident,key))
    same(sum(counters.values()),31,'original attestations')
    print('E: 31 damaged original records and 5 corrupted replay responses refused')


def activation_basis():
    """冻结后换来源。只撤新监测材料时，仍可核对原有依据。"""
    e = exercise_from_disk()
    d, c = e['D'], e['C']
    d['performance']['alarm']['elapsed'][-1][0] = 250
    current = e['exercise']()
    trial(e,current,'review',200)
    current['now_ms'] += 10
    trial(e,current,'activate',200)
    # 到期时 M 双票与 J9 仍未到齐，不能据此撤销有效的 J8。
    for field in ('monitorVotes','monitorBlind','monitorRuling','restoreO0'):
        del d[field]
    del d['performance']['restore']
    stable = deepcopy(current)
    ok = trial(e,stable,'observe',200)['data']
    same([ok['state'],ok['first_stop_ms'],ok['observed_ms']],['stable',None,86405010],'M pending')
    rows = c['supplement_rows']()
    handoff = c['supplement_handoff'](rows)
    assert c['verify_supplement'](rows,handoff)
    same([handoff[k] for k in ('status','representative','edge','counter')],
         ['AWAIT_RECHECK','EY-04','EY-01','EY-02'],'supplement')
    # 原案被补证件替代或原票作废，已稳定回执不能继续证明仍可读。
    for source,field,value in [(c['source'],'rows',rows),(c['source'],'handoff',handoff),
                               (d['validationVotes'],'originals',[]),(d['ruling']['V1-3'],'at',4100)]:
        original = source[field]
        try:
            source[field] = value
            stale = deepcopy(stable)
            stale['now_ms'] += 9
            trial(e,stale,'observe',410)
            same([stale['fenced'],stale['protection']['first_ms'],stale['pointer']],
                 [True,86405019,'r8'],field)
            assert stale['receipts']==stable['receipts'] and stale['alarm']==stable['alarm']
            early = deepcopy(current)
            early['now_ms'] += 17
            trial(e,early,'activate',410)
            early['now_ms'] += 13
            report = trial(e,early,'observe',200)['data']
            same([report['first_stop_ms'],report['observed_ms'],report['p95_ms']],
                 [5027,5027,None],field)
            assert 'evidence' in report['gaps']
        finally:
            source[field] = original
        trial(e,stale,'observe',410)
        trial(e,early,'recheck',409)
        assert stale['fenced'] and early['fenced']
    print('C → E: four activation losses with M and J9 absent, stop time held on replay')


def live_alarm():
    """在第十二窗结果产生前即已确认的风险应按实际发生时点停用。"""
    e = exercise_from_disk()
    active = e['exercise']()
    trial(e, active, 'review', 200)
    active['now_ms'] += 5
    trial(e, active, 'activate', 200)
    first = dict(offset_ms=10,completed=1,settled=20,held=380,timeout=0)
    items = [('cost',dict(settled=401,held=0)),('reserved',dict(settled=21,held=380)),
             ('timeout',dict(timeout=1)),('reserved',dict(settled=None,held=401))]
    for reason,breach in items:
        state = deepcopy(active)
        state['live'] = [first,dict(first,offset_ms=17,**breach)]
        response = trial(e,state,'observe',200)
        same([state['fenced'],response['data']['observed_ms']],[True,5022],breach)
        assert reason in response['data']['breaches']
        trial(e,state,'recheck',409)
        trial(e,state,'revert',409)
        assert state['fenced']
    print('E: four running totals stopped the batch before the reporting deadline')
    # 累计数、点时占用、期末结清分别验证。只有占用下降且累计数相符者可正常封账。
    e['D']['performance']['alarm']['elapsed'][-1][0] = 250
    later = dict(first,offset_ms=17,completed=2,settled=23,held=0)
    for changes,gap,at in [({},None,86405005),({'completed':0},'count',5022),
                            ({'settled':19},'cost',5022),({'settled':93},'cost',86405005),
                            ({'completed':12,'timeout':1},'count',5022)]:
        state = deepcopy(active)
        state['live'] = [first,dict(later,**changes)]
        report = trial(e,state,'observe',200)['data']
        same([report['observed_ms'],state['fenced']], [at, gap is not None], changes)
        if gap is None:
            assert not report['gaps'] and report['state']=='stable'
        else:
            assert gap in report['gaps']
            if 'timeout' in changes:
                assert 'timeout' in report['breaches']
            trial(e,state,'recheck',409)
            trial(e,state,'revert',409)
            assert state['fenced']
    print('E: falling holds allowed, regressing totals and conflicting final settlement held')


def authority_and_cost(f):
    """F 的验收有效期、E 的切换租约和生效后首停是三条独立边界。"""
    e = exercise_from_disk()
    normal = e['exercise']()
    for start in (5000,5731,5999):
        active = deepcopy(normal)
        active['now_ms'] = start
        trial(e,active,'review',200)
        trial(e,active,'activate',200)
        binding = active['binding']
        assert binding['validUntil']==7000
        for now in (6999,7000):
            assert f['admissible'](active['check'],binding,now,active['limits']) is (now<7000)
        for at,status in ((6,200 if start+6<6000 else 410),(7,410),(17,410),(2000,410)):
            state = deepcopy(active)
            state['now_ms'] += at
            state['live'] = [dict(offset_ms=7,completed=1,settled=399,held=2,timeout=0)]
            trial(e,state,'activate',status)
            assert state['fenced'] is (at>=7)
            if at<7:
                continue
            assert state['protection']['first_ms']==start+7
            # 迟到的监测回执不能借当前时刻续租，过期重取要退役。
            report = e['transact'](state,state['requests']['observe'])
            assert report['status']==200 and report['data']['first_stop_ms']==start+7
            assert 'reserved' in report['data']['breaches']
            trial(e,state,'observe',200 if at<1007 else 410)
            trial(e,state,'recheck',409)
            assert state['fenced'] and state['pointer']=='r8'
    # 先查失效的旧启用单才看到期末时延超限。随后损坏启用依据，
    # 即使补回原件，也不能仅凭已在账的期末告警通过 J9。
    state = deepcopy(active)
    state['now_ms'] += 86400000
    trial(e,state,'activate',410)
    trial(e,state,'observe',200)
    control = deepcopy(state)
    trial(e,control,'recheck',200)
    trial(e,control,'revert',200)
    missing = e['D']['resultWitnesses'].pop('V1-3')
    try:
        trial(e,state,'recheck',409)
    finally:
        e['D']['resultWitnesses']['V1-3'] = missing
    trial(e,state,'recheck',409)
    trial(e,state,'revert',409)
    assert state['fenced'] and state['pointer']=='r8'
    print('F → E: receipt expiry, switch lease and runtime fence at three activation times')


def clock_and_rollback():
    """F 成本超过上限的记录不能因时标越界而从 E 的恢复检查中消失。"""
    e = exercise_from_disk()
    current = e['exercise']()
    trial(e,current,'review',200)
    trial(e,current,'activate',200)
    start, duration = current['now_ms'], 86400000
    first = dict(offset_ms=5,completed=1,settled=20,held=0,timeout=0)
    for offset in (-1,duration+1):
        for now in (0,17,duration-1,duration,duration+1):
            state = deepcopy(current)
            state.update(now_ms=start+now,live=[first,dict(first,offset_ms=offset,settled=401)])
            # 上界外的时标已经无效，不能被当作尚未抵达的有效时间。
            trial(e,state,'activate',410)
            stopped = start+(5 if now>=5 else 0)
            assert state['fenced'] and state['protection']['first_ms']==stopped
            report = e['transact'](state,state['requests']['observe'])
            assert report['status']==200
            data = report['data']
            same([data['first_stop_ms'],data['net']], [stopped,401], 'known charge')
            assert 'clock' in data['gaps'] and 'cost' in data['breaches']
            saved = deepcopy(state['alarm'])
            trial(e,state,'recheck',409)
            state['live'].pop()
            state['requests']['recheck']['key'] = 'retry-after-loss'
            trial(e,state,'recheck',409)
            trial(e,state,'revert',409)
            assert state['fenced'] and state['pointer']=='r8' and state['alarm']==saved
    # 合法上界到达前只取首行。到期后，即使超费行改成 20，旧恢复依据也未成立。
    state = deepcopy(current)
    state.update(now_ms=start+17,live=[first,dict(first,offset_ms=duration,settled=401)])
    trial(e,state,'activate',200)
    assert not state['fenced']
    state['now_ms'] = start+duration
    trial(e,state,'activate',410)
    assert state['protection']['first_ms']==state['now_ms']
    state['live'][-1]['settled'] = 20
    result = e['transact'](state,state['requests']['observe'])
    assert result['status']==200 and 'cost' in result['data']['breaches']
    trial(e,state,'recheck',409)
    trial(e,state,'revert',409)
    assert state['fenced'] and state['pointer']=='r8'
    print('F → E: 10 invalid clock cases and a corrected charge at the valid endpoint stayed fenced')


def split_settlement():
    """同一个完整截面分批收到，持有的原账和签发时点应与整批核算一致。"""
    e = exercise_from_disk()
    active = e['exercise']()
    active['now_ms'] = 5731
    trial(e,active,'review',200)
    trial(e,active,'activate',200)
    def bill(t,paid,done=1,held=0,late=0):
        return dict(offset_ms=t,completed=done,settled=paid,held=held,timeout=late)
    first = bill(7,401)
    for initial,extra,at,net in (
            (first,bill(7,415,2),7,415),(first,bill(7,401,2),7,401),(first,first,7,401),
            (first,bill(6,350),7,401),(first,bill(6,402),6,402),(first,bill(8,455,2),7,401),
            (first,bill(18,455,2),7,401),(first,bill(7,400,2),7,401),
            (bill(7,398,held=3),bill(7,399,2,held=2),7,399),
            (bill(7,300,late=1),bill(7,320,2,late=1),7,320),
            (bill(7,None),bill(7,80,2),7,80)):
        issued = []
        for divided in (False,True):
            s = deepcopy(active)
            s.update(now_ms=5748,live=[initial])
            if divided:
                trial(e,s,'activate',410)
            s['live'].append(extra)
            reply = trial(e,s,'observe',200)
            body = reply['data']
            assert s['fenced'] and e['history_ok'](s)
            assert body['net']==net and body['observed_ms']==body['first_stop_ms']==5731+at
            issued.append((s['alarm'],reply))
            s['now_ms'] = 5731+at+999
            same(trial(e,s,'observe',200),reply,'unexpired')
            s['now_ms'] += 1
            trial(e,s,'observe',410)
        same(issued[0],issued[1],'split delivery')
    # 连续补到后撤件或改低实结，新增异常不得冲掉先前已证最高实结。
    for replacement in ([],[bill(7,401,late=1)]):
        s = deepcopy(active)
        s.update(now_ms=5748,live=[first])
        trial(e,s,'activate',410)
        s['live'].append(bill(7,415,2))
        trial(e,s,'activate',410)
        s['live'] = replacement
        data = trial(e,s,'observe',200)['data']
        assert data['net']==415 and data['first_stop_ms']==5738 and 'cost' in data['breaches']
        if replacement:
            assert 'timeout' in data['breaches']
        trial(e,s,'recheck',409)
        trial(e,s,'revert',409)
    s = deepcopy(active)
    s.update(now_ms=5748,live=[first])
    trial(e,s,'observe',200)
    snapshot = deepcopy(s)
    s['live'].append(bill(7,415,2))
    trial(e,s,'observe',410)
    assert s['protection']['supplement']['reading']['net']==415
    s['live'].pop()
    trial(e,s,'observe',410)
    trial(e,s,'recheck',409)
    for name in ('alarm','receipts','accepted','events','decisions'):
        same(s[name],snapshot[name],name)
    print('F → E: 11 split settlements, receipt expiry, pre-signature loss and immutable signed observation')


def registration_and_reuse(f):
    """同一份已签的历史结果可反查，不必然能当作本轮协议有效的实证。"""
    a,d=[runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    item=f['incremental'](a,d,'base',None)
    loaded=a['build']()
    report=d['evaluate'](loaded,issuer=a)
    args=(item['a'],item['d'],loaded,report)
    protocol=a['data']['protocol']
    assert f['compare'](*args,issuer=a,analysis=d)
    for key,alternative in (('rev','V2'),('inclusive',False),('tick_ms',2),
                            ('outcome','first team arrival < D'),('purpose','validation')):
        prior=protocol[key]
        try:
            protocol[key]=alternative
            assert f['compare'](*args) and not f['compare'](*args,issuer=a,analysis=d)
            for use in ('base','late','whatif'):
                try:f['incremental'](a,d,use,item)
                except ValueError as err:
                    assert str(err) in ('PREFIX_DRIFT','protocol_conflict')
                else:raise AssertionError(('wrong registration reused',key,use))
        finally:
            protocol[key]=prior
        again=f['incremental'](a,d,'base',item)
        assert again['reused']==list('abcdefg') and again['changed']==[]
        assert f['compare'](again['a'],again['d'],loaded,report,issuer=a,analysis=d)
    print('A → D → F: five changes stop 15 fresh or reused analyses, historical comparison retained')


def monitor_reports():
    """从审核者收到的费用、首次停止、报告依据和恢复资格分别核对同刻结清。"""
    e=exercise_from_disk()
    sample=e['exercise']()
    trial(e,sample,'review',200)
    sample['now_ms']=5003
    trial(e,sample,'activate',200)
    statement=e['D']['performance']['alarm']
    statement['fixed']=329
    window=86400000
    for split in (False,True):
        for offset in (window-1,window):
            for paid,held in ((400,1),(401,0)):
                s=deepcopy(sample)
                s['now_ms']=5003+offset
                if split:trial(e,s,'activate',410)
                s['live']=[dict(offset_ms=offset,completed=12,settled=paid,held=held,timeout=0)]
                reply=trial(e,s,'observe',200)
                report=s['alarm']
                due=offset==window
                expected={'reserved' if held else 'cost'}
                if due:expected.update(('cost','latency'))
                assert report['net']==(401 if due else paid)
                assert report['p95_ms']==(251 if due else None)
                assert set(report['breaches'])==expected and not report['gaps']
                assert s['fenced'] and reply['data']['first_stop_ms']==5003+offset
                original=deepcopy(report)
                statement['fixed']=338
                try:
                    trial(e,s,'observe',410 if due else 200)
                    assert s['alarm']==original and s['fenced']
                    trial(e,s,'recheck',409)
                finally:statement['fixed']=329
    s=deepcopy(sample)
    s['live']=[]
    for n,(received,value) in enumerate(((5012,401),(5020,415),(5026,427)),1):
        s['now_ms']=received
        s['live'].append(dict(offset_ms=7,completed=n,settled=value,held=0,timeout=0))
        trial(e,s,'activate',410)
        assert s['protection']['first_ms']==5010 and s['fenced']
        earlier=deepcopy(s)
        earlier['now_ms']=received-1
        trial(e,earlier,'observe',409)
        assert earlier['accepted']==s['accepted'] and 'alarm' not in earlier
        earlier['now_ms']=received
        current=trial(e,earlier,'observe',200)['data']
        assert current['net']==value and current['first_stop_ms']==5010
        assert max(r['when'] for r in earlier['accepted'].values())==received
    print('E → F: eight pre-close and close statements, three successive late deliveries')


def route_evidence(f):
    """跨窗撞根在接后效前拒绝。异局同名、真正近路与路线未知各自独立。"""
    a,d = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    def local(case='base',old=None):
        return f['incremental'](a,d,case,old)
    def check(case,result):
        whole = a['build'](case)
        assert f['compare'](result['a'],result['d'],whole,d['evaluate'](whole,issuer=a),issuer=a,analysis=d)
    base = local()
    original = csv.DictReader
    api = a['get_rows'].__globals__
    def record(name):
        def watch(*args,**kwargs):
            if (args[0]=='result' if name=='projection_revisions' else args[2]=='result'):
                reads.append(name)
            return a[name](*args,**kwargs)
        return watch
    class Edit(original):
        def __next__(self):
            row = super().__next__()
            if row.get('source')==source and 'orders' in row:
                row.update(orders=order,route=route)
            return row
    reads = []
    try:
        csv.DictReader = Edit
        for name in ('projection_revisions','ask'):
            api[name] = record(name)
        source = 'c'
        for order,route,case in product(('m2','m2r'),('outer','short','unknown'),
                                        ('base','once','outcomeGap','goalNU','whatif')):
            reads = []
            for previous in ([base] if case=='whatif' else [None,base]):
                try:
                    local(case,previous)
                except ValueError as err:
                    assert str(err) in ('CHOICE_DRIFT','ROOT_COLLISION')
                else:
                    raise AssertionError((order,route,case,'duplicate root'))
                assert not reads
        for source,order,route,expected,delta in (
                ('c','m3','outer',True,[1,6]),('c','m3','short',False,[2,3]),
                ('c','m3','unknown',None,[1,2]),('d','m2r','unknown',None,[0,1])):
            rebuilt = local()
            check('base',rebuilt)
            point = next(r for r in rebuilt['rows'] if r['source']==source)
            assert point['adopt'] is expected and rebuilt['d']['delta']==delta
            if expected is None:
                assert rebuilt['d']['adoption']==[3,5] and point['start_ms'] is not None
                assert rebuilt['d']['appearance']==([3,5] if source=='c' else [2,4])
                assert point['on_time'] is (source=='d')
            check('whatif',local('whatif',rebuilt))
    finally:
        csv.DictReader = original
        for name in ('projection_revisions','ask'):
            api[name] = a[name]
    same(local()['a'],base['a'],'restore')
    print('A → D → F: 54 cross-window root collisions before results. Unknown routes retained')


def refer_after_loss():
    """C 撤审计样本或 M 撤原票时，待切的旧章永久失效。新案只送审。"""
    e = exercise_from_disk()
    c, d = e['C']['source'], e['D']
    ready = e['exercise']()
    trial(e,ready,'review',200)
    live = deepcopy(ready)
    trial(e,live,'activate',200)
    undo = deepcopy(live)
    trial(e,undo,'observe',200)
    trial(e,undo,'recheck',200)
    complete = c['audit']
    missing = [row for row in complete if row['id'] not in ('W2','W3')]
    try:
        c['audit'] = missing
        trial(e,live,'activate',410)
        stop = trial(e,live,'observe',200)['data']
        assert stop['first_stop_ms']==ready['now_ms'] and 'evidence' in stop['gaps']
    finally:
        c['audit'] = complete
    trial(e,live,'recheck',409)
    assert live['pointer']=='r8' and live['fenced']
    for seed,ident,review,switch,source,field,value in (
            (ready,'d8','review','activate',c,'audit',missing),
            (undo,'d9','recheck','revert',d,'monitorVotes',None)):
        s = deepcopy(seed)
        saved = source[field]
        try:
            source[field] = value
            trial(e,s,switch,409)
            assert e['replacement'](s,'renew',ident)['status']==409
        finally:
            source[field] = saved
        trial(e,s,review,410)
        trial(e,s,switch,409)
        issue = e['replacement'](s,'renew',ident)
        assert issue['status']==200 and e['replacement'](s,'renew',ident)==issue
        docket = issue['data']
        batch = docket['batch']
        request = deepcopy(seed['requests'][review])
        request['key'] = 'review/'+batch
        request['body']['evaluation'] = ('v68/' if ident=='d8' else 'b68/')+batch
        assert docket['state']=='AWAIT_RECHECK' and docket['job']=='J'+ident[-1]+'/'+batch
        same(docket['review'],request,'fresh batch')
        assert e['verify_referral'](s,request)
        assert not e['verify_referral'](s,dict(request,body=seed['requests'][review]['body']))
        assert e['transact'](s,request)['status']==409
        trial(e,s,switch,409)
        for k in ('pointer','fenced','decisions','signed','events','commits','outbox','accepted','receipts'):
            same(s[k],seed[k],k)
    print('C → E: missing audit rows fenced r8. J8 and J9 re-filed without reusing a signature')


def result_windows(f):
    """同步错接上游与独立全量的原件。即使两路同错，也要能从时刻和分母发现。"""
    a = runpy.run_path(str(K / '10A.py'))
    d = runpy.run_path(str(K / '10D.py'))
    def lookup(data, source):
        return next(row for row in data['rows'] if row['source']==source)
    def local(name, previous):
        return f['incremental'](a,d,name,previous)
    def matches(result, name):
        full = a['build'](name)
        return f['compare'](result['a'],result['d'],full,d['evaluate'](full,issuer=a),issuer=a,analysis=d)
    def rates(packet, arrival, delta):
        stats = packet['d']
        same([stats[k] for k in ('adoption','appearance','arrival','delta')],
             [[4,6],[3,5],arrival,delta],'ferry totals')
    records = raw_ferry()
    assert records['b'][0]==records['c'][0]=='FG-02' and records['b'][1]==1 and records['c'][1]==2
    early = records['b'][6]
    assert early==1555000 < records['c'][2] < records['c'][5]==1758000
    valid = local('base',None)
    read_csv = csv.DictReader
    def substitute(handle,*args,**kwargs):
        raw = read_csv(handle,*args,**kwargs)
        if Path(handle.name).name not in ('signals.csv','10A-result.csv'):
            return raw
        class Projection:
            fieldnames = raw.fieldnames
            def __iter__(self):
                for row in raw:
                    if row['source']==probe:
                        assert row['match']=='FG-02' and row['window']==str(1 if probe=='b' else 2)
                        row['arrival'] = str(injected)
                    yield row
        return Projection()
    try:
        csv.DictReader = substitute
        probe, injected = 'c',early//1000
        wrong = local('base',None)
        assert matches(wrong,'base')
        rates(wrong,[3,5],[1,2])
        for key in ('freeze','choice_digest'):
            same(wrong['a'][key],valid['a'][key],key)
        # 无变更事件却复用旧窗口的局部结果必须在同版全量核对时被拦截。
        try:
            unseen = local('base',valid)
        except ValueError as exc:
            assert str(exc)=='RESULT_DRIFT'
        else:
            assert unseen['changed']==[] and not matches(unseen,'base')
        c = lookup(wrong,'c')
        same([c['arrival_ms'],c['on_time'],c['adopt']], [None,None,True], 'c held')
        assert c['refs']['result_conflict']['raw_ms']==early
        same(c['refs']['result_conflict']['reason'],'BEFORE_WINDOW','window lower bound')
        trace = next(row for row in wrong['d']['windows'] if row['source']=='c')
        same(trace['refs']['result_conflict'],c['refs']['result_conflict'],'D evidence')
        assert trace['key'] in wrong['d']['unknown']['arrival']
        assert not wrong['d']['counterexamples']['timely_but_failed']
        same(lookup(wrong,'b'),lookup(valid,'b'),'b independently supported')
        # 撤 c 的到场依据，统计可能完全相同，原冲突引用不能跟着进入变更包。
        gap = local('outcomeGap',wrong)
        same(gap['changed'],['c'],'drop c result')
        assert matches(gap,'outcomeGap') and 'result_conflict' not in lookup(gap,'c')['refs']
        rates(gap,[3,5],[1,2])
        assert not f['compare'](wrong['a'],wrong['d'],gap['a'],gap['d'],issuer=a,analysis=d)
        # 实启后 22 秒的独立见证不得因短于 42 秒的估计行程而被丢弃。
        injected = 1780
        fast = local('base',gap)
        assert matches(fast,'base') and fast['changed']==['c']
        rates(fast,[4,6],[1,2])
        assert lookup(fast,'c')['on_time'] is True
        # b 在下一独立任务成立时失去归属，c 在本次实启时开始允许独立到场正证。
        for probe,injected,reason,arrival,delta in [
                ('b',1748,None,[2,6],[-1,6]),('b',1749,'AFTER_WINDOW',[2,5],[0,1]),
                ('c',1757,'BEFORE_START',[3,5],[1,2]),('c',1758,None,[4,6],[1,2])]:
            sample = local('base',None)
            assert matches(sample,'base')
            rates(sample,arrival,delta)
            row = lookup(sample,probe)
            if reason:
                same(row['refs']['result_conflict'],dict(reason=reason,raw_ms=injected*1000),probe)
                assert row['on_time'] is None and row['arrival_ms'] is None
            else:
                assert row['arrival_ms']==injected*1000 and row['on_time'] is (probe=='c')
    finally:
        csv.DictReader = read_csv
    restored = local('base',gap)
    same(restored['changed'],['c'],'corrected c result')
    assert matches(restored,'base') and not matches(wrong,'base')
    same(lookup(restored,'c'),lookup(valid,'c'),'restore original c')
    rates(restored,[3,6],[1,6])
    same(restored['d']['counterexamples']['timely_but_failed'],[trace['key']],'restored failure')
    # 只撤 A 当前登记。D 本地底稿不随动，增量和全量都应核 A 实件。
    registration = a['data']['task_windows'].pop('c')
    try:
        local('base',restored)
    except ValueError as exc:
        assert str(exc)=='RESULT_DRIFT'
    else:
        raise AssertionError('stale arrival admitted without a task window')
    rebuilt = local('base',None)
    assert matches(rebuilt,'base')
    same(rebuilt['changed'],list('abcdefg'),'scope rebuild')
    same(lookup(rebuilt,'c')['refs']['result_conflict'],
         dict(reason='WINDOW_UNKNOWN',raw_ms=1803000),'c window absent')
    rates(rebuilt,[3,5],[1,2])
    a['data']['task_windows']['c'] = registration
    corrected = local('base',None)
    assert corrected==valid and f['compare'](corrected['a'],corrected['d'],valid['a'],valid['d'],issuer=a,analysis=d)
    assert not matches(rebuilt,'base')
    print('A → D → F: cross-window result held, stale rows stopped, c alone refreshed and restored')


def missing_prefix_times(f):
    """原件缺时或补回都只重取该窗。禁止用全量入口指导局部阶段。"""
    a,d = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    def forbidden(*args,**kwargs):
        raise AssertionError('used a full reader during local assembly')
    def delta(previous):
        return f['incremental'](dict(a,build=forbidden),dict(d,evaluate=forbidden),'base',previous)
    base = delta(None)
    reader = csv.DictReader
    class Missing(reader):
        def __next__(self):
            row = super().__next__()
            if row.get('source')==unit and 'travel' in row:
                row.update(patch)
            return row
    for unit in 'bcdefg':
        original = next(x for x in base['rows'] if x['source']==unit)
        goal = a['data']['window_goals'][unit]
        deadline = goal['deadline_ms']
        for patch in (dict(travel=''),dict(travel='',free=''),dict(travel='',path='blocked'),
                      dict(deadline=''),dict(deadline='',travel=''),dict(deadline='',travel='',path='blocked')):
            try:
                csv.DictReader = Missing
                if 'deadline' in patch:
                    goal['deadline_ms'] = None
                partial = delta(base)
                assert partial['changed']==[unit]
                full = a['build']()
                report = d['evaluate'](full,issuer=a)
                assert f['compare'](partial['a'],partial['d'],full,report,issuer=a,analysis=d)
                row = next(x for x in partial['rows'] if x['source']==unit)
                assert row['eligible'] is (False if patch.get('path')=='blocked' else None)
                assert row['latest_ms'] is row['slack_ms'] is None
                assert row['on_time'] is (None if 'deadline' in patch else original['on_time'])
                for key in ('start_ms','arrival_ms'):
                    same(row[key],original[key],unit)
                for key in ('deadline','travel'):
                    if key in patch:
                        assert row[key+'_ms'] is None
                if unit=='f':
                    same([report['arrival'],report['delta']],[[2,5],[2,3]],'f unavailable')
            finally:
                csv.DictReader = reader
                goal['deadline_ms'] = deadline
            restored = delta(partial)
            assert restored['changed']==[unit]
            assert f['compare'](restored['a'],restored['d'],base['a'],base['d'],issuer=a,analysis=d)
    print('A → D → F: 36 missing time cases and 36 corrections refresh only the affected window')


def same_value_new_source(f):
    """许可和数值均未改变时，核对每一阶段的修订及旧父件。"""
    a,d = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    reader = csv.DictReader
    class Replacement(reader):
        def __next__(self):
            row = super().__next__()
            if row.get('source')==unit:
                row.update({k:v for k,v in patch.items() if k in row})
            return row
    def delta(case,previous):
        return f['incremental'](a,d,case,previous)
    def agrees(result,case):
        full = a['build'](case)
        return f['compare'](result['a'],result['d'],full,d['evaluate'](full,issuer=a),issuer=a,analysis=d)
    for unit,base,change,field,removed,revision in (
            ('c',dict(receipt=''),{},'goal','unknown','goal_revision'),
            ('f',dict(deadline=''),{},'deadline_ms',None,'goal_revision'),
            ('b',{},dict(travel='042'),None,None,'prefix_revision'),
            ('c',dict(receipt=''),dict(order_covered='gap'),None,None,'action_revision'),
            ('b',{},dict(start='01513'),None,None,'action_revision'),
            ('b',{},dict(arrival='01555'),None,None,'result_revision')):
        target = a['data']['window_goals'][unit]
        original = deepcopy(target)
        try:
            patch = base
            csv.DictReader = Replacement
            before = delta('base',None)
            assert agrees(before,'base')
            patch = dict(base,**change)
            if field:
                target[field] = removed
            changed = delta('base',None)
            assert agrees(changed,'base')
            def point(result):
                return next(r for r in result['rows'] if r['source']==unit)
            for key in ('eligible','adopt','start_ms','arrival_ms','on_time'):
                same(point(changed)[key],point(before)[key],(unit,key))
            assert point(changed)['refs'][revision] != point(before)['refs'][revision]
            for key in ('adoption','appearance','arrival','delta','bounds'):
                same(changed['d'][key],before['d'][key],(unit,key))
            prior = revision in ('goal_revision','prefix_revision')
            for key,altered in (('freeze',prior),('choice_digest',revision!='result_revision'),
                                ('observed_digest',True)):
                assert (before['a'][key]!=changed['a'][key])==altered,(unit,key,revision)
            assert not agrees(before,'base')
            try:
                d['evaluate'](before['a'],issuer=a)
            except ValueError as exc:
                assert str(exc)=='source_replaced'
            else:
                raise AssertionError('accepted superseded source')
            if prior:
                refreshed = delta('base',before)
                assert refreshed['changed']==[unit] and agrees(refreshed,'base')
            # 行动、结果不准提前供给名单。旧父版不能直接用于新一轮推演。
            for case in (('whatif',) if prior else ('base','whatif')):
                try:
                    stale = delta(case,before)
                except ValueError as exc:
                    assert str(exc) in ('choice_seal','CHOICE_DRIFT','RESULT_DRIFT','PREFIX_DRIFT')
                else:
                    assert not agrees(stale,case)
            assert agrees(delta('whatif',changed),'whatif')
        finally:
            csv.DictReader = reader
            a['data']['window_goals'][unit] = original
    print('A → D → F: six equal-valued replacements retired the old evidence at its own stage')


def wrong_witnesses():
    """留出后效不得借用另一来源的时刻或身份。有旧签时和新申请同验。"""
    e = exercise_from_disk()
    raw = e['D']['resultWitnesses']
    ready = e['exercise']()
    trial(e, ready, 'review', 200)
    checks = 0
    for name,origin in raw.items():
        other = next(record for key,record in raw.items() if key!=name)
        for key,invalid in [('match',other['match']),('source',other['source']),('root','q'),
                            ('at',20000),('at',40001),('at',other['at'])]:
            saved = origin[key]
            try:
                origin[key] = invalid
                changed = e['exercise']()
                assert not changed['evidence_ok']
                same(changed['predictions'],ready['predictions'],'no outcome leakage')
                trial(e, changed, 'review', 409)
                trial(e, deepcopy(ready), 'review', 410)
                trial(e, deepcopy(ready), 'activate', 409)
            finally:
                origin[key] = saved
            checks += 1
    trial(e,ready,'activate',200)
    print('E:', checks, 'foreign or out-of-window outcomes denied before and after approval')


def stale_authority(f):
    """旧键的受理代次过期时，退役、错版与租期均不得先泄露。"""
    e = exercise_from_disk()
    state = e['exercise']()
    count = 0
    for action in ('review','activate','observe','recheck','revert'):
        trial(e,state,action,200)
        for revoked,expired,changed in product((False,True),repeat=3):
            stale = deepcopy(state)
            if revoked:
                stale['authorized'] = False
            else:
                stale['grant'] += 1
            if expired:
                stale['now_ms'] += 10000
            if changed:
                stale['requests'][action]['snapshot'] = 'other'
            trial(e,stale,action,403)
            count += 1
    # 直接重演 F 的实际五次受理。用同一受理表叠加错代与退役，核拒绝优先级。
    import sys
    event = None
    def capture(frame, what, _):
        nonlocal event
        if frame.f_code is f['wire_walk'].__code__ and what=='return':
            event = frame.f_locals['event']
    previous = sys.getprofile()
    examples = f['messages']()
    try:
        sys.setprofile(capture)
        f['wire_walk'](examples)
    finally:
        sys.setprofile(previous)
    for req,good in examples:
        for revoked,retired,changed in product((False,True),repeat=3):
            sample = dict(req,snapshot='other') if changed else req
            rejection = event(sample,epoch=1 if revoked else 2,authorized=not revoked,retired=retired)
            same([rejection[k] for k in ('status','code','snapshot','data')],
                 [403,'DENIED',None,None], 'F revoked + stale')
            count += 1
        same(event(req),good,'F original isolated grant')
    print('E and F:',count,'revoked and reissued old-key combinations refused without content')


if __name__ == '__main__':
    fns = runpy.run_path(str(K / '10F.py'))
    recompute(fns)
    registration_and_reuse(fns)
    monitor_reports()
    release(runpy.run_path(str(K / '10E.py')), fns)
    adjudication()
    interrupted()
    chronology()
    closure_boundaries()
    missing_passage()
    distinct_reviews()
    consecutive_decisions()
    hard_limits()
    chain_integrity()
    activation_basis()
    live_alarm()
    authority_and_cost(fns)
    clock_and_rollback()
    split_settlement()
    refer_after_loss()
    result_windows(fns)
    route_evidence(fns)
    missing_prefix_times(fns)
    same_value_new_source(fns)
    wrong_witnesses()
    stale_authority(fns)
