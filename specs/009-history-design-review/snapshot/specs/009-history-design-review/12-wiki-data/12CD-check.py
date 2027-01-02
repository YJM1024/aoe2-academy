"""009 r1，T051。独立核对两道教学题中的原行、许可与候选，只在内存改题。"""
import csv
import json
import runpy
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PILOT = ROOT / 'outputs/design-pilot/kpx-01/12/0002/out'


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def verify_scope():
    # 分清历史章节与本轮按任务分配的实际责任，不为下游签收。
    atlas = {r['点编号']: r for r in rows(ROOT / 'docs/capabilities/entity-map.csv')}
    scope = {r['点编号']: r for r in rows(PILOT / 'scope.csv')}
    claims = {k for k, r in scope.items() if r['专题入口'] == 'claims.md'}
    other = {'K1.03', 'F49.03', 'F51.01', 'F51.02', 'F78.01', 'K6.01', 'K6.02', 'K6.03',
             'F58.01', 'L2.03', 'F60.02'}
    table = rows(HERE / 'trace.csv')
    assigned = defaultdict(set)
    for r in table:
        for code, check, name in [('T043', 'T044', '12C'), ('T045', 'T046', '12D')]:
            if code not in r['修订任务'].split():
                continue
            k = r['点编号']
            assert k not in assigned[code] and check in r['自查任务'].split()
            assert name + '.md' in r['设计'].split() and name + '.py' in r['复算入口'].split()
            assert all(r[col] == value for col, value in scope[k].items())
            assert r['用例'] and r['补充理由与验法']
            assigned[code].add(k)
    c, d = assigned['T043'], assigned['T045']
    by_id = {r['点编号']:r for r in table}
    direct = rows(HERE / 'edges.csv')
    assert c & d == {'F53.02', 'F60.02', 'F78.01'}
    assert (claims | other) - (c | d) == {
        'F51.01', 'F51.02', 'F54.01', 'F54.03', 'F55.01', 'F56.01', 'F59.02', 'K6.01'}
    for items, counts, pairs, outside in [
            (claims, (18, 8), 40, 10), (claims | other, (24, 13), 65, 14),
            (c, (5, 3), 22, 6), (d, (20, 20), 57, 8), (c | d, (22, 23), 73, 11),
            (claims | other | c | d, (29, 24), 83, 15)]:
        assert Counter(scope[k]['树'] for k in items) == dict(zip(('功能', '技术'), counts))
        edges = set()
        for k in items:
            for col in ('树', '点编号', '末项', '主对象ID', '对端编号', '本端定位'):
                assert scope[k][col] == atlas[k][col], (k, col)
            for t in scope[k]['对端编号'].split():
                assert k in atlas[t]['对端编号'].split(), (k, t)
                edges.add((k, t) if scope[k]['树'] == '功能' else (t, k))
        assert len(edges) == pairs
        assert len({k for edge in edges for k in edge} - scope.keys()) == outside
        recorded = [r for r in direct if r['功能'] in items or r['技术'] in items]
        assert len(recorded) == pairs and {(r['功能'],r['技术']) for r in recorded} == edges
        for pair in recorded:
            for side in ('功能','技术'):
                if pair[side] in items:
                    row = by_id[pair[side]]
                    assert all(pair[side+field] == row[column] for field,column in
                               [('名','末项'),('对象','主对象ID'),('行','三树行'),('侧验法','补充理由与验法')])
    print('原表与三树反查：12.4 共 26 项 40 对，加入 11 个交接点共 37 项 65 对。')
    print('本轮追溯：T043 八项，T045 四十项，去重 45 项 73 对。连同历史对照共核 53 项 83 对。')


def subsets(names):
    for n in range(len(names) + 1):
        for part in combinations(names, n):
            yield set(part)


def digest(value):
    return sha256(value.encode('utf-8')).hexdigest()


def original(raw):
    # 原清单、同根转载与精确重传分别核。题库的 vectors 和 cases 不作输入。
    assert raw['intake'] == rows(PILOT / 'intake.csv')
    fixture = json.loads((PILOT / 'fixture.json').read_text(encoding='utf-8'))
    for k in ('layouts', 'rules'):
        assert raw['M'][k] == fixture[k]
    assert raw['I']['rules'] == fixture['rules']
    assert raw['I']['layouts']['G1']['outer_u'] == 84
    assert raw['I']['rules'] is not raw['M']['rules']


def manual_rows(raw, closed):
    """对本题 v1 的两种字段，独立拆分、归一及分组。隔离 v2、控制行、重传、未知码和错量纲。"""
    by_key = defaultdict(dict)
    for item in raw['intake']:
        if item['root'] in closed or item['copy_of'] or item['schema'] != 'v1':
            continue
        for i, text in enumerate(item['payload'].split('|'), 1):
            name, field, amount, unit = text.split(':')
            factor = {('duration', 's'): 1000, ('duration', 'ms'): 1, ('power', 'hp'): 1}
            if name in ('U', 'V') and (field, unit) in factor:
                key = '.'.join((item['build'], name, field))
                by_key[key][f"{item['id']}.{i}"] = (
                    item['root'], int(amount) * factor[field, unit], text)
    return by_key


def trace(c, evidence, deps, grants, locators):
    """从一个候选的证据、实际读取与授权边倒查到原行和定位内容。"""
    assert len(set(evidence)) == len(evidence) == len(locators)
    assert len(set(deps)) == len(deps)
    actual = {}
    for eid in evidence:
        e = c['links65'][eid]
        assert e['source'] in c['records19'] and e['available_at'] is not None
        actual[e['locator']] = e['source_digest']
    assert actual == locators, (actual, locators)
    edges = [c['links66'][ref] for ref in deps]
    assert {e['input'] for e in edges if e['role'] == 'raw'} == set(evidence)
    assert {e['input'] for e in edges if e['role'] == 'rights'} == grants | {'actor'}
    for e in edges:
        assert e['consumer'] and e['port'] and e['selector'] and e['hits'] == 1
        assert len(e['fingerprint']) == 64
        if e['role'] == 'rights':
            assert e['input'] in c['grants']
        if e['role'] == 'parent':
            assert e['input'] in c['records19']


def check_fields(raw, closed, c, claims):
    manual = manual_rows(raw, closed)
    indexed = {f['id']: f for f in c['fields']}
    assert len(indexed) == len(c['fields']) == sum(map(len, manual.values()))
    assert {key for key in claims if key.count('.') == 2} == set(manual)
    for key, records in manual.items():
        roots = {root for root, _, _ in records.values()}
        values = {n for _, n, _ in records.values()}
        val = min(values)
        unit = 'ms' if key.endswith('duration') else 'hp'
        # 这道题只预先核明两项数值。撤去一个反方也不能证明剩下的值为真。
        if len(values) > 1:
            state = 'conflict'
        elif val == {'G1.U.duration': 2000, 'G2.V.duration': 1000}.get(key):
            state = 'candidate'
        else:
            state = 'unverified'
        evidence, deps, locators = set(), set(), {}
        for number, (root, value, text) in records.items():
            f = indexed[number]
            assert (f['build'], f['obj'], f['field']) == tuple(key.split('.'))
            assert (f['root'], f['value'], f['unit']) == (root, value, unit)
            expected = 'conflict' if len(values) > 1 else (
                'ready' if number == min(records) else 'merged')
            assert f['status'] == expected
            position = 'row/' + number.replace('.', '/')
            locators[position] = digest(text)
            trace(c, [f['e65']], f['deps'], {root}, {position: digest(text)})
            evidence.add(f['e65'])
            deps.update(f['deps'])
        result = claims[key]
        assert result['roots'] == sorted(roots)
        assert (result['status'], result['value']) == (
            state, val if state == 'candidate' else None), (key, closed, result)
        assert result['unit'] == unit and set(result['e65']) == evidence
        assert set(result['deps']) == deps
        trace(c, result['e65'], result['deps'], roots, locators)


def check_routes(raw, closed, c, claims, root):
    available = {f'{g}.{f[:-2]}': n for g, layout in raw[root]['layouts'].items()
                 for f, n in layout.items() if root not in closed
                 and f'{root}.{g}.{f[:-2]}' not in closed}
    assert {k for k in claims if k.count('.') == 1} == set(available)
    for key, n in available.items():
        build, route = key.split('.')
        result = claims[key]
        assert result['distance'] == n
        grants = {root, f'{root}.{key}'}
        locators = {f'/layouts/{build}/{route}_u': digest(str(n))}
        trace(c, result['dist65'], result['distdeps'], grants, locators)
        rules = None if f'{root}.R' in closed else raw[root]['rules']
        if rules:
            grants.add(f'{root}.R')
            for k, v in rules.items():
                locators['/rules/' + k] = digest(json.dumps(v, ensure_ascii=False))
            # 本题固定 4 人同速且已证两路均通。舍入手算取商和余数。
            q, r = divmod(n * 1000, rules['speed_u_per_s'])
            elapsed = q + int(r != 0) + rules['preparation_ms']
            assert (result['status'], result['value']) == ('candidate', elapsed)
        else:
            assert (result['status'], result['value']) == ('unverified', None)
        assert result['unit'] == 'ms' and result['rules'] == rules
        trace(c, result['e65'], result['deps'], grants, locators)


def check_observation(d, raw):
    item = raw['documents']['match']
    elapsed = item['observed_ms'] - item['queued_ms']
    wait = item['started_ms'] - item['queued_ms']
    assert (elapsed, wait) == (3000, 1000)
    judge = d['reconcile']
    assert judge(2000, elapsed, wait) == 'consistent'
    assert judge(2000, elapsed, None) == 'unverified'
    assert judge(2000, elapsed, wait - 1) == 'conflict'
    assert judge(2000, elapsed, wait, same=False) == 'unverified'
    print('同域扣除排队 1000 ms 后相符，缺等待未核，改少 1 ms 冲突，异域不反驳。')


def integration(C, D):
    raw = C['sample']()
    original(raw)
    collect, propose = C['derive'], D['propose']
    c = collect(raw)
    base = propose(c)
    check_fields(raw, set(), c, base)
    check_observation(D, raw)
    assert set(base) == {'G1.U.duration', 'G1.V.power', 'G2.V.duration',
                         'G1.outer', 'G1.short', 'G2.outer', 'G2.short'}
    u = 'G1.U.duration'
    for closed in subsets(['alpha', 'beta', 'gamma', 'eps']):
        received = collect(raw, withdrawn=closed)
        brief = propose(received)
        check_fields(raw, closed, received, brief)
        if len(closed & {'alpha', 'beta'}) == 1:
            assert brief[u]['value'] == base[u]['value']
            assert brief[u]['ref19'] != base[u]['ref19']
            assert brief[u]['fingerprint'] != base[u]['fingerprint']
        for k in ('G1.outer', 'G1.short', 'G2.outer', 'G2.short'):
            assert brief[k] == base[k]
    print('U/V：4 根撤留 16 组。逐项核原行、子证、冲突和撤一根后的同值换件。')

    # 各自按原料全集独立求交，另验 I 单独接管时不能拼 M。
    for root, names in [
            ('M', ['M', 'M.R', 'M.G1.outer', 'M.G1.short', 'M.G2.outer', 'M.G2.short']),
            ('I', ['I', 'I.R', 'I.G1.outer'])]:
        for closed in subsets(names):
            received = collect(raw, withdrawn=closed)
            brief = propose(received, root=root)
            check_routes(raw, closed, received, brief, root)
            assert brief[u] == base[u]
            other = 'M' if root == 'I' else 'I'
            assert propose(received, root=other) == propose(c, root=other)

    independent = collect(raw, withdrawn={'M'})
    clean = propose(independent, root='I')
    check_routes(raw, {'M'}, independent, clean, 'I')
    old, new = base['G1.outer'], clean['G1.outer']
    assert old['value'] == new['value'] == 42000
    assert old['ref19'] != new['ref19'] and old['fingerprint'] != new['fingerprint']
    assert not set(old['e65']).intersection(new['e65'])
    partial = deepcopy(raw)
    partial['I']['rules'] = None
    received = collect(partial, withdrawn={'M'})
    check_routes(partial, {'M'}, received, propose(received, root='I'), 'I')
    print('M 64 组、I 8 组独立撤留。撤 M 后仅长无耗时，I 全证重建 42000 ms 待审。')

    # 改一根原文，不直接改答案。撤去另一根不能消除新值待核。
    changed = deepcopy(raw)
    part = changed['intake'][3]
    part['payload'] = part['payload'].replace(':2000:ms', ':2001:ms')
    for closed in (set(), {'alpha'}, {'beta'}):
        received = collect(changed, withdrawn=closed)
        brief = propose(received)
        check_fields(changed, closed, received, brief)
    for speed, extra in [(2, 6000), (2, 6001), (3, 1)]:
        changed = deepcopy(raw)
        changed['M']['rules'].update(speed_u_per_s=speed, preparation_ms=extra)
        received = collect(changed)
        brief = propose(received)
        check_routes(changed, set(), received, brief, 'M')
        if speed == 2:
            assert 1560000 - 1512000 - brief['G1.outer']['value'] == 6000 - extra
        else:
            assert brief['G2.outer']['value'] == 33335
    assert raw == C['sample']() and propose(collect(raw)) == base
    print('改 beta 为 2001 ms 后冲突，撤一根复核。改 M 共用准备与速度，验截止、取整与恢复。')


def inspect_intake(C, D):
    raw = C['sample']()
    collect, propose = C['derive'], D['propose']
    current = collect(raw)
    a = current['ledger']
    assert a['items'] == {'1': 'split', '2': 'duplicate', '3': 'split', '4': 'split',
                          '5': 'split', '6': 'isolated', '7': 'split', '8': 'control'}
    assert a['rows'] == {k: v for k, v in a['items'].items() if k != '2'}
    assert {k: v['status'] for k, v in a['atoms'].items()} == {
        '1.1': 'ready', '1.2': 'isolated', '3.1': 'merged', '4.1': 'merged',
        '4.2': 'conflict', '5.1': 'conflict', '7.1': 'ready', '7.2': 'isolated'}
    assert current['quality']['builds'] == {
        'G1': dict(expected=3, registered=2, complete=1, conflicts=1),
        'G2': dict(expected=2, registered=1, complete=0, conflicts=0)}
    assert set(current['quality']['weakest']) == {'G1.V', 'G1.W', 'G2.U', 'G2.V'}
    after = collect(raw, withdrawn={'gamma'})['quality']['objects']['G1.V']
    assert after['structural'] and not after['complete'] and after['holds'] == ['power']
    attack = dict(match='O9', build='G1', view='A', attacker='a@2',
                  projectile='p@1', target='b@1', settlement_ms=8100)
    impact = dict(attack, hit=True, settled_hp=3)
    assert C['actual_hit'](attack, impact) == 3
    for field, alternate in [('projectile', 'p@2'), ('attacker', 'a@3'),
                             ('build', 'G2'), ('view', 'B'), ('settlement_ms', 8101)]:
        assert C['actual_hit'](attack, {**impact, field: alternate}) is None
    ids = [row['id'] for row in raw['intake']]
    for stop in range(len(ids) + 1):
        for resume in range(stop + 1):
            assert collect(raw, order=[ids[:stop], ids[resume:][::-1]]) == current
    print('传输 8、原行 7、子项 8，45 组断点交叠倒序复原。登记 3/5、完整 1/5，孤证 V 仍待核。')

    assert 'match' not in collect(raw, cutoff=7099)['documents']
    assert current['documents']['match']['body'] == {
        'total_ms': 3000, 'work_ms': 2000, 'wait_ms': 1000}
    original_evidence = current['documents']['bulletin']['e65']
    assert set(original_evidence) < set(current['documents']['translation']['e65'])
    for missing in ('text', 'language'):
        damaged = deepcopy(raw)
        del damaged['documents']['bulletin'][missing]
        assert set(collect(damaged)['documents']) == {'match', 'correction'}
    assert set(collect(raw, withdrawn={'bulletin'})['documents']) == {'match', 'correction'}
    assert 'bulletin' in collect(raw, withdrawn={'translation'})['documents']
    changed = deepcopy(raw)
    changed['documents']['bulletin']['text'] = 'U duration is 3 s in standard only.'
    updated = collect(changed)
    assert 'translation' not in updated['documents']
    assert not D['current'](D['submission'](current, 1, None), updated)

    u, route = 'G1.U.duration', 'G1.outer'
    base = propose(current)
    limited = deepcopy(raw)
    for name in ('beta', 'M.R'):
        limited['grants'][name]['purposes'] = ['wiki']
    wiki = propose(collect(limited))
    assert wiki[u]['purposes'] == wiki[route]['purposes'] == ['wiki']
    limited['purpose'] = 'analysis'
    analysis = collect(limited)
    fresh = propose(analysis)
    assert fresh[u]['roots'] == ['alpha'] and fresh[u]['value'] == 2000
    assert fresh[route]['distance'] == 84 and fresh[route]['value'] is None
    assert not D['verify'](base[route], analysis) and not D['verify'](base[u], analysis)
    print('7099 无 O9，7100 可核。公告缺文、缺语种或撤权均阻断转译。分析无 M.R 只得距离。')


def reject_mismatch(C, D):
    raw = C['sample']()
    c = C['derive'](raw)
    base = D['propose'](c)
    for fault in ('distance', 'rights', 'field'):
        bad = deepcopy(c)
        if fault == 'distance':
            bad['routes']['M']['G1.outer']['distance'] = 1
        elif fault == 'rights':
            atom = next(r for r in bad['fields'] if r['id'] == '1.1')
            atom['deps'] = [k for k in atom['deps'] if bad['links66'][k]['role'] != 'rights']
        else:
            bad['fields'] = [r for r in bad['fields'] if r['id'] != '4.2']
        for resaved in (False, True):
            if resaved:
                # 不一致的内容又被保存一次，仍须回到独立的定位与账项。
                body = {k: v for k, v in bad.items() if k != 'digest'}
                bad['digest'] = digest(json.dumps(body, ensure_ascii=False, sort_keys=True,
                                                  separators=(',', ':')))
            try:
                D['propose'](bad)
            except ValueError:
                continue
            raise AssertionError((fault, resaved))
    bad = deepcopy(base['G1.U.duration'])
    bad['value'] = 2
    assert not D['verify'](bad, c)
    expired = deepcopy(raw)
    expired['grants']['alpha']['revoked_at'] = raw['clock']
    replacement = C['derive'](expired)
    new = D['propose'](replacement)['G1.U.duration']
    assert new['roots'] == ['beta'] and D['verify'](new, replacement)
    assert not D['verify'](base['G1.U.duration'], replacement)
    print('错距、缺权限边、漏冲突方各两次均被拒。错单位值及撤源前旧稿亦拒。')


def check_handoff(C, D):
    raw = C['sample']()
    c = C['derive'](raw)
    e1 = D['submission'](c, 1, None)
    e2 = D['stop'](2, D['digest'](e1))
    d1 = D['judgment'](e1, 1, 'limit')
    restricted = deepcopy(raw)
    restricted['grants']['match']['operations'] = ['read', 'derive']
    case = C['derive'](restricted)
    assert D['inspect_case'](case)['state'] == 'consistent'
    assert not D['current'](e1, case)
    try:
        D['submission'](case, 1, None)
    except ValueError as error:
        assert str(error) == 'scope'
    else:
        raise AssertionError('teach')
    submit, decide, read = D['receive'], D['resolve'], D['projection']
    assert D['inspect_case'](C['derive'](raw, cutoff=7099))['state'] == 'unverified'
    changed = deepcopy(raw)
    changed['documents']['match']['queued_ms'] = 4500
    new_case = C['derive'](changed)
    assert D['inspect_case'](new_case)['wait'] == 500
    assert D['propose'](new_case) == D['propose'](c)
    assert not D['current'](e1, new_case)
    changed['documents']['match']['started_ms'] = 4500
    assert D['inspect_case'](C['derive'](changed))['state'] == 'conflict'

    log = D['stream']()
    assert submit(log, e1, c) == submit(log, e1, c) == 'received'
    assert read(log, c) is None
    assert submit(log, dict(e1, path='/other'), c) == 'isolate'
    assert decide(log, d1, c, d1) == 'limited'
    assert decide(log, d1, c, d1) == 'duplicate'
    assert read(log, c) == {'ref': '44/terms@1', 'origin': e1['ref'],
                            'scope': ['G1', 'standard', 'wiki', 'teach'], 'path': '/value'}
    approved = {'log': log, 'edition': 'Q1', 'purpose': 'wiki'}
    quiz = D['drill']()
    book, lesson = quiz['coverage'], quiz['lesson']
    counts, parts, weak = D['coverage'](book, approved, c)
    assert counts == {'basic': [1, 1], 'joint': [0, 1], 'empty': [0, 0], 'pending': None}
    assert parts == {'q1': [1, 1], 'q2': [1, 2]} and weak == ['joint']
    assert D['coverage'](dict(book, addresses=book['addresses'] * 2), approved, c)[0] == counts
    assert D['coverage'](dict(book, edition='Q2'), approved, c)[0]['basic'] == [0, 1]
    renamed = D['coverage'](dict(book, edition='Q2'), dict(approved, edition='Q2'), c)
    assert renamed[0]['basic'] == [0, 1]
    view = D['lesson_view'](lesson, approved, c)
    assert view['examples'] == ['O9/tasks/4'] and view['comments'] == [('B', '可再核实等待成本')]
    lesson['reviews'][0]['opinion'] = '独立改动'
    lesson['confidence']['percent'] = 0
    assert D['lesson_view'](lesson, approved, c) == view
    fresh = C['derive'](raw, withdrawn={'alpha'})
    assert read(log, fresh) is None  # 撤权即时生效，不等停用通知。
    assert D['lesson_view'](lesson, approved, fresh) is None
    assert D['coverage'](book, approved, fresh)[0]['basic'] == [0, 1]
    assert submit(log, e2, fresh) == 'stopped'
    assert decide(log, d1, fresh, d1) == 'blocked'
    e3 = D['submission'](fresh, 3, D['digest'](e2))
    assert e3['ref'] != e1['ref'] and set(e3['support']) < set(e1['support'])
    assert submit(log, e3, fresh) == 'received'
    assert decide(log, d1, fresh, d1) == 'stale' and read(log, fresh) is None
    d3 = D['judgment'](e3, 1, 'limit')
    assert decide(log, d3, fresh, d3) == 'limited'
    assert read(log, fresh)['origin'] == e3['ref']
    revoke = D['judgment'](e3, 2, 'withdraw')
    assert decide(log, revoke, fresh, revoke) == 'blocked'
    assert read(log, fresh) is None

    log = D['stream']()
    assert submit(log, e2, fresh) == 'gap'
    assert submit(log, e1, fresh) == 'blocked'
    assert submit(log, e2, fresh) == 'stopped'
    assert read(log, fresh) is None
    print('12→11：收件无展示，限域后可见。撤权先拒，另发后旧决定过期，回撤及乱序均封锁。')

    # 用所有补全情形的共同真值核量词，未穷尽时允许额外出现一次未知观测。
    count = 0
    for n in range(4):
        for seq in product((True, False, None), repeat=n):
            for complete, kind in product((True, False), ('all', 'exists')):
                result = D['quantified'](list(seq), kind, complete)
                alternatives = set()
                if seq:
                    observed = [v for v in seq if v is not None]
                    unknown = n - len(observed) + int(not complete)
                    for fill in product((True, False), repeat=unknown):
                        outcomes = observed + list(fill)
                        alternatives.add(all(outcomes) if kind == 'all' else any(outcomes))
                assert result is (next(iter(alternatives)) if len(alternatives) == 1 else None)
                count += 1
    assert count == 160
    print('全称与存在：空到三项、完整和不完整共 160 组，按可能补全独立求交。')


def verify_editor(D):
    task = json.loads((HERE / '12D.json').read_text(encoding='utf-8'))
    s, t = task['choices']
    assert D['intersection'](s, t) == {
        'G1': {'proof': ['s.1'], 'state': 'separate'},
        'G2': {'proof': ['s.2', 't.2'], 'state': 'conflict'},
        'G3': {'proof': ['t.3'], 'state': 'separate'}}
    assert D['intersection'](s, dict(t, quantifier='exists')) is None
    assert D['intersection'](s, dict(t, builds=['G2', 'G2'])) is None

    material = task['ambiguous']
    sent = D['packet'](material, 4999, 2)
    assert set(sent) == {'anchor', 'task', 'original', 'unit', 'build', 'language', 'span'}
    assert sent['original'] == material['row']['original']
    assert D['filter_reply'](sent, task['reply']) == 'proposal_only'
    for hidden in ('private', 'unseen'):
        assert material['row'][hidden] not in str(sent)
    bad = deepcopy(task['reply'])
    bad['clauses'][0]['span'][1] -= 1
    assert D['filter_reply'](sent, bad) == 'quarantine'
    assert D['filter_reply'](sent, dict(task['reply'], approve=True)) == 'quarantine'
    for now, generation in ((5000, 2), (4999, 3)):
        try:
            D['packet'](material, now, generation)
        except ValueError:
            continue
        raise AssertionError('delegation')

    panel = task['panel']
    assert D['select'](panel) == 'small'
    assert D['select'](panel, high=True, disputed=True) == 'large'
    assert D['select'](panel, cap=6) == 'human'
    assert D['price'](100, 25, 40, 20) == 75 * 2 + 25 + 40 * 4
    budget = task['budget']
    money = D['balance'](budget)
    assert money['trace'] == [['r1', 0, 8], ['f1', 3, 0], ['r2', 3, 6],
                              ['f2', 8, 0], ['j1', 7, 0]]
    assert (money['net'], money['per_thousand'], money['per_rule']) == (7, 1750, 3.5)
    pending = dict(budget, postings=budget['postings'][:1])
    assert D['balance'](pending)['per_rule'] is None
    assert D['balance'](dict(budget, roots=[]))['per_thousand'] is None
    over = D['balance'](dict(budget, postings=[
        ['a', 'reserve', 'trial', 5], ['b', 'settle', 'a', 13]]))
    assert over['net'] == 13 and over['per_rule'] is None
    assert over['exceptions'] == [['b', 'over_reserve'], ['b', 'over_cap']]
    for case, extra in [(pending, ['r2', 'reserve', 'b', 6]),
                        (budget, ['f2', 'settle', 'r2', 4]),
                        (budget, ['j2', 'refund', 'f2', 5])]:
        try:
            D['balance'](dict(case, postings=case['postings'] + [extra]))
        except ValueError:
            continue
        raise AssertionError(('billing', extra))
    print('G2 单格冲突。最小片段、引文、授权截止、路由和账例，净额 7，千根 1750，每项 3.5。')


def catalogue(C):
    """只有目录内的合法字段能证明该对象有登记；组合项均须齐备。"""
    tested = 0
    for power, timer, extra in product(('', 'V:power:6:hp', 'V:power:6:s'),
                                       ('', 'V:duration:2:s', 'U:duration:2:s'),
                                       ('', 'U:power:7:hp', 'W:power:9:hp')):
        raw = C['sample']()
        raw['intake'][6]['payload'] = '|'.join(v for v in (power, timer, extra) if v)
        q = C['derive'](raw)['quality']
        v_power, v_time = power.endswith(':hp'), timer.startswith('V')
        records = int(timer.startswith('U')) + int(v_power or v_time)
        complete = int(timer.startswith('U')) + int(v_power and v_time)
        assert q['builds']['G2'] == dict(expected=2, registered=records,
                                          complete=complete, conflicts=0), (raw['intake'][6], q)
        assert q['outside'] == (['G2.' + extra[0] + '.power'] if extra else [])
        tested += 1
    print('独立目录：', tested, '种目录内外、错量纲及缺项组合，目录外不增登记。')


def check_windows(C, D):
    """独立交叉可知、查询截止和编辑单，不用后证替换原问题。"""
    raw = C['sample']()
    editor = D['drill']()['editor']
    fixed = C['derive'](raw)
    event = D['submission'](fixed, 1, None)
    assert editor['cutoff_ms'] == 7100 and editor['baseline'] == 'd0'
    for known, end in product((7099, 7100, 7101), repeat=2):
        doc = deepcopy(raw)
        doc['documents']['match']['known_ms'] = known
        bundle = C['derive'](doc, cutoff=end)
        assert bundle['cutoff'] == end
        if known <= end:
            proof = bundle['documents']['match']
            for dep in proof['deps']:
                assert bundle['links66'][dep]['window'] == [0, end + 1]
            for key in proof['e65']:
                assert bundle['links65'][key]['known_ms'] == known
        else:
            assert 'match' not in bundle['documents']
        state = D['correction'](bundle, editor, 'Lee', 'd0')
        if known > end or end != 7100:
            assert state == 'pending', (known, end, state)
            assert not D['current'](event, bundle)
        else:
            assert state == 'clarify_only', (known, end, state)
    for start in (4000, 5000, 5001):
        doc = deepcopy(raw)
        doc['documents']['match'].update(where='O9/sideA/row5', started_ms=start)
        source = C['derive'](doc)
        assert D['inspect_case'](source)['state'] == 'unverified'
        assert D['correction'](source, editor, 'Lee', 'd0') == 'pending'
        assert not D['current'](event, source)
        try:
            D['submission'](source, 1, None)
        except ValueError:
            continue
        raise AssertionError('row5')
    for name in ('alpha', 'beta', 'match', 'correction'):
        reduced = C['derive'](raw, {name})
        assert D['correction'](reduced, editor, 'Lee', 'd0') == 'unavailable'
        if name in ('alpha', 'beta'):
            fresh = D['renew'](reduced)
            assert fresh['baseline'] == D['propose'](reduced)['G1.U.duration']['ref19']
            assert D['correction'](reduced, fresh, 'Lee', fresh['baseline']) == 'clarify_only'
    print('九个可知/截止组合、三次异行、四个撤权原单及两次独立新单核验。')


def check_missed(C, D, E):
    """命中、合法空查和未查。空查不能传出行证，也不能丢了受托的扫描记录。"""
    def stamp(value):
        return digest(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',',':')))

    negative = set()
    for purpose in ('wiki','analysis'):
        raw = C['sample']()
        raw['purpose'] = purpose
        original = C['derive'](raw)
        granted = D['propose'](original)
        visible = []
        for known in (7101,7102,7100):
            raw['documents']['match']['known_ms'] = known
            for cutoff in (7099,7100):
                source = C['derive'](raw, cutoff=cutoff)
                C['verify'](raw, source, cutoff=cutoff)
                assert C['validate'](source)
                reads = {k:e for k,e in source['links66'].items() if e['consumer'] == 'match'}
                assert {r['input'] for r in reads.values() if r['role'] == 'rights'} == {'actor','match'}
                assert len(reads) == 3 and all(e['window'] == [0,cutoff+1] for e in reads.values())
                if known <= cutoff:
                    assert source == original
                    continue
                event, = [e for e in reads.values() if e['role']=='negative']
                assert event['port'] == 'C1' and event['hits'] == 0 and event['selected_at'] == 30
                assert event['selector'] == dict(match_id='O9',build='G1',track='tasks',view='A',generation=2)
                scanned = source['records19'][event['input']]
                assert scanned['source_hash'] == stamp(raw['documents']['match'])
                row = {k:v for k,v in event.items() if k!='fingerprint'}
                assert event['fingerprint'] == stamp([row,scanned,purpose,source['version']])
                negative.add(event['fingerprint'])
                assert all(x['source'] != event['input'] for x in source['links65'].values())
                assert 'match' not in source['documents']
                assert D['propose'](source) == granted
                # 只有 wiki 用途可以受理本次勘误。分析仍按自己的用途发布独立字段。
                assert D['inspect_case'](source)['state'] == (
                    'unverified' if purpose == 'wiki' else 'unavailable')
                candidates = E['publish'](source, granted, purpose=purpose, evaluated=purpose=='analysis')
                assert candidates['items']
                for item in candidates['items'].values():
                    assert not reads.keys() & item['details']['links66'].keys()
                visible.append(candidates['items'])
        assert all(output == visible[0] for output in visible)
        denied = C['derive'](raw, withdrawn={'match'})
        assert not any(e['consumer']=='match' for e in denied['links66'].values())
        assert not any(e['origin']=='match' for e in denied['records19'].values())
    assert len(negative) == 10
    print('O9 两用途 10 种空查凭据，2 次按原窗补证，2 次未获权未扫，独立投影不带隐藏证据。')


def check_late_quality(C, D):
    """空查只证明在该快照和截止下没有可交的观察。越过时窗后才查实启。"""
    editor = D['drill']()['editor']
    for start in (3999,4999,5000,5001,7001,None):
        raw = C['sample']()
        doc = raw['documents']['match']
        doc['known_ms'] = 7501
        if start is None:
            del doc['started_ms']
        else:
            doc['started_ms'] = start
        scans, sources = set(), set()
        for t in (6999,7000,7100,7500,7501):
            c = C['derive'](raw,cutoff=t)
            C['verify'](raw,c,cutoff=t)
            assert C['validate'](c)
            reads = [e for e in c['links66'].values() if e['consumer'] == 'match']
            assert D['correction'](c,editor,'Lee','d0') == 'pending'
            if t < 7501:
                assert 'match' not in c['documents'] and len(reads) == 3
                edge, = [e for e in reads if e['role'] == 'negative']
                assert edge['hits'] == 0 and edge['window'] == [0,t+1]
                assert all(v['source'] != edge['input'] for v in c['links65'].values())
                scans.add(edge['fingerprint'])
                sources.add(edge['input'])
                continue
            assert len(scans) == 4 and len(sources) == 1
            gap = c['gaps'].get('match')
            if start in (3999,7001):
                assert gap == 'bad_start' and 'match' not in c['documents'] and not reads
                continue
            assert gap == ('missing_start' if start is None else None)
            obs = c['documents']['match']
            assert obs['body']['work_ms'] == (7000-start if start is not None else None)
            assert {c['links65'][ref]['source'] for ref in obs['e65']} == sources
        denied = C['derive'](raw,withdrawn={'match'})
        assert not any(e['consumer']=='match' for e in denied['links66'].values())
        assert D['correction'](denied,editor,'Lee','d0') == 'unavailable'
    print('O9 晚知六题，24 次空查，见证后 2 次坏实启、1 次缺实启、3 次有值。另撤权六次未扫。')


def check_editor_hold(C, D, E, F):
    """独立书证或观测触发人工登记，旧投影、待发件及知识提议均按当前禁线核。"""
    editor = D['drill']()['editor']
    key = 'G1.U.duration'
    clean = C['sample']()
    initial = C['derive'](clean)
    event = D['submission'](initial,1,None)
    limit = D['judgment'](event,1,'limit')
    terms = D['stream']()
    assert D['receive'](terms,event,initial) == 'received'
    assert D['resolve'](terms,limit,initial,limit) == 'limited'
    assert D['projection'](terms,initial)['origin'] == event['ref']
    cases = dict(late='pending',row='pending',missing='restrict',bad_future='pending',
                 missing_text='restrict',denied_text='unavailable')
    for kind, expected in cases.items():
        r = deepcopy(clean)
        note, obs = r['documents']['bulletin'],r['documents']['match']
        if kind in ('missing_text','denied_text'):
            obs['started_ms'] = 4999
            if kind == 'missing_text':
                note['text'] = ''
            else:
                r['grants']['bulletin']['revoked_at'] = 30
            evidence = ('conflict','unverified')
        else:
            note['text'] = 'U duration is 3 s in standard only.'
            if kind == 'late':
                obs['known_ms'] = 7101
            elif kind == 'row':
                obs['where'] = 'O9/sideA/row5'
            elif kind == 'missing':
                del obs['started_ms']
            else:
                obs.update(known_ms=7101,started_ms=7001)
            evidence = ('unverified','conflict')
        source = C['derive'](r)
        C['verify'](r,source)
        audit = D['inspect_case'](source)
        assert (audit['state'],audit['statement']) == evidence
        assert D['correction'](source,editor,'Lee','d0') == expected
        assert not D['current'](event,source)
        # 只模拟值守者已确认同格冲突、给两个用途登记禁线。课堂函数不负责写共享状态。
        assert 'conflict' in evidence
        r['holds'][key] = 'N26-review'
        for purpose in ('wiki','analysis'):
            analysis = purpose == 'analysis'
            before = C['derive'](dict(clean,purpose=purpose))
            old = D['propose'](before)
            old_view = E['publish'](before,old,epoch=7,purpose=purpose,evaluated=analysis)
            former = F['published'](old_view,key,epoch=7,purpose=purpose)['item']
            staged = E['freeze'](before,old,purpose)[key]
            assert E['order'](staged,7,analysis) == former['receipt']
            held = C['derive'](dict(r,purpose=purpose))
            try:
                E['freeze'](held,old,purpose)
            except ValueError as ex:
                assert 'current candidate' in str(ex)
            else:
                raise AssertionError((kind,purpose,'prior accepted'))
            proposed = D['propose'](held)
            assert proposed[key]['status'] == 'unverified'
            current = E['publish'](held,proposed,epoch=8,purpose=purpose,evaluated=analysis)
            assert key not in current['items']
            for epoch in (7,8):
                assert F['published'](current,key,epoch=epoch,purpose=purpose) == {'status':'unavailable'}
            for name in ('G1.outer','G2.V.duration'):
                assert F['published'](current,name,epoch=8,purpose=purpose)['status'] == 'ok'
            if not analysis:
                log = deepcopy(terms)
                assert D['projection'](log,held) is None
                stop = D['stop'](2,D['digest'](event))
                assert D['receive'](log,stop,held) == 'stopped'
                assert D['resolve'](log,limit,held,limit) == 'blocked'
            # 独立复核后的合法原件回到初始事实。新选取、重新审批和另发分别验。
            repaired = deepcopy(clean)
            repaired.update(purpose=purpose,clock=32)
            for doc in ('bulletin','translation','match'):
                repaired['grants'][doc].update(generation=8,valid=[31,1000])
                repaired['stamps'][doc] = dict(acquired=31,available=31)
            corrected = C['derive'](repaired)
            C['verify'](repaired,corrected)
            fresh = D['propose'](corrected)
            if not analysis:
                new_case = D['renew'](corrected)
                assert D['correction'](corrected,editor,'Lee','d0') == 'unavailable'
                assert D['correction'](corrected,new_case,'Lee',new_case['baseline']) == 'clarify_only'
                assert D['projection'](log,corrected) is None
                resend = D['submission'](corrected,3,D['digest'](stop))
                assert D['receive'](log,resend,corrected) == 'received'
                assert D['projection'](log,corrected) is None
                new_limit = D['judgment'](resend,1,'limit')
                assert D['resolve'](log,new_limit,corrected,new_limit) == 'limited'
                assert D['projection'](log,corrected)['origin'] == resend['ref'] != event['ref']
            params = dict(epoch=9,purpose=purpose,evaluated=analysis)
            for stale in ({},{key:former['receipt']},{key:E['order'](staged,9,analysis)}):
                assert key not in E['publish'](corrected,fresh,decisions=stale,**params)['items']
            body = E['freeze'](corrected,fresh,purpose)[key]
            ticket = E['order'](body,9,analysis)
            view = E['publish'](corrected,fresh,decisions={key:ticket},**params)
            result = F['published'](view,key,epoch=9,purpose=purpose)['item']
            assert result['value'] == former['value'] == 2000
            assert all(result[k] != former[k] for k in ('event','ref19','decision'))
            for k in ('event','ref19'):
                assert F['published'](view,key,epoch=9,purpose=purpose,**{k:former[k]}) == {'status':'unavailable'}
    print('6 个异议组合，2 个用途。登记相交格后，原投影停、待发稿拒、旧票拒。重审另发并核 11。')


def rejected(action, *args, **kwargs):
    try:
        action(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError((action.__name__, kwargs))


def check_ticket_time(C, D):
    """先手算受理权。O9、公告、异议文字即使无正文也属本单必查。"""
    editor = D['drill']()['editor']
    kinds = ('match', 'bulletin', 'correction')
    ends = [('revoked_at', 31), ('valid', [10,31]), ('retain_until', 31)]
    total = 0
    for source, (attr, end), absent in product(kinds, ends, (False, True)):
        raw = C['sample']()
        if absent:
            del raw['documents'][source]
        elif source == 'match':
            raw['documents'][source]['known_ms'] = 7101
        else:
            raw['documents'][source]['text'] = ''
        raw['grants'][source][attr] = end
        old = C['derive'](raw, ['alpha'])
        C['verify'](raw, old, ['alpha'])
        assert source not in old['documents'] and source in old['grants']
        assert not any(old['records19'][e['source']]['origin'] == source for e in old['links65'].values())
        new = D['renew'](old, use_at=30)
        expected = {'actor','beta',*kinds}
        if source != 'bulletin':
            expected.add('translation')
        assert set(new['grants']) == expected
        assert D['correction'](old, new, 'Lee', new['baseline'], use_at=30) == 'pending'
        assert D['correction'](old, editor, 'Lee', 'd0', use_at=30) == 'unavailable'
        rejected(D['submission'], old, 1, None, use_at=30)
        for t in (29,31,32):
            rejected(D['renew'], old, use_at=t)
            assert D['correction'](old, new, 'Lee', new['baseline'], use_at=t) == 'unavailable'
            if t >= 31:
                changed = dict(raw, clock=t)
                rebuilt = C['derive'](changed, ['alpha'])
                C['verify'](changed, rebuilt, ['alpha'])
                assert source not in rebuilt['grants']
                rejected(D['renew'], rebuilt, use_at=t)
                audit = D['inspect_case'](old, use_at=t)
                assert source not in audit['origins']
                assert not any(old['links66'][d]['consumer'] == source for d in audit['deps'])
        total += 1
    # 换快照、换缺项、补回实际原件。新单内部定位变化，原 U 及核准时窗独立。
    tickets = []
    for mode in ('late', 'later', 'missing', 'rejected', 'repaired'):
        r = C['sample']()
        if mode in ('late','later'):
            r['documents']['match']['known_ms'] = 7101 if mode == 'late' else 7102
        elif mode == 'missing':
            del r['documents']['match']
        elif mode == 'rejected':
            r['documents']['match']['started_ms'] = 7001
        batch = C['derive'](r)
        C['verify'](r, batch)
        ticket = D['renew'](batch)
        expected = 'clarify_only' if mode == 'repaired' else 'pending'
        assert D['correction'](batch,editor,'Lee','d0') == expected
        assert D['correction'](batch,ticket,'Lee',ticket['baseline']) == expected
        assert all(D['correction'](batch,prev,'Lee',prev['baseline']) == 'stale' for prev in tickets)
        tickets.append(ticket)
        if mode in ('late','later'):
            audit = D['inspect_case'](batch)
            ids = {k for k,e in batch['links66'].items() if e['consumer']=='match'}
            assert len(ids) == 3 and ids <= set(audit['deps'])
            assert all(audit[k] is None for k in ['origin','total','wait'])
            for cutoff in (7099,7101):
                changed = C['derive'](r, cutoff=cutoff)
                rejected(D['renew'], changed)
                assert D['correction'](changed,ticket,'Lee',ticket['baseline']) == 'stale'
                assert D['correction'](changed,editor,'Lee','d0') == 'pending'
    assert len({e['ticket'] for e in tickets}) == 5 and len({e['baseline'] for e in tickets}) == 1
    print('三种右端，三项必查附件，两种缺证形式，共', total, '题。另核五次换证及两种错窗。')


def check_use_chains(C, D, E, F):
    """同批不同用途与实际依赖。过期只停依赖此件的内审、知识或独立投影。"""
    key = 'G1.U.duration'
    editor = D['drill']()['editor']
    expire = 34
    valid, expired = 0, 0
    for field in ('actor','alpha','beta','match','bulletin','correction','translation','unused','gamma'):
        source = 'translation' if field == 'unused' else field
        raw = C['sample']()
        if field == 'unused':
            raw['documents']['translation']['text'] = ''
        raw['grants'][source]['retain_until'] = expire
        batch = C['derive'](raw)
        C['verify'](raw,batch)
        new = D['renew'](batch, use_at=33)
        case_ok = field in ('unused','gamma')
        assert (source not in new['grants']) == case_ok
        assert D['correction'](batch,new,'Lee',new['baseline'],use_at=33) == 'clarify_only'
        if field == 'unused':
            assert D['correction'](batch,editor,'Lee','d0',use_at=33) == 'pending'
        first = D['submission'](batch,1,None,use_at=33)
        assert first['ticket'] == new['ticket'] and first['generations'] == new['grants']
        limit = D['judgment'](first,1,'limit')
        log = D['stream']()
        assert D['receive'](log,first,batch,use_at=33) == 'received'
        pending = deepcopy(log)
        assert D['resolve'](log,limit,batch,limit,use_at=33) == 'limited'
        assert D['projection'](log,batch,use_at=33)['origin'] == first['ref']
        assert D['correction'](batch,editor,'Lee','d0',use_at=expire) == (
            'clarify_only' if field=='gamma' else 'unavailable')
        assert D['correction'](batch,new,'Lee',new['baseline'],use_at=expire) == (
            'clarify_only' if case_ok else 'unavailable')
        if case_ok:
            assert D['renew'](batch,use_at=expire) == new
            assert D['submission'](batch,1,None,use_at=expire) == first
            valid += 1
        else:
            rejected(D['renew'], batch, use_at=expire)
            rejected(D['submission'], batch,1,None,use_at=expire)
            expired += 1
        assert D['current'](first,batch,use_at=expire) == case_ok
        assert D['receive'](D['stream'](),first,batch,use_at=expire) == (
            'received' if case_ok else 'blocked')
        assert D['resolve'](pending,limit,batch,limit,use_at=expire) == (
            'limited' if case_ok else 'blocked')
        approval = dict(edition='Q1',purpose='wiki',log=log)
        assert bool(D['lesson_view'](D['drill']()['lesson'],deepcopy(approval),batch,use_at=expire)) == case_ok
        count = D['coverage'](D['drill']()['coverage'],deepcopy(approval),batch,use_at=expire)[0]
        assert count['basic'] == [int(case_ok),1]
        assert bool(D['projection'](log,batch,use_at=expire)) == case_ok
        stop = D['stop'](2,D['digest'](first))
        assert D['receive'](log,stop,batch,use_at=expire) == 'stopped'
        assert D['resolve'](log,limit,batch,limit,use_at=expire) == 'blocked'
        assert D['projection'](log,batch,use_at=expire) is None
        # 资料独立于异议附件。analysis 必须走适用的评测，不能转给 wiki 受理。
        for purpose in ('wiki','analysis'):
            r = dict(raw,purpose=purpose)
            c = C['derive'](r)
            C['verify'](r,c)
            if purpose == 'analysis':
                rejected(D['renew'],c,use_at=33)
                rejected(D['submission'],c,1,None,use_at=33)
            claims = D['propose'](c)
            args = dict(purpose=purpose,evaluated=purpose=='analysis')
            old = E['publish'](c,claims,use_at=33,**args)
            after = E['publish'](c,claims,use_at=expire,**args)
            for k,rights in [(key,{'actor','alpha','beta'}),('G1.outer',{'actor','M','M.R','M.G1.outer'})]:
                item = F['published'](old,k,purpose=purpose,use_at=33)['item']
                assert set(item['rights']) == rights == set(item['details']['grants'])
                assert (k in after['items']) == (source not in rights)
                for view in (old, after):
                    out = F['published'](view,k,purpose=purpose,use_at=expire)
                    assert out['status'] == ('unavailable' if source in rights else 'ok')
    print('旧批送审、接收、裁决、投影与停用。到期停', expired, '组，独立保留', valid,
          '组。另验两用途当刻发布及原批再读。')


def check_regained(C, D):
    """不能先重签再认旧取得。合法重取后，旧件与本次票据仍应分离。"""
    editor = D['drill']()['editor']
    for name in ('bulletin','match','correction','translation'):
        raw = C['sample']()
        raw['grants'][name]['revoked_at'] = 31
        original = C['derive'](raw)
        issued = D['renew'](original)
        event = D['submission'](original,1,None)
        rejected(D['renew'],original,use_at=31)
        assert not D['current'](event,original,use_at=31)
        # 同刻重建，只有译文为可选。另开不用译文的单，不可据此重用原单。
        lost = C['derive'](dict(raw,clock=31))
        if name == 'translation':
            alternate = D['renew'](lost)
            assert name not in alternate['grants'] and alternate['ticket'] != issued['ticket']
            assert D['correction'](lost,alternate,'Lee',alternate['baseline']) == 'clarify_only'
        else:
            rejected(D['renew'],lost)
        raw['clock'] = 33
        raw['grants'][name].update(valid=[32,1000],generation=8,revoked_at=None)
        unproven = C['derive'](raw)
        assert name not in unproven['grants']
        if name != 'translation':
            rejected(D['renew'],unproven)
        raw['stamps'][name] = dict(acquired=32,available=33)
        if name == 'bulletin':
            assert 'translation' not in C['derive'](raw)['grants']
            raw['stamps']['translation'] = dict(acquired=32,available=33)
        fresh = C['derive'](raw)
        C['verify'](raw,fresh)
        assert not D['current'](event,fresh)
        assert D['correction'](fresh,editor,'Lee','d0') == 'unavailable'
        assert D['correction'](fresh,issued,'Lee',issued['baseline']) == 'unavailable'
        new = D['renew'](fresh)
        assert new['grants'][name] == 8 and new['ticket'] != issued['ticket']
        assert D['correction'](fresh,new,'Lee',new['baseline']) == 'clarify_only'
        assert D['submission'](fresh,1,None)['ticket'] == new['ticket']
    # 一边到期另一边仍可独立确证。已停的格不能因补件权撤销自动释放。
    for source in ('bulletin','match','correction'):
        r = C['sample']()
        r['documents']['match']['started_ms'] = 4999
        r['documents']['bulletin']['text'] = 'U duration is 3 s in standard only.'
        r['grants'][source]['valid'] = [10,31]
        batch = C['derive'](r)
        ticket = D['renew'](batch)
        assert D['correction'](batch,ticket,'Lee',ticket['baseline']) == 'restrict'
        audit = D['inspect_case'](batch,use_at=31)
        assert audit['state'] == ('unverified' if source=='match' else 'conflict')
        assert audit['statement'] == ('unverified' if source=='bulletin' else 'conflict')
        assert not any(batch['links66'][e]['consumer']==source for e in audit['deps'])
        assert D['correction'](batch,ticket,'Lee',ticket['baseline'],use_at=31) == 'unavailable'
        rejected(D['renew'],batch,use_at=31)
        r['holds']['G1.U.duration'] = 'N26-review'
        assert D['propose'](C['derive'](dict(r,clock=31)))['G1.U.duration']['status'] == 'unverified'
    print('四种重授及三种双冲突单撤。重授不补旧取得，合法重取后重签，独立冲突仍可查。')


def check_reordering(C, D):
    """先收到 11 的撤回，也要拦住同一版本迟到的限域决定。"""
    raw = C['sample']()
    c, fresh = C['derive'](raw), C['derive'](raw, {'alpha'})
    e1 = D['submission'](c, 1, None)
    e2 = D['stop'](2, D['digest'](e1))
    e3 = D['submission'](fresh, 3, D['digest'](e2))
    for event, batch in ((e1, c), (e3, fresh)):
        yes = D['judgment'](event, 1, 'limit')
        no = D['judgment'](event, 2, 'withdraw')
        for order in permutations(('send', 'limit', 'withdraw')):
            log = D['stream']()
            if event == e3:
                assert D['receive'](log, e1, c) == 'received'
                assert D['receive'](log, e2, fresh) == 'stopped'
            revoked = False
            for op in (*order, 'send', 'limit', 'withdraw', 'limit'):
                if op == 'send':
                    D['receive'](log, event, batch)
                else:
                    answer = yes if op == 'limit' else no
                    D['resolve'](log, answer, batch, answer)
                    revoked |= op == 'withdraw'
                if revoked:
                    assert D['projection'](log, batch) is None, (event['seq'], order, op)
    print('D/1 与 D/3，收件、限域、撤回全部 12 种顺序及补拉，无迟到复活。')


def check_reader(C, D):
    raw = C['sample']()
    raw['grants']['match']['valid'] = [10, 32]
    c = C['derive'](raw)
    e = D['submission'](c, 1, None)
    editor = D['drill']()['editor']
    for at in (29, 30, 31, 32):
        ok = 30 <= at < 32
        assert D['current'](e, c, use_at=at) == ok
        status = D['correction'](c, editor, 'Lee', 'd0', use_at=at)
        assert status == ('clarify_only' if ok else 'unavailable')
    log = D['stream']()
    yes = D['judgment'](e, 1, 'limit')
    assert D['receive'](log, e, c, use_at=30) == 'received'
    assert D['resolve'](log, yes, c, deepcopy(yes), use_at=31) == 'limited'
    assert D['projection'](log, c, use_at=31)['origin'] == e['ref']
    for t in (31, 32):
        approved = {'log': deepcopy(log), 'edition': 'Q1', 'purpose': 'wiki'}
        quiz = D['drill']()
        view = D['lesson_view'](quiz['lesson'], approved, c, use_at=t)
        counts = D['coverage'](quiz['coverage'], approved, c, use_at=t)[0]
        assert (view is not None) == (t == 31)
        assert counts['basic'] == [int(t == 31), 1]
    assert D['projection'](log, c, use_at=32) is None
    assert D['projection'](log, c, use_at=31) is None
    for key in ('wait_ms', 'total_ms', 'work_ms'):
        changed = deepcopy(c)
        body = changed['documents']['match']['body']
        body[key] += 100
        changed['digest'] = D['digest']({k: v for k, v in changed.items() if k != 'digest'})
        for test in (lambda: C['verify'](raw, changed), lambda: D['inspect_case'](changed)):
            try:
                test()
            except (AssertionError, ValueError):
                continue
            raise AssertionError(('O9', key))
        assert not D['current'](e, changed)
    print('O9 当次读 29～32，先限域后到期，回拨不复活。伪改正文后自算摘要，两侧均拒。')


def ferry():
    """先按原协议复核七个标签，再由独立行程依据求区间。"""
    case = ROOT / 'outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md'
    data = rows(PILOT / 'opportunities.csv')
    protocol = case.read_text(encoding='utf-8')
    assert '采用指在安全时段内经外路启动，迟发和选择其他路线记未采用' in protocol
    raw = json.loads((PILOT / 'fixture.json').read_text(encoding='utf-8'))
    rules = raw['rules']
    q, rem = divmod(raw['layouts']['G1']['outer_u'] * 1000, rules['speed_u_per_s'])
    travel = q + int(rem != 0) + rules['preparation_ms']
    assert rules['endpoint'] == 'inclusive' and travel == 42000
    labels = {'yes': '是', 'no': '否', 'unknown': '未知'}
    records = {}
    for entry in data:
        name = entry['match'] + '/' + entry['opportunity']
        assert name not in records and entry['study'] == 'R-FERRY' and entry['build'] == 'G1'
        first = int(entry['ready_rel_s']) * 1000
        assert int(entry['outer_s']) * 1000 == travel and first <= -travel
        row, = [line for line in protocol.splitlines() if line.startswith('| ' + name.replace('/', ' / ') + ' |')]
        cols = [s.strip().replace('−','-') for s in row.strip('|').split('|')]
        assert [int(s) * 1000 for s in cols[1:4]] == [first, travel, -travel - first]
        assert cols[4] == labels[entry['adopt']]
        arrival = int(cols[5]) if cols[5] != '未观测' else None
        assert entry['arrive_rel_s'] == (str(arrival) if arrival is not None else '')
        records[name] = (first, -travel, entry['adopt'], arrival)
    assert len(records) == 7 and len({x[0:5] for x in records}) == 6
    return records


def classify(data, extra, *, targets=None, protocol=True, withdrawn=(), exact=None):
    """每个窗的同一任务。先冻结原采用，再按新边界重判。缺定义、缺原标签不推及时性。"""
    assert type(extra) is int and extra >= 0
    changed = set(data) if targets is None else set(targets)
    exact = exact or {}
    frozen, revised = {}, {}
    for key, (start, stop, known, _) in data.items():
        limit = stop - extra if key in changed else stop
        if start > limit:
            continue
        observed = known if protocol and key not in withdrawn else 'unknown'
        frozen[key] = observed
        if key in exact:
            t = exact[key]
            assert observed == 'yes' and start <= t <= stop
            revised[key] = 'yes' if t <= limit else 'no'
        elif observed == 'yes':
            # 许可范围内起点、终点分别代入。结论不唯一时不可给出点值。
            possibilities = {t <= limit for t in (start, stop)}
            revised[key] = 'yes' if possibilities == {True} else 'unknown'
        else:
            revised[key] = observed
    return frozen, revised


def summarize(labels):
    groups = defaultdict(set)
    for key, status in labels.items():
        groups[key.split('/')[0]].add(status)
    games = {k: 'yes' if 'yes' in a else 'no' if a == {'no'} else 'unknown'
             for k, a in groups.items()}

    def pick(d, values):
        return sorted(k for k, v in d.items() if v in values)

    yes, known = {'yes'}, {'yes','no'}
    counts = lambda d: [len(pick(d, yes)),len(pick(d, known))]
    return dict(selected=pick(labels, yes), choices=pick(labels, known),
                present=pick(games, yes), known=pick(games, known),
                unknown=pick(labels, {'unknown'}), unknown_games=pick(games, {'unknown'}),
                adopt=counts(labels), occurrence=counts(games))


def check_dispatch():
    table = ferry()
    key = 'FG-02/B'
    ready, latest, tag, arrival = table[key]
    assert (ready, latest, tag, arrival) == (-46000, -42000, 'yes', 3)
    for start, pause, possible in ((-43,4,True), (-42,3,True), (-41,2,False)):
        assert start * 1000 - latest + pause * 1000 == arrival * 1000
        assert (ready <= start * 1000 <= latest) == possible
    for start in (-43000,-42001,-42000):
        a, b = classify(table, 1, exact={key:start})
        assert a[key] == 'yes' and b[key] == ('yes' if start <= -42001 else 'no')
    assert classify(table, 1)[1][key] == 'unknown'
    assert classify(table, 1, targets={'FG-01/A'})[1][key] == 'yes'
    assert classify(table, 0, withdrawn={key})[1][key] == 'unknown'
    assert set(classify(table, 0, protocol=False)[1].values()) == {'unknown'}
    item, = [r for r in rows(HERE / 'trace.csv') if r['点编号'] == 'F85.02']
    edges = [r for r in rows(HERE / 'edges.csv') if r['功能'] == 'F85.02']
    assert len(edges) == 3 and all(r['功能侧验法'] == item['补充理由与验法'] for r in edges)
    assert all(term in item['补充理由与验法'] for term in ('FG-02/B','V1','安全时段','精确','撤','重判'))
    print('FG-02/B 满足 V1 及时启动，仍晚 3 秒。实启点未知，增 1 ms 后两种解释分判。')


def check_books(E):
    """逐列对 E 勘误表，重算独立目录、选取、七窗及按局分母。"""
    cases = {'bookA':None, 'book0':0, 'book5999':5999, 'bookB':6000, 'bookC':6001, 'book7001':7001}
    data = ferry()
    fixture = json.loads((PILOT / 'fixture.json').read_text(encoding='utf-8'))
    ready, end = (fixture['match'][key] for key in ('ready_ms','deadline_ms'))
    first = 'FG-01/A'
    assert (end, ready) == (1560000, 1512000)
    assert data[first][:2] == (ready - end, -42000)
    table = [line.strip('|').replace('−','-').split('|')
             for line in (HERE / '12E.md').read_text(encoding='utf-8').splitlines()
             if line.startswith('|book')]
    assert [r[0].split('，')[0] for r in table] == list(cases)

    def fingerprint(obj):
        return digest(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',',':')))

    def ratio(pair):
        return '/'.join(str(i) for i in pair)

    current = E['study']()
    for (name, extra), row in zip(cases.items(), table, strict=True):
        travel = -data[first][1] + (extra or 0)
        latest = end - travel
        margin = latest - ready
        yes = int(extra is not None)
        accepted = classify(data, extra or 0, targets={first})[0]
        summary = summarize(accepted)
        expected = [str(yes), str(travel), str(latest), str(margin),
                    ratio(summary['adopt']), ratio(summary['occurrence']), '是' if margin >= 0 else '否']
        assert row[1:] == expected, (name, row, expected)
        current = E['study'](extra, name, old=current)
        assert current == E['study'](extra, name)
        assert current['counter'] == ['FG-02/B']
        for k in ('adopt','occurrence','choices','selected','known','present'):
            assert current[k] == summary[k]
        assert set(data) == current['rows'].keys()
        for key, item in current['rows'].items():
            source = name if key == first else 'unchanged'
            hits = yes if key == first else 0
            selector = ['G1','standard','outer',key]
            entries = [dict(selector=selector,additional_ms=extra)] if hits else []
            members = [first] if key == first else sorted(data.keys() - {first})
            doc = dict(schema=1, origin=source, study='R-FERRY', build='G1', package='standard',
                       route='outer', window=[0,None], members=members, entries=entries,
                       complete=True, unit='ms', purpose='eligibility', authority='class-7')
            token = '' if source in ('bookA','bookB','bookC','unchanged') else '-' + fingerprint(doc)
            doc_id = 'Recording/' + source + token + '@1'
            scan = dict(input=doc_id, port='exception', source_digest=fingerprint(doc),
                        selector=selector, window=[0,None], entries=entries, complete=True)
            proof = item['dep66']
            assert all(proof[k] == v for k, v in scan.items() if k not in ('entries','complete'))
            assert proof['fingerprint'] == fingerprint(scan)
            assert proof['hits'] == hits and proof['role'] == ('原始' if hits else '负查询')
            assert current['dependencies'][key] == fingerprint(item)
            assert item['eligible'] == (key in accepted)
            left, right = data[key][:2]
            assert item['choice66']['window'] == [left, right + 1]
            assert item['choice66']['purpose'] == 'frozen'
            assert item['travel_ms'] == (travel if key == first else -right)
            assert item['margin_ms'] == -left - item['travel_ms']
        assert current['rows'][first]['latest_ms'] == latest
        for clock in (latest - 1, latest, latest + 1, 1510000):
            test = E['study'](extra, name, old=current, ready_ms=clock)
            window = test['rows'][first]
            assert window['latest_ms'] == latest and window['margin_ms'] == latest - clock
            assert window['eligible'] == (clock <= latest)
            assert test['adopt'] == [4, 5 + int(clock <= latest)]
            assert test['occurrence'] == [3, 4 + int(clock <= latest)]
    print('E 勘误六行逐列相符，核七窗 42 次读取及 24 次可动时刻。book7001 最迟 1510999 ms。')


def check_revision(D, E):
    """同一任务、同一原次动作。独算后再比对裁决、目录预览和下游三端。"""
    data = ferry()
    first, example = 'FG-01/A', 'FG-02/B'
    downstream = runpy.run_path(str(HERE / 'downstream.py'))['reslice']
    source = rows(PILOT / 'opportunities.csv')

    def compare(extra, *, all_windows=True, protocol=True, withdrawn=(), exact=None):
        targets = set(data) if all_windows else {first}
        before, after = classify(data, extra, targets=targets, protocol=protocol,
                                 withdrawn=withdrawn, exact=exact)
        a = D['ferry'](extra, targets, evidence=protocol, exact=exact,
                       withdrawn={'selection:' + w for w in withdrawn})
        b = E['rejudge'](extra, all_windows=all_windows, protocol=protocol, exact=exact,
                         withdrawn=withdrawn)
        for key, (lo, hi, _, observed) in data.items():
            x, y = a['rows'][key], b['rows'][key]
            assert x['eligible'] == y['eligible'] == (key in before)
            assert x['frozen'] == before.get(key)
            assert x['timely'] == y['timely'] == after.get(key)
            assert x['arrived_ms'] == y['arrived_rel_ms'] == (None if observed is None else 1000*observed)
            limit = hi - (extra if key in targets else 0)
            assert x['latest_ms'] == limit and x['margin_ms'] == y['margin_ms'] == limit-lo
            if key in after:
                old, new = (y['reads'][k] for k in ('frozen','revised'))
                assert old['window'] == [lo,hi+1] and new['window'] == [lo,limit+1]
                assert old['purpose'] != new['purpose'] and old['fingerprint'] != new['fingerprint']
                if key in (exact or {}):
                    assert y['reads']['supplement']['point_ms'] == exact[key]
        for d, e, labels in ((a['frozen'],b['frozen'],before), (a['timely'],b['revised'],after)):
            want = summarize(labels)
            assert all(e[k] == v for k,v in want.items())
            for unit, rate, yes, known, unknown, limits in (
                    ('windows','adopt','selected','choices','unknown','bounds'),
                    ('games','occurrence','present','known','unknown_games','game_bounds')):
                group = d[unit]
                assert group['ratio'] == want[rate]
                assert group['yes'] == want[yes] and group['unknown'] == want[unknown]
                assert set(group['no']) == set(want[known])-set(want[yes])
                low = len(want[yes])
                high = low + len(want[unknown])
                total = len(want[known]) + len(want[unknown])
                assert group['bounds'] == [low,high,total]
                assert e[limits] == ([[low,total],[high,total]] if total else None)
            exceptions = [k for k in want['selected'] if (data[k][3] or 0) > 0]
            assert d['counter'] == e['counter'] == exceptions
            if exceptions:
                assert d['universal'] is False
            if 'FG-04/A' in want['selected'] and not exceptions:
                assert d['universal'] is None
            assert d['uninterrupted_counter'] == []
        if not withdrawn:
            consumer = downstream(source,extra,targets,protocol,exact)
            if protocol:
                assert consumer['choice'] == after
                assert list(consumer['windows']) == want['adopt'] + [len(want['unknown'])]
                assert list(consumer['games']) == want['occurrence'] + [len(want['unknown_games'])]
            else:
                assert consumer is None

    edges = {0,1}
    for left, right, _, _ in data.values():
        edges.update((right-left-1,right-left,right-left+1))
    for i in sorted(edges):
        compare(i)
        compare(i, all_windows=False)
    for i in (0,1,6001,7001):
        compare(i, protocol=False)
        compare(i, withdrawn={example})
    for point in (-46000,-43000,-42001,-42000):
        compare(1, exact={example:point})
    for pair, value in (([-43000,-42001],'yes'),([-43000,-42000],'unknown'),([-42000,-42000],'no')):
        d = D['ferry'](1, exact={example:pair})
        assert d['rows'][example]['timely'] == value
    for extra in (1, 4001):
        for exact in ({example:-41000}, {example:-46001}, {example:True},
                      {'FG-05/A':-45000}, {'FG-06/A':-42000}, {'FG-07/B':-43000}):
            for f in (lambda: D['ferry'](extra,exact=exact),
                      lambda: E['rejudge'](extra,exact=exact),
                      lambda: downstream(source,extra,data,True,exact)):
                try:
                    f()
                except ValueError:
                    continue
                raise AssertionError((extra,exact,'outside original window'))
    # 原本合法的补件在重切后失格，不得借回填把旧点列入新统计。
    compare(4001, exact={example:-43000})
    assert E['rejudge'](4001,exact={example:-43000}) == E['rejudge'](4001)
    assert D['ferry'](4001,exact={example:-43000}) == D['ferry'](4001)
    print('D/E 分别重切及重判，复核下游。单窗、七窗各',len(edges),'个增时量，撤证、点、区间、冲突另测。')


def check_ferry_offer(D, E):
    """读到相同分类时仍按原范围和证据判断能否送审或复用。"""
    select, offer, current = D['ferry'], D['ferry_offer'], D['ferry_current']
    key = 'FG-02/B'
    a = select(1,exact={key:-43000})
    b = select(1,exact={key:-42001})
    c = select(1,exact={key:-42000})
    assert a['timely'] == b['timely'] and a['timely'] != c['timely']
    ticket, original = offer(a), offer(a,'frozen')
    assert ticket['effect'] == 'proposal_only' and ticket['status'] == 'counterexample'
    assert ticket['ticket'] != original['ticket']
    assert current(ticket,a) and not current(ticket,b) and not current(ticket,c)
    assert current(original,b) and current(original,c)
    read = ticket['reads'][key]
    assert read['window'] == [-46000,-41999] and read['test_window'] == [-46000,-42000]
    assert read['point_ms'] == -43000 and read['time_window'] == [-43000,-42999]
    assert not {'point_ms','start_scan'} & original['reads'][key].keys()
    assert read['start_scan']['hits'] == 1
    empty = offer(select(1))['reads'][key]['start_scan']
    assert empty['role'] == 'negative' and empty['hits'] == 0 and empty['window'] == read['window']
    for revoked in ('actor','table','rules','V1','selection:'+key,'arrival:'+key,'time:'+key):
        skip = revoked in ('V1','selection:'+key)
        altered = select(1,exact=None if skip else {key:-43000},withdrawn={revoked})
        assert not current(ticket,altered)
        if revoked == 'time:'+key:
            assert current(original,altered)
            assert offer(altered)['status'] == 'pending'
            assert 'point_ms' not in offer(altered)['reads'][key]
            denied = offer(altered)['reads'][key]['start_scan']
            assert denied['role'] == 'rights' and denied['hits'] is None
        else:
            assert not current(original,altered)
    assert not current(ticket,select(1,same=False))
    assert not current(ticket,select(1,epoch=2,exact={key:-43000}))
    assert not current(ticket,select(1,[key],exact={key:-43000}))
    tampered = deepcopy(a)
    tampered['rows'][key]['supplement'] = -42001
    assert not current(ticket,tampered)
    active = E['rejudge'](1,exact={key:-43000})
    withdrawn = E['rejudge'](1,exact={key:-43000},revoked={key})
    assert active['frozen'] == withdrawn['frozen']
    assert withdrawn['rows'][key]['timely'] == 'unknown'
    assert active['revised']['dependencies'][key] != withdrawn['revised']['dependencies'][key]
    # 已撤的历史点根本不应取值。新补件没有原选择或原协议时，先从范围拒收。
    withheld = {key:object()}
    assert E['rejudge'](1,exact=withheld,revoked={key}) == withdrawn
    assert select(1,exact=withheld,withdrawn={'time:'+key}) == select(1,withdrawn={'time:'+key})
    for f in (lambda: select(1,exact={key:-43000},withdrawn={'selection:'+key}),
              lambda: select(1,exact={key:-43000},evidence=False),
              lambda: E['rejudge'](1,exact={key:-43000},withdrawn={key}),
              lambda: E['rejudge'](1,exact={key:-43000},protocol=False)):
        try:
            f()
        except ValueError:
            continue
        raise AssertionError('unlicensed new supplement')
    print('11 校对件同值异点、异域、授权代次、撤证及原窗独立性已核。')


def check_periods(C, D, E, F):
    """两用途实收。只撤某域的许可，必须保留与该域无关的独立原件。"""
    routes = {'G1.outer': 42000, 'G2.outer': 50000, 'G1.short': 18000, 'G2.short': 18000}
    distances = {'G1.outer': 84, 'G2.outer': 100, 'G1.short': 36, 'G2.short': 36}

    def pass_on(raw):
        purpose = raw['purpose']
        c = C['derive'](raw)
        C['verify'](raw, c)
        assert C['validate'](c)
        proposals = D['propose'](c)
        bodies = E['freeze'](c, proposals, purpose)
        analysis = purpose == 'analysis'
        decisions = {k: E['order'](v, 7, analysis) for k, v in bodies.items()}
        view = E['publish'](c, proposals, purpose=purpose, evaluated=analysis, decisions=decisions)
        return c, view

    count = 0
    for purpose in ('wiki', 'analysis'):
        for source in ('M', 'M.R', 'M.G2.outer'):
            for begin, end in ((18, 31), (19, 31), (30, 31), (18, 30), (10, 20)):
                raw = C['sample']()
                raw['purpose'] = purpose
                raw['grants'][source]['valid'] = [begin, end]
                live = begin <= 18 <= 20 <= 30 < end
                c, view = pass_on(raw)
                assert (source in c['stamps']) == live
                assert any(r['origin'] == source for r in c['records19'].values()) == live
                for k in routes:
                    has_length = live or source not in ('M', 'M.' + k)
                    has_time = has_length and (source != 'M.R' or live)
                    for key, present, value in [(k + '.distance', has_length, distances[k]),
                                                (k, has_time, routes[k])]:
                        result = F['published'](view, key, purpose=purpose)
                        if not present:
                            assert result == {'status': 'unavailable'}, (purpose, source, key)
                            continue
                        assert result['status'] == 'ok' and result['item']['value'] == value
                        item = result['item']
                        assert set(item['deps']) <= c['links66'].keys()
                        assert set(item['e65']) <= c['links65'].keys()
                        assert item['details'] == C['details'](c, item['e65'], item['deps'])
                        if source in item['rights']:
                            at_end = F['published'](view, key, purpose=purpose, use_at=end)
                            assert at_end == {'status': 'unavailable'}
                assert ('delta_u' in E['project'](view)['contrast']) == (live or source == 'M.R')
                count += 1

        # 取得和可用皆为 30 时，授予起点 30 允许重新取件，但不得套用原 19 和旧票。
        raw = C['sample']()
        raw['purpose'] = purpose
        old_c, old = pass_on(raw)
        raw['grants']['M.R']['valid'] = [30, 40]
        raw['stamps']['M.R'] = {'acquired': 30, 'available': 30}
        c, current = pass_on(raw)
        for k in routes:
            x, y = old['items'][k], current['items'][k]
            assert x['ref19'] != y['ref19'] and x['event'] != y['event']
            assert x['value'] == y['value'] == routes[k]
            for anchor in y['e65']:
                proof = c['links65'][anchor]
                source = c['records19'][proof['source']]
                if source['origin'] == 'M.R':
                    assert source['acquired'] == source['available'] == proof['available_at'] == 30
                    assert anchor not in old_c['links65']
            assert F['published'](current, k, purpose=purpose, ref19=x['ref19']) == {
                'status': 'unavailable'}
        raw['stamps']['M.R']['available'] = 31
        assert not E['project'](pass_on(raw)[1])['static']
        raw = C['sample']()
        raw['purpose'] = purpose
        raw['stamps']['M'] = {'acquired': 30, 'available': 30}
        assert not pass_on(raw)[0]['routes']['M']
        for k in raw['stamps']:
            if k.startswith('M.'):
                raw['stamps'][k] = raw['stamps']['M'].copy()
        repaired = pass_on(raw)[1]
        for key, value in routes.items():
            assert F['published'](repaired, key, purpose=purpose)['item']['value'] == value
    print('C→D→E→F：两用途', count, '次许可边界，时刻 30 重取、错用旧票、晚 1 秒方可用。')


def check_ferry_boundary(D, E):
    """已能确定新窗不合格，与新耗时未能给出是两种不同结果。"""
    B = runpy.run_path(str(HERE / '12B.py'))
    reslice = runpy.run_path(str(HERE / 'downstream.py'))['reslice']
    table = rows(PILOT / 'opportunities.csv')
    original = ferry()
    top, first = 2**63-1, 'FG-01/A'
    for all_windows, extra in product((False,True), (top-42000, top-41999, top)):
        targets = list(original) if all_windows else [first]
        pending = targets if extra > top-42000 else []
        old = {k:r[2] for k,r in original.items() if k not in targets}
        expected = summarize(old)
        d = D['ferry'](extra, targets)
        e = E['rejudge'](extra, all_windows=all_windows)
        b = B['ferry'](extra, targets)
        reader = reslice(table, extra, targets)
        offer = D['ferry_offer'](d)
        assert all(z.get('unknown_eligibility',[]) == pending for z in (b,d,e,reader,offer))
        assert reader['choice'] == old and list(reader['windows']) == expected['adopt'] + [len(expected['unknown'])]
        assert e['revised']['adopt'] == d['timely']['windows']['ratio'] == expected['adopt']
        assert e['revised']['occurrence'] == d['timely']['games']['ratio'] == expected['occurrence']
        for key in targets:
            state = None if pending else False
            x,y,z = d['rows'][key],e['rows'][key],b['windows'][key]
            assert all(q['eligible'] is state and q['timely'] is None for q in (x,y,z))
            if pending:
                assert x['original'] == y['original'] == z['label'] == original[key][2]
                assert x['latest_ms'] is None and x['margin_ms'] is None and y['window'] is None
                evidence = offer['reads'][key]
                assert 'test_window' not in evidence and 'start_scan' not in evidence
                assert evidence['original'] == x['original'] and evidence['arrived_ms'] == y['arrived_rel_ms']
            else:
                assert x['latest_ms'] == -top
        if all_windows:
            assert d['timely']['counter'] == [] and offer['status'] == 'pending'
        else:
            assert d['timely']['counter'] == ['FG-02/B'] and offer['status'] == 'counterexample'
    print('七窗与首窗各试上界、上界加一及最大增量。区分失格、待核与仍然有效的原反例。')


def check_distances(C, D, E, F):
    """先验每支布局，复核实际停读，再以独立整数运算核冻结边界。"""
    top = 2**63-1
    key = 'G1.outer'
    length = key + '.distance'
    count = 0
    for family, purpose in product(('M','I'), ('wiki','analysis')):
        base = C['sample']()
        base['purpose'] = purpose
        others = [family+'.'+k for k in C['BRANCHES'][family] if k != key]
        name, rules = family+'.'+key, family+'.R'
        other = 'M' if family == 'I' else 'I'
        former = None
        for value, reason in ((0, 'wrong_value'), (False, 'wrong_type'), (None, 'null'),
                              (top+1, 'wrong_value'), ('omit', 'absent')):
            raw = deepcopy(base)
            line = raw[family]['layouts']['G1']
            if reason == 'absent':
                del line['outer_u']
            else:
                line['outer_u'] = value
            raw[family]['rules']['party'] = 3
            del raw[family]['rules']['speed_u_per_s']
            raw['grants'][name]['revoked_at'] = 31
            c = C['derive'](raw, withdrawn=others)
            assert not c['routes'][family]
            assert not any(obj['origin'] == rules for obj in c['records19'].values())
            assert D['propose'](c, other)[key]['value'] == 42000
            proposals = D['propose'](c, family)
            assert key not in proposals and not {key,length} & E['freeze'](c,proposals,purpose).keys()
            problem = D['route_issue'](c, family, key, use_at=30)
            assert problem['stage'] == 'distance' and problem['reason'] == reason
            assert problem['scope'] == [family,key,purpose]
            assert problem['target'] == problem['locator'] == '/layouts/G1/outer_u'
            conflict = reason not in ('absent','null')
            assert problem['status'] == ('conflict' if conflict else 'unverified')
            assert problem['actions'] == (['N26'] if conflict else ['supplement'])
            assert len(problem['e65']) == int(reason != 'absent')
            actual = [c['links66'][k] for k in problem['deps']]
            assert {a['consumer'] for a in actual} == {name}
            assert {a['input'] for a in actual if a['role']=='rights'} == {'actor', family, name}
            assert c['records19'][problem['ref19']]['origin'] == name
            assert D['issue_current'](problem, c, family, key, use_at=30)
            assert not D['issue_current'](problem, c, family, key, use_at=31)
            assert not D['issue_current'](problem, c, other, key)
            if former is not None:
                assert not D['issue_current'](former, c, family, key)
            former = problem
            hidden = C['derive'](raw, withdrawn=others+[name])
            assert D['route_issue'](hidden, family, key) is None
            assert not any(o['origin'] in (name,rules) for o in hidden['records19'].values())

        valid = C['derive'](base)
        assert not D['issue_current'](former, valid, family, key)
        approved = D['propose'](valid, family)
        view = E['publish'](valid, approved, purpose=purpose, evaluated=purpose=='analysis')
        assert F['published'](view, key, purpose=purpose)['item']['value'] == 42000
        # 用整数商与余数独算。中间乘千超出上限仍须完成除法和取整。
        n, pad = divmod(top,1000)
        for distance, speed, prep in ((top,top,0), (1,top,0), (top,2,0), (n,1,pad),
                                      (n,1,pad+1), (84,2,top-42000), (84,2,top-41999)):
            raw = deepcopy(base)
            raw[family]['layouts']['G1']['outer_u'] = distance
            raw[family]['rules'].update(speed_u_per_s=speed,preparation_ms=prep)
            c = C['derive'](raw, withdrawn=others)
            proposals = D['propose'](c, family)
            item = proposals[key]
            q, r = divmod(distance*1000,speed)
            ms = q + int(r != 0) + prep
            frozen = E['freeze'](c, proposals, purpose)
            assert frozen[length]['value'] == distance and 'review' not in item
            assert D['verify'](item, c)
            issue = D['route_issue'](c, family, key)
            if ms <= top:
                assert item['status'] == 'candidate' and item['value'] == frozen[key]['value'] == ms
                assert issue is None
            else:
                assert item['status'] == 'unverified' and item['value'] is None and key not in frozen
                assert issue['stage'] == 'duration' and issue['actions'] == ['range_review']
                assert issue['gap'] == 'duration_out_of_range' and item['range_error'] == 'duration_ms'
                assert D['issue_current'](issue, c, family, key)
                assert not D['issue_current'](issue, valid, family, key)
            count += 1
    print('20 个无效距离或缺项按原支办理，不取相依规则。',count,'次整数交付边界及独立距离。')


def check_counter_delivery(D, E, F):
    """分别核对内部提案、图谱读取和每一页实际给出的引用。"""
    key = 'FG-02/B'
    offer = D['ferry_offer'](D['ferry'](), 'frozen')
    ref = offer['reads'][key]
    choice = E['rejudge']()['rows'][key]['reads']['frozen']
    assert offer['effect'] == 'proposal_only' and offer['status'] == 'counterexample'
    assert ref['line'] == 4 and ref['label'] == 'yes' and ref['interrupted']
    assert ref['window'] == choice['window'] == [-46000, -41999]
    assert choice['point_ms'] is None and 'point_ms' not in ref

    def request(q, given=''):
        out, ticket = F['invoke'](q, given)
        if ticket is None:
            assert 'data' not in out and 'proof' not in out
            return out, None
        ledger = F['read66'](q, out, given, receipt=ticket)
        assert ledger['request'] == q and ledger['proof'] == out['proof']
        return out, ledger

    cases = json.loads((PILOT / 'requests.json').read_text(encoding='utf-8'))
    old, = [r['request'] for r in cases if r['request']['request'] == 'w3']
    full, _ = request(old)
    first = dict(old, page_size=1)
    left, x = request(first)
    assert left['next']
    second = dict(first, cursor=left['next'])
    right, y = request(second)
    assert not right['next'] and request(second) == (right, y)
    assert left['data']['facts'] | right['data']['facts'] == full['data']['facts']
    for response, ledger, role, evidence in ((left,x,'requires','layout1'),(right,y,'counter','counter')):
        assert set(response['data']['facts']) == {'current', role}
        assert {e['ref']['id'] for e in response['proof']} == {'clause', evidence}
        assert ledger['graph_scan']['visible'] == [role] and ledger['hits'] == 1
        scan = ledger['counter_scan']
        assert scan['source'] == 'opportunities.csv#4' and scan['choice'] == choice
        assert scan['outcome']['point_ms'] == ref['arrived_ms'] == 3000

    for given, withheld in (('counter_no_protocol','V1'), ('counter_no_choice','selection:'+key),
                            ('counter_no_arrival','arrival:'+key), ('counter_hidden',None),
                            ('counter_no_task',None), ('requires_hidden',None)):
        if withheld:
            assert not D['ferry_current'](offer, D['ferry'](withdrawn=[withheld]))
        old_page, receipt = request(second, given)
        assert old_page['status'] == 'refresh_scope' and receipt is None
        current, evidence = request(first, given)
        role = 'counter' if given == 'requires_hidden' else 'requires'
        assert current['next'] is None and set(current['data']['facts']) == {'current', role}
        assert (evidence['counter_scan'] is None) == (role == 'requires')
    assert request(second, F['REVOKE'])[0]['status'] == 'unavailable'
    restart, _ = request(first)
    fresh, ledger = request(dict(first, cursor=restart['next']))
    assert fresh['data'] == right['data'] and ledger['counter_scan']['choice'] == choice
    print('11 内部提案、E 原窗及图谱两页反例同据。撤一侧后刷新，撤权先拒。')


def check_route_reviews(C, D, E, F):
    """整份授权原件交编辑，发布独立距离不带出规则处置或其指纹。"""
    wrong = dict(speed_u_per_s=0, preparation_ms=True, rounding='floor_ms',
                 endpoint='exclusive', party=3, motion='fast', short_only_if_clear=False)
    route = 'G1.outer'
    metric = route + '.distance'
    pairs = 0
    for family in ('M', 'I'):
        rights = family + '.R'
        for broken, absent in permutations(wrong, 2):
            raw = C['sample']()
            part = raw[family]['rules']
            part[broken] = wrong[broken]
            del part[absent]
            c = C['derive'](raw)
            item = D['propose'](c, family)[route]
            assert item['status'] == 'conflict' and item['value'] is None and item['rules'] is None
            check = C['review_route'](c, family, route)
            assert item['review'] == check
            assert set(check['conflicts']) == {broken} and set(check['missing']) == {absent}
            packed = json.dumps(part, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
            trace(c, check['e65'], check['deps'], {family, rights}, {'/rules': digest(packed)})
            link, = check['e65']
            src = c['records19'][c['links65'][link]['source']]
            assert src['origin'] == rights and src['source_hash'] == digest(packed)
            trace(c, item['dist65'], item['distdeps'], {family, family + '.' + route},
                  {'/layouts/G1/outer_u': digest('84')})
            assert not set(item['distdeps']).intersection(check['deps'])
            assert set(item['deps']) == set(item['distdeps']) | set(check['deps'])
            pairs += 1

    def export(c, family, epoch=7):
        purpose = c['purpose']
        proposals = D['propose'](c, family)
        bodies = E['freeze'](c, proposals, purpose)
        decisions = {k: E['order'](b, epoch, purpose == 'analysis') for k, b in bodies.items()}
        view = E['publish'](c, proposals, epoch, purpose, evaluated=purpose == 'analysis',
                            decisions=decisions)
        return proposals, bodies, view

    for family, purpose in product(('M', 'I'), ('wiki', 'analysis')):
        rights = family + '.R'
        raw = C['sample']()
        raw['purpose'] = purpose
        original = C['derive'](raw)
        normal, base, edition = export(original, family)
        assert edition['items'][route]['value'] == 42000
        raw['grants'][rights]['revoked_at'] = 31
        r = raw[family]['rules']
        del r['speed_u_per_s']
        r['endpoint'] = None
        refs = set()
        for bad in (None, 3, 5):
            if bad:
                r.update(party=bad, rounding='floor_ms', preparation_ms=True)
            c = C['derive'](raw)
            work, bodies, view = export(c, family)
            row = work[route]
            review = row['review']
            assert row['status'] == ('conflict' if bad else 'unverified')
            assert set(review['missing']) == {'speed_u_per_s', 'endpoint'}
            assert set(review['conflicts']) == ({'party','rounding','preparation_ms'} if bad else set())
            refs.add(row['ref19'])
            assert D['verify'](row, c) and not D['verify'](row, original)
            issue = D['route_issue'](c, family, route, use_at=30)
            assert set(issue['actions']) == ({'N26', 'supplement'} if bad else {'supplement'})
            assert issue['scope'] == [family, route, purpose] and issue['ref19'] == row['ref19']
            for key in ('conflicts', 'missing', 'status', 'e65', 'deps'):
                assert issue[key] == review[key]
            rejected(C['review_route'], c, family, route, use_at=31)
            rejected(D['route_issue'], c, family, route, use_at=31)
            assert route not in bodies and bodies[metric] == base[metric]
            assert view['pair_ref'] == edition['pair_ref']
            for at in (30, 31):
                end = F['published'](view, metric, purpose=purpose, use_at=at)
                assert end['item'] == edition['items'][metric]
                assert F['published'](view, route, purpose=purpose, use_at=at) == {'status':'unavailable'}
            assert E['project'](view)['contrast'] == ({'delta_u':16} if family == 'M' else {})
        assert len(refs) == 3
        hidden = C['derive'](raw, withdrawn={rights})
        safe, _, public = export(hidden, family)
        assert 'review' not in safe[route] and safe[route]['value'] is None
        assert not any(v['origin'] == rights for v in hidden['records19'].values())
        assert D['route_issue'](hidden, family, route) is None
        assert public == view
        # 新取得、恢复原文及一次独立重签。
        renewed = deepcopy(raw)
        renewed['clock'] = 32
        renewed[family]['rules'] = C['sample']()[family]['rules']
        renewed['grants'][rights].update(revoked_at=None, generation=8, valid=[32,1000])
        renewed['stamps'][rights] = {'acquired':32, 'available':32}
        fresh = C['derive'](renewed)
        work, _, current = export(fresh, family, 8)
        assert work[route]['ref19'] != normal[route]['ref19'] and 'review' not in work[route]
        assert D['route_issue'](fresh, family, route) is None
        assert not D['verify'](row, fresh)
        prior = edition['items'][route]
        assert F['published'](current, route, purpose=purpose, epoch=8, ref19=prior['ref19']) == {
            'status':'unavailable'}
        assert F['published'](current, route, purpose=purpose, epoch=8)['item']['value'] == 42000
    print('整件审查', pairs, '对相斥及缺项。M、I 两用途点验处置、撤权、净距离与重签。')


def model_contract(D):
    task = D['drill']()
    for tier in ('E3', 'E4'):
        packet = D['packet'](task['ambiguous'], 4999, 2, tier=tier)
        base = task['reply']
        def decide(reply, *, at=4999, epoch=2):
            return D['filter_reply'](packet, reply, material=task['ambiguous'],
                                     tier=tier, now=at, epoch=epoch)

        assert decide(base) == 'proposal_only'
        assert decide(base, at=5000) == decide(base, epoch=3) == 'quarantine'
        assert set(base['alternatives']) == {'started', 'completed', 'effective'}
        for k in ('alternatives', 'need'):
            for item in ('secret', 30, {'approve': True}, [42]):
                bad = {label: item for label in base[k]}
                assert decide(dict(base, **{k: bad})) == 'quarantine'
            for bad in (None, base[k][0], base[k][:-1], base[k] + base[k][-1:]):
                assert decide(dict(base, **{k: bad})) == 'quarantine'
        complete = deepcopy(base)
        complete['clauses'][0]['condition'] = 'completed'
        assert decide(complete) == 'proposal_only'
        complete['clauses'][0]['polarity'] = 1
        assert decide(complete) == 'quarantine'
    panel = task['panel']
    for budget in (12, 17, 18, 19):
        for held in (0, 1):
            actual = D['escalate'](panel, spent=7, cap=budget, held=held)
            assert actual == ('large' if budget - 7 - held >= 11 else 'human')
    for flag in ('authorized', 'sufficient', 'disputed', 'high'):
        assert D['escalate'](panel, spent=7, cap=18, **{flag: False}) == 'human'
    print('E3/E4 区分完成与生效，数组与同名键对象分判。含在途预留再核升级资格。')


def check_material_roots(C):
    expected = {'FG-02/B', 'FG-02', 'series-2'}
    assert C['exposure']('FG-02/B') == expected
    assert C['exposure']('bankB/q9') == expected | {'bankA/q1', 'clip-2', 'bankB/q9'}
    assert C['exposure']('bankB/multi') == expected | {
        'bankA/q1', 'bankB/multi', 'FG-01/A', 'FG-01', 'series-1'}
    assert C['exposure']('FG-03/A') & expected == {'series-2'}
    assert C['exposure']('not-registered') is None
    raw = C['sample']()
    for source in ('alpha', 'bulletin', 'match', 'M', 'actor'):
        for guard in ('permission', 'acquire', 'expired'):
            r = deepcopy(raw)
            grant = r['grants'][source]
            if guard == 'permission':
                grant['valid'][0] = 19
            elif guard == 'acquire':
                grant['acquire'] = False
            else:
                grant['retain_until'] = 30
            try:
                c = C['derive'](r)
            except PermissionError:
                assert source == 'actor'
                continue
            assert source != 'actor' and source not in c['grants']
            if source == 'bulletin':
                assert 'translation' not in c['documents']
            if source == 'M':
                assert not c['routes']['M']
            if source == 'alpha':
                assert all(f['root'] != 'alpha' for f in c['fields'])
    print('原件、授权与同源：15 个限制，核母件、转译、同局、系列、复合与跨库来源。')


def check_consumers(E, F):
    local = E['study'](7001, 'book7001')
    global_set = E['study'](7001, 'book7001', old=local, all_windows=True)
    assert global_set == E['study'](7001, 'book7001', all_windows=True)
    assert local['adopt'] == [4, 5] and global_set['adopt'] == [3, 3]
    assert len(local['rows']) == len(global_set['rows']) == 7
    for k, row in local['rows'].items():
        updated = global_set['rows'][k]
        assert row['dep66']['input'] != updated['dep66']['input']
        assert row['dep66']['source_digest'] != updated['dep66']['source_digest']
        assert updated['travel_ms'] == 49001
        assert row['travel_ms'] == (49001 if k == 'FG-01/A' else 42000)
    for seen in ('FG-02/B', 'FG-02', 'FG-03/A', 'bankB/q9', 'bankB/multi',
                 'not-registered', 'FG-01/A', '', None):
        x = F['activity']()
        if seen:
            x['seen']['amy'].add(seen)
        elif seen is None:
            del x['seen']['amy']
        single = dict(root=x['root'], active=True, edition=x['edition'],
                      fragments=['q','own'], **{'class': list(x['users'])})
        expected = seen in ('FG-01/A', '')
        assert F['class_projection'](x['users'], single, x['seen'], {}, 'a')['unseen'] == expected
        assert F['shared'](x)['unseen'] == expected
        if not expected:
            assert F['pick']([x['root']], ['amy','ben'], x['seen']) is None
    print('E 同名目录一窗改七窗全换证。F 单室及双室各验 9 种曝光，未知或已见无可选题。')


def main():
    C = runpy.run_path(str(HERE / '12C.py'))
    D = runpy.run_path(str(HERE / '12D.py'))
    verify_scope()
    inspect_intake(C, D)
    integration(C, D)
    reject_mismatch(C, D)
    check_handoff(C, D)
    verify_editor(D)
    catalogue(C)
    check_windows(C, D)
    check_reordering(C, D)
    check_reader(C, D)
    check_dispatch()
    model_contract(D)
    check_material_roots(C)
    E = runpy.run_path(str(HERE / '12E.py'))
    F = runpy.run_path(str(HERE / '12F.py'))
    check_missed(C, D, E)
    check_late_quality(C, D)
    check_editor_hold(C, D, E, F)
    check_ticket_time(C, D)
    check_use_chains(C, D, E, F)
    check_regained(C, D)
    check_books(E)
    check_revision(D, E)
    check_ferry_offer(D, E)
    check_consumers(E, F)
    check_periods(C, D, E, F)
    check_route_reviews(C, D, E, F)
    check_counter_delivery(D, E, F)
    check_distances(C, D, E, F)
    check_ferry_boundary(D, E)
    raw = C['sample']()
    for closed in subsets(['alpha','beta','gamma','eps','M','M.R','M.G2.outer']):
        c = C['derive'](raw, withdrawn=closed)
        brief = D['propose'](c)
        check_fields(raw, closed, c, brief)
        check_routes(raw, closed, c, brief, 'M')
    print('7 个来源的 128 种同时撤留，逐组复算字段和路线。')


if __name__ == '__main__':
    main()
