"""009 r1 T107 R3. FG-01, bounded offline checks. No service, writes or browser."""
import csv
import hashlib
import json
import os
import runpy
import sys
from copy import deepcopy
from fractions import Fraction
from pathlib import Path

D = Path(__file__).resolve().parents[1]
N, R, W, K, P = (D / x for x in (
    '09-ai-review', '10-cross-match', '12-wiki-data', '11-knowledge', '13-product'))
SOURCE = D.parents[1] / 'outputs/design-pilot/kpx-01'
H = '78921dfd59817195662f39f3a236e08c5bd5eed0225a78cbc9b8d68c449f0f71'
RATES = ('adoption', 'appearance', 'arrival')
DENY = {'state': 'UNAVAILABLE'}
RULE = 'Ruleset/F1-G1@1'
MSG = 'Evidence/received@1'
CHANNELS = 'match wiki graph room cache link export quote practice queue raw'.split()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def module(path):
    assert path.is_relative_to(D) and path.suffix == '.py'
    return runpy.run_path(str(path))


def values(row, *fields):
    return tuple(row[k] for k in fields)


def prefix(fact, c):
    # Only the receipt projection of the message is used here. Never use seen or E08.
    cost, plan, free = c['cost'], c['plan'], c['free']
    msg, = c['msg']
    assert msg['valid'] and msg['earliest_verified'] and free['unlocked']
    assert c['open'] and cost['legal'] and cost['includes_start'] and plan['inclusive']
    assert not cost['new_payment'] and not cost['new_step'] and free['replacement'] == 'unknown'
    times = (plan['formed_ms'], msg['delivered_ms'], free['release_ms'],
             cost['route_known_ms'], cost['route_ready_ms'])
    assert times[:3] == values(fact, 'goal_ms', 'delivered_ms', 'release_ms')
    assert plan['arrive_by_ms'] == fact['deadline_ms'] <= cost['through_ms']
    assert c['route'] == [fact['travel_ms']] * 2
    first, last = max(times), plan['arrive_by_ms'] - fact['travel_ms']
    assert (first, last, last-first) == (1512000, 1518000, 6000)
    assert c['bound'] == [last]*2 and c['slack'] == [last-first]*2
    return first, last


def review():
    f, d = load(N/'bridge.json'), load(N/'outbound.json')
    c, q = load(N/'09C-vectors.json'), module(N/'09C-replay.py')
    tx, book = module(N/'transfer.py')['transfer'], {}
    def read(session, key='q1', part='prefix', rev='F1', **delta):
        req = d['request'] | dict(part=part, fact=rev, key=key) | delta
        return tx(d['sessions'][session], req, f, rev, book)
    assert read('s3', 'q2', 'action') == dict(key='q2', code='DENIED')
    assert read('s2', build='G2') == dict(key='q1', code='DENIED')
    assert read('s1', branch='simulation')['code'] == 'BAD_REQUEST'
    assert read('s1', build='G2')['code'] == 'VERSION_CONFLICT'
    initial = read('s1')
    assert initial == d['response']
    assert not any(x in str(initial) for x in ('seen_ms', '1510000', 'after', 'started_ms'))
    prior = initial['row']['prior']
    assert prior['evidence'] == ['E06.a', 'E06.b', 'E06.c', 'E06.d']
    cells = c['responses'][0]['cells']
    assert q['prior_route'](c['requests'][0], cells) == 'READY'
    first, last = prefix(prior, cells)
    action, result = read('s1', 'q2', 'action'), read('s1', 'q8', 'result')
    assert action == d['action'] and result == d['result']
    act = action['row']['after']
    assert values(act, 'ordered_ms', 'accepted_ms', 'started_ms') == (1540000,)*3
    assert 'arrived_ms' not in act and result['row']['after']['arrived_ms'] - prior['deadline_ms'] == 22000
    proof = c['search']['proofs']['E08/start']
    assert values(proof, 'at_ms', 'units', 'route', 'task_root', 'whole_start') == (
        act['started_ms'], f['members'], prior['route'], f['task_root'], True)
    assert c['search']['closed_ms'] == [first, last]
    assert q['scan'](c['search'])['reason'] == 'EMPTY_COMPLETE'
    assert q['scan'](c['search'] | dict(coverage_closed_ms=None))['reason'] != 'EMPTY_COMPLETE'
    gap = read('s5', rev='F1-withdraw')
    assert gap['code'] == 'PARTIAL' and gap['row']['prior']['delivered_ms'] is None
    assert gap['row']['prior']['evidence'] == prior['evidence'][:-1]
    lost = q['affected'](['msg'], True)
    assert {'F516','training','research_eligibility','links','cache','export','slack'} <= lost
    assert not {'arrival', 'bound', 'arrival_delta'} & lost
    claims = {r['claim']:r for r in table(N/'09F-claims.csv')}
    touched = {k for k,r in claims.items() if 'E06.d' in r['support'].split()}
    assert len(touched) == 43 and len({claims[k]['sentence'] for k in touched}) == 21
    assert claims['F404.4']['support'].split() == prior['evidence']
    assert claims['F411.1']['support'] == 'E08.arrive'
    assert {'F404.4','F410.1'} <= touched and not {'F404.3','F410.2','F411.1'} & touched
    impact, = [r for r in table(N/'09EF-impact.csv') if r['atom'] == 'E06.d']
    assert {'404.4','410.1','516'} <= set(impact['recheck'].split())
    assert {'404.3','410.2','411'} <= set(impact['independent'].split())
    doc = load(N/'09D-vectors.json')
    calc = module(N/'09D-replay.py')['calculate']
    variants = {x['id']: x for x in doc['cases']}
    actual = calc(doc, variants['base'])
    assert values(actual, 'ready_ms', 'latest_ms', 'response', 'arrival_delta_ms', 'breach_delta_ms') == (
        first, last, 'outside', 22000, 12000)
    for name, answer in [('release', 'no'), ('late_signal', 'no'), ('missing_delivery', 'unknown')]:
        row = calc(doc, variants[name])
        assert row['opportunity'] == answer and row['latest_ms'] == last
        if answer == 'no':
            assert row['branch'] == 'simulation' and row['slack_ms'] == -4000
        else:
            assert row['ready_ms'] is row['slack_ms'] is None and row['arrived_ms'] == 1582000
    for departure, excess in [(last, 0), (last+1, 1), (1522000, 4000)]:
        row = calc(doc, variants['proposed'] | {'diff': {'proposed_ms': departure}})
        assert (row['parent'], row['branch'], row['slack_ms']) == ('FG-01/F1', 'simulation', 6000)
        assert row['started_ms'] is row['arrived_ms'] is None
        assert row['projected_delta_ms'] == excess and row['projected_ms'] == 1560000 + excess
        assert row['gaps'] == (['post_deadline_passage'] if excess else [])
        assert row['response'] == ('outside' if excess else 'in_window')
    assert calc(doc, variants['base']) == actual and f == load(N/'bridge.json')
    wire = load(N/'09E-v1.json')
    module(N/'09E-check.py')['verify'](wire)
    records = wire['vectors']
    for case, name in [('proposed','SIM_START'),('equal_proposed','SIM_EQUAL'),
                       ('release','SIM_RELEASE'),('late_signal','SIM_SIGNAL')]:
        data = records[name]['response']['data']
        scripted = calc(doc, variants[case])
        for k in ('parent','branch','diff','ready_ms','latest_ms','slack_ms','opportunity',
                  'response','arrived_ms','projected_ms','projected_delta_ms'):
            assert scripted[k] == data[k], (case,k)
        assert set(scripted['gaps']) <= set(data['gaps'])
    assert records['BAD_DIFF']['response']['status'] == 422
    for denied in ('DENY','DENY_TRACE','DENY_LINK','DENY_EXPORT','OLD_AFTER_GRANT'):
        reply = records[denied]['response']
        assert reply['status'] == 403 and reply['ref'] is reply['data'] is None
    for name, handle in [('READ_EXPORT','x1'),('READ_NEW','x2')]:
        assert records[name]['request']['handle'] == handle
        assert records[name]['response']['data'] == dict(
            anchor='F411',source='E08.arrive',arrived_ms=1582000,block=1,last=True,mode='online_only')
    assert records['OLD_AFTER_GRANT']['request']['handle'] == 'x1'
    assert records['REGRANT']['response']['data']['slack_ms'] == last-first
    print('09  A0 前缀/执行/到场，A1 三个拟启，A2 两种晚动，A3 撤收报')
    return module(N/'cases.py')['project_ferry'](f), f, first


def destination(fact):
    # Position comes from the arrival event, independently of the planned endpoint.
    records = {r['id']:r for r in load(N/'09C-vectors.json')['responses']}
    plan, c3 = records['C1']['cells']['plan'], records['C3']
    key, = c3['cells']['arrival']
    point = c3['proofs'][key]
    gate = c3['cells']['gate']
    assert key == 'proof-arrival' and gate == fact['after']['breach_ms']
    assert plan['arrive_by_ms'] == fact['prior']['deadline_ms'] and plan['inclusive'] is True
    def matches(event):
        return (event == dict(kind='arrival',units=fact['members'],task_root=fact['task_root'],
                   locator='E08/arrival',at_ms=fact['after']['arrived_ms'],target='G/inside')
                and event['target'] == plan['target'])
    assert matches(point)
    for delta in [{'target':site} for site in ('F','G','G/outside')] + [
            {'at_ms':1582001},{'task_root':'FG-01/B/1'},{'units':fact['members'][:-1]}]:
        assert not matches(point | delta)
    at = point['at_ms']
    assert (at-plan['arrive_by_ms'], at-gate, at-fact['after']['started_ms']) == (22000,12000,42000)
    passage = (K/'11D1.md').read_text(encoding='utf-8')
    sentence = '玩家一的西坡四骑于 26:22 实到东门内侧，比 26:00 的交接期限晚 22 秒。'
    assert passage.count(sentence) == 1
    # Native access, wording and revocation vectors, including mutations to other chapters.
    module(K/'11D-check.py')['arrival_review']()
    return [key,point['locator'],point['task_root'],'首代 a9～a12',
            '东门内侧 '+point['target'],f'{at} 毫秒']


def seven(a, fact):
    # The three authorized 10A tables carry distinct permissions. Join by all five columns.
    index = load(R/'10A-data.json')
    key = ('match', 'actor', 'slot', 'source', 'window')
    merged = {}
    for part in ('prefix', 'action', 'result'):
        rows = table(R/f'10A-{part}.csv')
        assert sorted(r['source'] for r in rows) == list('bcdefg')
        for row in rows:
            merged.setdefault(values(row, *key), {}).update(row)
    raw = [a, *merged.values()]
    assert raw == table(SOURCE/'10/0001/out/signals.csv')
    assert index['order_parent'] == {'m2r': 'm2'}
    expected = {}
    for t in raw:
        i = t['source']
        address = [t['match'], t['actor'], int(t['slot']), i, int(t['window'])]
        win = index['task_windows'][i]
        assert win['key'] == address and t['path'] == 'open'
        roots = {index['order_parent'].get(k, k) for k in t['orders'].split('+') if k}
        assert len(roots) <= 1
        row = dict(zip(key, address), root=next(iter(roots), None), route=t['route'],
                   scan=t['order_covered'], build='G1', fact='F1' if i == 'a' else 'fv1')
        for field in ('receipt', 'free', 'start', 'deadline', 'arrival', 'travel'):
            row[field+'_ms'] = int(t[field])*1000 if t[field] else None
        if i == 'a':
            row['goal_ms'] = fact['prior']['goal_ms']
        else:
            goal = index['window_goals'][i]
            assert goal['key'] == address and goal['deadline_ms'] == row['deadline_ms']
            row['goal_ms'] = goal['formed_ms']
        assert win['open_ms'] == row['goal_ms']
        assert not win['next_ms'] or row['deadline_ms'] < win['next_ms']
        expected[i] = row
    return expected


def derive(base, name):
    # Closed exercise only. Full scans here include the required negative proofs.
    assert name in ('baseline','regrant','late','lateReceipt','withdraw','gap','omit5')
    rows = {k: dict(r) for k, r in base.items()}
    a = rows['a']
    if name in ('late', 'lateReceipt'):
        a.update(load(R/'10A-data.json')['variants'][name]['a'])
    if name == 'withdraw':
        a.update(receipt_ms=None, fact='F1-withdraw')
    if name == 'gap':
        a.update(scan='gap')
    if name == 'omit5':
        del rows['f']
    for r in rows.values():
        start, due, arrival = values(r, 'start_ms', 'deadline_ms', 'arrival_ms')
        first = None if r['receipt_ms'] is None else max(r['goal_ms'], r['receipt_ms'], r['free_ms'])
        last = due - r['travel_ms']
        eligible = None if first is None else first <= last
        r.update(ready_ms=first, latest_ms=last, slack_ms=None if first is None else last-first,
                 eligible=eligible, reason={True:'ELIGIBLE', False:'TOO_LATE', None:'PREFIX_GAP'}[eligible],
                 on_time=None if arrival is None else arrival <= due, adopt='na')
        if eligible:
            hit = start is not None and first <= start <= last and r['route'] == 'outer'
            r['adopt'] = 'yes' if hit else 'no' if r['scan'] == 'full' else 'unknown'
        else:
            r['scan'] = 'na'
    return rows


def totals(rows):
    yes = {i for i,r in rows.items() if r['adopt'] == 'yes'}
    known = yes | {i for i,r in rows.items() if r['adopt'] == 'no'}
    ends = {i for i,r in rows.items() if r['eligible'] and r['on_time'] is not None}
    timely = {i for i in ends if rows[i]['on_time']}
    def games(ids):
        return {rows[i]['match'] for i in ids}
    positive = games(yes)
    unknown = games(set(rows)-known-{i for i,r in rows.items() if r['eligible'] is False})
    certain = positive | (games(known)-unknown)
    assert yes == set('bcde') and timely == set('bdf') & rows.keys(), 'sample members'
    assert known == (set('bcdef') & rows.keys()) | ({'a'} if rows['a']['adopt']=='no' else set())
    assert ends == (set('bcdfg') & rows.keys()) | ({'a'} if rows['a']['eligible'] else set())
    return [[len(yes), len(known)], [len(positive), len(certain)], [len(timely), len(ends)]]


def studies(base):
    templates = load(R/'research.json')
    api = module(R/'research.py')
    # Change just one fact, keeping the benchmark sets fixed. Never submit these copies.
    for field, value, target in [('start_ms',1758001,('no',False)),('arrival_ms',1800000,('yes',True))]:
        modified = derive(base | {'c':base['c'] | {field:value}},'baseline')
        assert values(modified['c'],'adopt','on_time') == target
        try:
            totals(modified)
        except AssertionError as err:
            assert str(err) == 'sample members'
            continue
        raise AssertionError('accepted changed c: ' + field)
    def receive(name):
        case = templates['cases'][name]
        reply = api['read'](case['request'], templates['grants'][case['given']])
        assert reply == case['response']
        return reply
    returns = {}
    for name in ('baseline','late','withdraw','gap','omit5','regrant'):
        expected = derive(base, name)
        score = totals(expected)
        reply = receive(name)
        assert (reply['status'], reply['code']) == (200, 'PARTIAL')
        data = reply['data']
        assert values(data,'study','rev','target','use') == ('R-FERRY','V1','editor','authoring')
        assert data['branch'] == ('test' if name == 'late' else 'observed')
        assert data['snapshot'] == reply['snapshot'] == data['n20']
        assert data['content'] == api['digest']({k:v for k,v in data.items() if k != 'content'})
        assert list(values(data['score'], *RATES)) == score
        def group(adopt):
            known = [row['on_time'] for row in expected.values() if row['eligible'] is True
                     and row['adopt'] == adopt and row['on_time'] is not None]
            return Fraction(sum(known),len(known))
        assert group('yes')-group('no') == Fraction(*data['score']['delta'])
        assert len(data['rows']) == len(expected) == (6 if name == 'omit5' else 7)
        for row, (i, ref) in zip(data['rows'], expected.items()):
            assert row == ref | {'refs': row['refs']}, (name,i)
            if i != 'a':
                assert all(row['refs'][k][:3] == ['signals.csv', row['match'], i]
                           for k in ('prefix','action','result'))
        returns[name] = data
        print('10 ',name,data['snapshot'],data['rows'][0]['reason'],score)
    for name, status in [('denied',403), ('partial_rights',403), ('lost_replay',403),
                         ('stale',409), ('old',410)]:
        r = receive(name)
        assert r['status'] == status and r['data'] is r['snapshot'] is None
    old, late, wd, new = [returns[n] for n in ('baseline','late','withdraw','regrant')]
    assert (old['epoch'],wd['epoch'],new['epoch']) == (1,5,7)
    assert old['content'] != new['content'] and old['snapshot'] != new['snapshot']
    assert old['rows'][1:] == late['rows'][1:] == wd['rows'][1:]
    a = old['rows'][0]['refs']
    assert a['item'] == 'V01' and a['scan'] == 'C5@Ferry-1'
    assert a['prefix'] == ['q1','E06.a','E06.b','E06.c','E06.d']
    assert a['action'] == ['q2','E08.query','E08.order','E08.accept','E08.start','E08/start']
    assert a['result'] == ['q8','E08.arrive']
    assert wd['rows'][0]['refs']['prefix'] == a['prefix'][:-1]
    assert late['rows'][0]['refs']['prefix'] == ['q1','E06.a','E06.b','E06.d','10A-data.json#variants.late.a']
    original = api['get']('base')
    sim = api['get']('whatif')
    assert sim['simulation']['slack_ms'] == -4000
    assert sim['rows'] == original['rows'] and sim['observed_digest'] == original['observed_digest']
    assert api['effect'](sim) == api['effect'](original)
    alternate = api['get']('lateReceipt')
    assert alternate['branch'] == 'test' and alternate['rows'][0]['refs']['superseded'] == ['E06.d']
    assert list(values(api['effect'](alternate), *RATES)) == totals(derive(base, 'lateReceipt'))
    for name in ('lateReceipt','whatif'):
        try:
            api['observations']('R-FERRY',name)
        except ValueError as err:
            assert str(err) == 'scenario'
        else:
            raise AssertionError('unregistered study/1 projection')
    return returns


def complaint(wiki):
    # Bind the trusted mapping to the actual read, not the neighbouring comparison side.
    entry, = [r for r in load(W/'12F-cases.json') if r['request']['request']=='open-first']
    request, env = values(entry,'request','given')
    answer, ticket = wiki['invoke'](request,env)
    assert answer == entry['expect'] and answer['status'] == 'ok'
    log = wiki['read66'](request,answer,env,receipt=ticket)
    assert values(log,'request','anchor','inputs','proof') == (
        request,answer['ref'],answer['scopes'],answer['proof'])
    sample = load(P/'13D1-api-cases.json')['S04']
    msg, native = sample['send']['body'], sample['native']
    for field in ('actual','expected','symptom','reproduce','field'):
        assert msg[field] == native[field]
    assert msg['parent'] == 'Recording/G1@1' and msg['side'] == 0
    assert native['object'] == dict(kind='Recording',id='G1',revision=1)
    assert sample['nativeReply'] == dict(request=native['request'],issue='N26/distance@1',state='待审')
    assert sample['receive']['state'] == 'PENDING' and sample['receive']['receipt'] == 'err-receipt'
    assert sample['lost'] == dict(request='u11',epoch=14,state='UNAVAILABLE')
    def rev(r):
        assert type(r['revision']) is int and r['revision'] > 0
        return f"{r['id']}@{r['revision']}"
    def bind(condition, q, r):
        assert q['ref'] == q['return_to']['ref'] == r['ref'] == r['data']['facts']['rule']
        assert q['scopes'] == r['scopes'] and q['request'] == r['request']
        side = msg['side']
        scope = q['scopes'][side]
        assert scope['build']['id'] == native['object']['id']
        proof, = [p for p in r['proof'] if p['side']==side and p['locator']==msg['field']]
        assert [proof['ref']] == native['evidence'] and rev(proof['ref']) == rev(scope['source'])
        assert '/data/facts/distance' in proof['supports']
        assert r['data']['facts']['distance'] == msg['actual'] | dict(step=1)
        want = {k:rev(scope[k]) for k in ('ruleset','data','event','source')}
        want.update(build=scope['build']['id'],side=side,material=scope['material_class'],
            input=rev(q['ref']),origin=q['request'],trigger='读值',budget=None,asOf='2026-12-29T11:00:00Z')
        assert type(condition['side']) is int and condition == want
    original = native['condition']
    bind(original,request,answer)
    variants = [dict(input='outer2@1'),dict(input='outer1@2'),dict(origin='open-new'),
                dict(source='layout2@1'),dict(source='layout1@2'),dict(build='G2'),
                dict(event='pub1@2'),dict(data='book1@2'),dict(ruleset='standard1@2'),
                dict(side=1),dict(side=False)]
    for wrong in variants:
        rejects(bind,original | wrong,request,answer)
    # Only the projection changes in this hypothetical exercise. No new official 12F response.
    q,r = deepcopy((request,answer))
    for ref in (q['ref'],q['return_to']['ref'],r['ref'],r['data']['facts']['rule']):
        ref['revision'] = 2
    rejects(bind,original,q,r)
    bind(original | dict(input='outer1@2'),q,r)
    bind(original,request,answer)
    print('S04 open-first 实侧与 66 对读，单改拒绝',len(variants),'组，同步换版仅验映射')


def rules(start, deadline):
    # Read the source even where numeric conclusions match the study.
    src = SOURCE/'12/0002/out'
    fixture = load(src/'fixture.json')
    rule = fixture['rules']
    assert values(rule,'rounding','endpoint','party','motion') == (
        'ceil_ms','inclusive',4,'same_speed_clear_outer')
    wiki, calc = module(W/'12F.py'), module(W/'12B.py')
    complaint(wiki)
    req = {r['request']['request']: r['request'] for r in load(src/'requests.json')}
    result = {}
    for build, name in [('G1','w2'),('G2','w5')]:
        distance = fixture['layouts'][build]['outer_u']
        q, r = divmod(distance * 1000, rule['speed_u_per_s'])
        cost = q + int(bool(r)) + rule['preparation_ms']
        last = deadline - cost
        result[build] = (cost, last, last-start)
        assert result[build] == values(calc['fg'](build,ready_ms=start,deadline_ms=deadline),
                                       'duration_ms','latest_ms','margin_ms')
        reply, ticket = wiki['invoke'](req[name])
        assert reply['status'] == 'ok' and reply['data']['facts']['ready_ms'] == start
        journal = wiki['read66'](req[name], reply, '', receipt=ticket)
        reads = {key:item['value'] for event in journal['layout_scan']['events']
                 for key,item in event['reads'].items()}
        assert reads[f'/layouts/{build}/outer_u'] == distance
        assert '/rules' in reads and ('/routePairs/0' in reads) == (name == 'w5')
        if name == 'w2':
            v = reply['data']['derived']
            assert v['M']['duration']['value'] == cost and v['L']['first_slack']['value'] == last-start
        else:
            v = reply['data']['hypothesis']
            assert v['duration']['value'] == cost and v['margin']['value'] == last-start
            assert reads['/layouts/G1/outer_u'] == fixture['layouts']['G1']['outer_u']
        denied, receipt = wiki['invoke'](req[name], 'revoke_left')
        assert denied['status'] == 'unavailable' and 'data' not in denied and receipt is None
        assert wiki['invoke'](req[name], 'current_changed')[0]['status'] == 'refresh_scope'
        assert wiki['invoke'](req[name], 'revoke_right')[0]['status'] == (
            'ok' if name == 'w2' else 'unavailable')
    assert result == {'G1':(42000,1518000,6000), 'G2':(50000,1510000,-2000)}
    assert calc['available_routes'](['G1.outer']) == [None,18000,50000,18000]
    print('12  A4 w2、w5 与 66 读取定位，单撤与对侧规则', result)
    return result


def knowledge(f, studies, routes):
    api = module(K/'current.py')
    run = api['run']
    for d in studies.values():
        for r in d['rows']:
            info = api['population_detail'](*values(r,'receipt_ms','free_ms','deadline_ms','travel_ms'))
            assert values(info,'status','ready','latest','slack') == values(
                r,'reason','ready_ms','latest_ms','slack_ms')
    for field in ('received','released'):
        for at, slack in [(1518000,0),(1518001,-1),(1522000,-4000)]:
            assert api['time_check'](**{field:at},as_of=at) == dict(
                latest=1518000,slack=slack,eligible=slack>=0)
            assert api['time_check'](**{field:at}) == dict(latest=1518000,slack=None,eligible=None)
    assert api['time_check'](received=None)['eligible'] is None
    assert api['time_check'](received=None,released=1522000,as_of=1522000) == dict(
        latest=1518000,slack=None,eligible=False)
    assert api['time_check'](travel=routes['G2'][0]) == dict(latest=1510000,slack=-2000,eligible=False)
    req = load(K/'11A1.json')['request']
    start = ['submit',1,req]
    def send(*events):
        return [r['reply'] for r in run([start, *events])]
    read = lambda name: ['read',1,name]
    result = send(*(read(ch) for ch in CHANNELS),read('actual'),read('editor'))
    first = result[0]
    ans, key = first['answer'], first['anchor']
    views = dict(zip(CHANNELS,result[1:]))
    assert all(r['state'] == 'OK' and r['anchor'] == key for k,r in views.items() if k != 'raw')
    assert views['raw'] == dict(state='OK', feature=ans['feature'], interval=ans['interval'], unit='ms')
    assert key['context'] == req['context'] and key['context']['reveal'] is False
    assert key['root'] == f['question'] and key['entry'] == 'X03.a' and key['branch'] == 'initial'
    assert values(ans,'claim','feature','latest','interval') == (
        'ConditionalRule/R@1','FeatureValue/slack@1',routes['G1'][1],[routes['G1'][2]]*2)
    assert not any(v in str(first) for v in ('1510000','1540000','1582000','seen_ms','age_ms'))
    assert views['match']['window'] == f['task_root'] and views['match']['at_ms'] == 1512000
    assert values(views['wiki'],'ruleset','source','path','duration_ms') == (
        RULE,'Recording/G1@1','layouts.G1.outer_u',routes['G1'][0])
    graph = views['graph']
    assert graph['claim'] == ans['claim'] and graph['places'] == ['P03.2','P07.3']
    assert graph['ports'] == ['P03.2','P04.1','P02.3']
    assert graph['evidence'] == ans['evidence'] == [
        MSG, 'Evidence/released@1','Evidence/route@1','Evidence/goal@1']
    room = views['room']
    assert room['parent'] == f['scenario']['parent'] and room['diff'] == f['scenario']['diff']
    assert values(room,'margin_ms','assumption','eta_ms') == (-4000,'截止后仍畅通',1564000)
    actual, editor = result[-2:]
    assert actual['root'] == f['task_root']
    assert all(actual[k] == f['after'][k] for k in ('ordered_ms','accepted_ms','started_ms','arrived_ms'))
    assert editor['against'] == 'Principle/alwaysOnTime@1'
    for name, batch in [('baseline',editor),('withdraw',send(['stop',MSG],['research','withdraw'])[-1])]:
        packet = studies[name]
        a, b, c = packet['rows'][:3]
        assert batch['snapshot'] == packet['snapshot'] and batch['a'] == a['adopt']
        assert batch['adoption'] == packet['score']['adoption']
        assert c['match'] == b['match'] and c['start_ms'] == c['latest_ms']
        assert batch['counterexample'] == dict(match=c['match'],window=2,source='c',
                                               late_ms=c['arrival_ms']-c['deadline_ms'])
    stopped = run([start,['stop',MSG],read('editor'),read('actual'),['gap']])
    assert stopped[2]['reply'] == DENY and stopped[3]['reply'] == actual
    assert stopped[3]['audit']['gap_tasks'] == 0 and stopped[4]['audit']['gap_tasks'] == 1
    assert stopped[4]['reply']['answer'] == dict(field='initial',status='缺证',latest=1518000,
        unit='ms',clock='game',gaps=['本席最早有效送达'])
    for root in ['Recording/prefix@1','Evidence/goal@1','Evidence/route@1','Evidence/released@1']:
        assert send(['stop',MSG],['stop',root],['gap'],['research','withdraw'])[-2:] == [DENY]*2
    assert send(['stop',MSG],['stop','AccessGrant/F1-gap@1'],['gap'])[-1] == DENY
    # Delivery after revocation and replay through an old key must both fail.
    for root in (MSG, RULE,'Recording/G1@1','AccessGrant/F1@3','GameBuild/G1@1'):
        for ch in CHANNELS:
            assert send(['race',1,ch,root],read(ch),start)[-3:] == [DENY]*3, (root,ch)
    assert send(['stop','GameBuild/G1@1'],read('actual'),read('editor'))[-2:] == [DENY]*2
    assert send(['stop',RULE],read('actual'),read('editor'))[-2:] == [actual,editor]
    stale = ['submit',1,req | dict(requested='Manifest/F1@9')]
    assert send(stale)[-1] == {'state':'STALE'}
    grant = 'AccessGrant/F1@3'
    assert send(['race',1,'submit',grant,req],stale,read('raw'))[-3:] == [DENY]*3
    assert send(['stop',grant],['restore',1,'renew'])[-1] == DENY
    rollout = [['stop',RULE],['restore',1,'switch.ferry'],['analyse',2],['read',2,'wiki']]
    replies = send(*rollout,read('link'),read('export'),read('cache'),start)
    assert replies[-4:] == [DENY]*4
    assert replies[2] == dict(state='COMMIT',watermark=2)
    new = replies[3]
    assert new['anchor']['snapshot'] != key['snapshot']
    assert new['anchor']['context']['grantEpoch'] == 4
    assert new['anchor']['manifest'] == 'Manifest/F1@2'
    assert req['request_key'] == 'W/F1/time/1'
    assert module(K/'exchange.py')['n23'](2)['request_key'] == 'W/F1/time/2'
    assert new['answer']['interval'] == ans['interval'] and new['answer']['feature'] == 'FeatureValue/slack@2'
    assert replies[4]['source'] == 'Recording/independent-G1@1'
    assert send(*rollout,['stop','AccessGrant/F1@5'],['analyse',2],start)[-2:] == [DENY]*2
    print('11  初始题、独立原值、反例与缺证另问，5 项撤回 × 11 个出口，旧键复取与换源')
    print('    原答与重取的读取摘要', key['snapshot'], new['anchor']['snapshot'])


def rejects(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError('missed altered input in '+fn.__name__)


def same_visit(width, logs, index):
    rows = logs['owner']
    index['check_return'](rows,width)
    # Mutate the observation AND its archived expectation. The independent rule must still fail.
    journeys = {}
    for i in range(154,232):
        row = rows[i]
        if not row['label'].endswith('本行展开及焦点'):
            continue
        body, opened, base = row['actual']
        k = body['row']
        before = rows[i-(3 if k=='exercise' else 2)]
        previous = before['actual'][1]
        assert row['label'].removesuffix('本行展开及焦点') == before['label'].removesuffix('前态')
        assert row['focus'][2:] == ['svContinue',body['action']] and body['note'] == ''
        assert opened == sorted({k,*previous}) and base == ['G2','斥候',True]
        assert all(body[f] is True for f in 'expanded detail active inside hit ring frame'.split())
        assert rows[i+1]['focus'][2] == 'access'
        state = 'direct' if not previous else ('same' if k in previous else 'other')
        journeys[k,state] = i+1
        for flag in ('expanded','detail','hit','ring'):
            changed = [body | {flag:False},opened,base]
            bad = rows.copy()
            bad[i] = row | dict(actual=changed,expected=changed)
            rejects(index['check_return'],bad,width)
    assert set(journeys) == {(s,p) for s in ('knowledge','report','exercise','plan','branch')
                              for p in ('direct','same','other')}
    assert journeys['knowledge','direct'] == 158
    index['check_rotation'](rows,width)
    index['check_bounds'](logs['shell'])
    raw = rows[245]['actual']
    assert len(raw) == 12
    for step, (slot, view, edges) in zip(rows[232:244], raw):
        assert [slot,view] == step['actual'][:2]
        low,high,*ink,ring_top,ring_end,height = edges
        assert all(low <= a < b <= high for a,b in ink) and low <= ring_top < ring_end <= high
    assert raw[4][:2] == ['report',[844,390]] and raw[4][2][0] == raw[4][2][2][0] == 97.40625
    for delta in (0.015625,7):
        bad = rows.copy()
        bad[245] = deepcopy(rows[245])
        bad[245]['actual'][4][2][2][0] -= delta
        rejects(index['check_rotation'],bad,width)
    # M04 is a separate trip, not a source of missing measurements for W01.
    common, shell = logs['common'], logs['shell']
    box = common[954]['actual']
    assert box['view'] == common[955]['viewport'] == [844,390]
    assert common[950]['actual']['text'] == common[952]['actual']['text'] == box['text']
    assert 'F303' in box['text'] and box['facts'] == common[955]['actual'][1]
    margin = box['port'][3] - box['button'][3] - box['facts'][8]
    assert margin == 0.234375 and margin-0.25 < 0
    assert shell[819]['actual'] == shell[981]['actual'] == ['#M04','E08.start','W','a11',1,'post']
    assert shell[848]['actual'] == [True, True, True,'svContinue/report']
    assert shell[982]['actual'] == ['',[]] and shell[986]['actual'] == [False,0,0,'当前内容不可用',False]
    assert common[1057]['actual'] == [[],[],[]] and common[1058]['actual'] == [0,'',0]
    assert common[1057]['focus'] == ['H1','',None,'当前内容不可用']
    print('    五个原行三种前态，同趟检验',len(journeys),'次，单改折叠、详情、命中和焦点环均拒')


def recovery(width, logs, page, owner, index, trial, report):
    common, shell, lesson = map(page, ['common','shell','lesson'])
    groups = {'common':common,'shell':shell,'owner':owner,'lesson':lesson,'trial':trial,'report':report}
    found = []
    for r in table(P/'13C1-retest.csv'):
        if r['宽度'] != str(width) or r['岗位'] not in ('R4','R5','R6','补查','ota11y'):
            continue
        role = r['复核组']
        found.append((r['岗位'],r['原意见序号'],role))
        assert r['日志'] == f'visits/{role}-{width}.json'
        for i in index['terms'](r['比较序号']):
            assert logs[role][i-1]['id'] in r['验例'].split()
            groups[role](i)
    assert found == [('R5','1','common'),('R5','2','common'),('R5','3','shell'),
                     ('R6','4','owner'),('补查','5','lesson'),('R4','1','trial'),('R4','2','report'),
                     ('R5','3','owner'),('R6','4','owner'),('R6','5','lesson'),('ota11y','1','owner')]
    assert owner(138) is True
    history = load(P/'13D1-api-cases.json')['history']
    personal, base = values(history,'receive','base')
    for frm, to, slot, out in [('K01','S02','frame-2','send'), ('S02','W01','frame-1','close')]:
        assert values(history[out],'from','to','returnKey') == (frm,to,slot)
        reply = personal if to == 'S02' else base
        assert values(history[out],'request','epoch') == values(reply,'request','epoch')
    ctx = load(K/'11A1.json')['request']['context']
    assert values(personal,'entry','build') == values(ctx,'claim','build')
    assert history['lost'] == dict(request='u12',epoch=15,state='UNAVAILABLE')
    assert values(base,'build','term','focus') == ('G2','斥候','access')
    assert not any('note' in item for item in (personal,base))
    for i, src, dst, key, label in [(141,'W01','K01','knowledge','继续读外路启动窗口'),
                                    (147,'W04','M06','report','续读报告'),
                                    (152,'B01','M06','report','续读报告')]:
        before, target, row, detail, close = logs['owner'][i-3:i+2]
        assert values(before,'heading','route','actual') == ('我的学院','#'+src,label)
        assert owner(i-1) is True and target['route'] == '#'+dst
        def valid(r):
            return (r['heading'] == '我的学院' and r['route'] == '#'+src
                    and r['focus'] == ['BUTTON','','svContinue',label]
                    and r['actual'] == ['我的学院',label,key,''])
        assert valid(row)
        if src == 'W01':
            assert values(personal,'panel','label','row') == tuple(row['actual'][:3])
            assert personal['focus'] == row['focus'][2] + '/' + key
        assert owner(i+1) == ['svAt-'+key,True,True,True]
        assert values(detail,'route','heading','focus') == values(row,'route','heading','focus')
        assert owner(i+2) == ['#'+src,True] and close['focus'][2] == 'access'
        other = 'knowledge' if key == 'report' else 'report'
        assert not valid(row | {'focus':close['focus']})
        assert not valid(row | {'actual':['我的学院',label,other,'']})
        assert not valid(row | {'actual':['我的学院',label,key,'私注']})
    assert owner(144) == ['G2','斥候']
    same_visit(width,logs,index)
    assert common(71) == ['#K01',0] and common(72) == ['外路启动窗口','25:18']
    assert common(73) == [1,'我的学院'] and common(74) == [True]*4
    assert common(75) == [1,''] and common(76) == ['K3 · 外路启动窗口']
    fields = common(77)['fields']
    assert ['SELECT','ver','G2','G2'] in fields and ['INPUT','q','斥候',''] in fields
    assert shell(17) == shell(20) == ['#W01',True,'我的学院','svContinue/knowledge',1,True]
    assert shell(18) == shell(21) == '' and shell(22) == ['#W01','access',True,'']
    for i in (201,205,209):
        assert common(i) == ['F303','续投令']
        assert common(i+1) == [[],[],[]] and common(i+2) == [0,'',0]
    # S04 and the two-seat lesson are independent regression examples.
    assert common(213) == [[1,'异议与复核'],1,0,True]
    assert common(215) == ['t1','u2','旧称'] and common(218) == ['t1',None,None]
    assert shell(69) == shell(74) == ['#M02',True,True]
    assert shell(70) == shell(75) == ['赛制出处','查看赛制出处',True,True]
    assert shell(71) == ['异议与复核','svRead/B',True]
    assert shell(72) == [False,'access',True] and shell(76) == [False,'svRead/B',True]
    assert lesson(755) == lesson(815) == lesson(819) == dict(focus=True,invalid=True,linked=True,
        alert='alert',live='assertive',visible='请填写 0 至 100 之间的整数信心',pending=0)
    assert lesson(757) == [True,'101'] and lesson(771) == [0,0] and lesson(774) == 0
    assert lesson(772)['actual'][1] == '信心 100%'
    assert lesson(773) == dict(actual=['已锁答','交卷回执','等待揭晓'],leaks=[])
    assert lesson(817) == lesson(820) == lesson(825) == [0,0] and lesson(818) == ['','']
    assert lesson(821)['actual'][:2] == ['乙原答','信心 0%']
    assert lesson(824) == dict(actual=['已锁 1/2 房','原答 1/2 份'],leaks=[])
    assert lesson(33) == lesson(127) == dict(actual=['仍在等待确认','已锁 1/2 房'],leaks=[])
    assert lesson(828) == [['svAt-knowledge'],True,'本次私注']
    assert lesson(843) == dict(slot='svAt-exercise',open=True,detail=True,focused=True,hit=True,ring=True,row=True)
    assert lesson(867) == ['#K01','我的学院','',['svAt-exercise','svAt-knowledge']]
    assert lesson(870) == ['#K01',1] and lesson(871) == ['#M01',False,True]


def study_returns(study, packets):
    baseline = [f'{p}/{q}' for p,q in values(packets['baseline']['score'],*RATES)]
    assert study(487) == study(506) == baseline
    assert study(488) == study(492) == [0,False,1]
    packet = packets['withdraw']
    assert study(489) == [packet['snapshot'],f"第 {packet['epoch']} 代",'7 个窗口，6 个合格','资格未定']
    assert study(490) == study(493) == ['#M07',[*[f'{p}/{q}' for p,q in values(packet['score'],*RATES)],'−1/3']]
    assert study(491) == ['b、c、d、e、f','FG-02、FG-03、FG-04、FG-05','b、c、d、f、g','2/3','1/1']
    assert study(495) == study(498) == study(499) == study(500) == [
        7,'命令根 m1 · 实启 25:40','命令根 m2 · 实启 25:13 · 到齐 25:55',False]
    assert study(496) == study(501) == ['命令根 m1 · 实启 25:40 · 到齐 26:22',0]
    assert study(503) == [*study(507),'相隔 42 秒','不能证明是否经过渡口']
    assert study(507) == ['26:22 到齐东门内侧','比交接晚 22 秒','比破口晚 12 秒']
    assert study(504) == ['F','E08.arrive',True] and study(505) == [True,True,False]
    batch = ['#M07',['1/3','1/3','1/2'],['FG-03/A'],['03 改近路','只看反例','按局'],True]
    for i,slot,dst,prior,j,last in [(508,'knowledge','K01',[],511,516),
            (517,'report','M06',['knowledge'],520,525),(526,'plan','B01',['plan'],529,532),
            (533,'branch','B01',['report'],538,541),(542,'exercise','K04',[],546,549)]:
        assert study(i) == study(last) == batch and study(last-1) is True
        assert study(i+1) == prior and study(i+2) == ['#'+dst,True,False]
        for k in range(j,last-1,2):
            assert study(k) == [['svAt-'+slot]+[True]*7,sorted({slot,*prior}),'']
            assert study(k+1) == batch
    assert study(536) == ['west@3','n1@1 · 拟启 1522000 毫秒','西坡 2 倍']
    assert study(537) == ['#B02','1522','西坡 2 倍']


def arrival_view(trial, report, proof, packets):
    claims = {r['claim']:r for r in table(N/'09F-claims.csv')}
    for i, ref in [(9474,'F411.1'),(9485,'F413.1'),(9552,'F412.2')]:
        c = claims[ref]
        title,text,_,refs = report(i)
        assert title.endswith(c['unit']+' · '+ref)
        assert text == c['segment'] and refs == c['support'].split()
    assert report(9476)[3] == report(9480)[0] == proof and report(9480)[-1] == 'E08.arrive'
    assert report(9498)[0] == ['C1.plan',*proof[2:5],'1560000 毫秒含等']
    assert report(9499)[1] == ['mrAtom','E06.a']
    assert report(9540)[0] == ['E08.journey','同一任务的途中记录','不提供途经点']
    assert report(9545) == ['25:12 · 抵达 A 决策端',['E06.d'],False]
    assert report(9551) == '比交接晚 22 秒 · 1582000 − 1560000 ＝ 22000 毫秒'
    assert report(9553) == '比破口晚 12 秒 · 1582000 − 1570000 ＝ 12000 毫秒'
    def dual(i):
        first,second = trial(i)
        assert first == second and first[1] == []
        return first[0]
    full = ['26:22',proof[4],'晚交接 22 秒','晚破口 12 秒','实隔 42 秒']
    assert dual(564) == full+['C3.arrival',proof[2],'渡口 · 仅为手选场景']
    assert dual(565) == ['E08.order','E08.accept','E08.start','E08.arrive','1540000','1582000']
    assert dual(566) == ['未取地点',*full[2:4]] and dual(567) == [full[0],*full[3:]]
    assert dual(568) == ['F411.1','F412.2','12 秒'] and dual(569) == ['F411.1','F413.1','22 秒']
    assert dual(570) == dual(574) == ['最迟 25:18','余 6 秒']
    assert dual(571) == dual(575) == ['原时限讲解暂停']
    assert dual(572) == ['25:10','25:12','时龄 2000 毫秒']
    assert dual(573) == ['有效首报','25:12','时龄停用'] and dual(576) == ['25:10','时龄停用']
    assert dual(577) == ['25:40','26:00'] and dual(578) == ['四项登记缺件']
    assert dual(579) == dual(632) == full
    assert dual(583) == ['命令根 m1','25:40'] and dual(584) == ['F409.4']
    assert dual(587) == [full[2],full[4]]
    for i in (581,*range(590,631,6)):
        assert dual(i) == ['25:40','26:00'] and dual(i+1) == ['25:40']
        approved = 585 if i == 581 else i+2
        assert trial(approved) is True and dual(approved+1) == ['25:40']
        assert dual(588 if i == 581 else i+4) == full
    assert dual(633) == ['旧引文已停用','F413.1'] and dual(634) == ['F411.1','四骑于 26:22 抵达东门内侧。']
    assert trial(635) == ['E08.arrive','true']
    withdrawn = packets['withdraw']
    rates = [f'{p}/{q}' for p,q in values(withdrawn['score'],*RATES)]
    assert trial(636) == [withdrawn['snapshot'],*rates,'−1/3'] and trial(637) == [True,False]


def product(fact, packets, routes):
    proof = destination(fact)
    state = module(P/'13A-state.py')
    detail = state['v']
    a = detail['A']
    t = a | detail['Tdiff']
    assert (a['question'],a['slot'],a['build'],a['clock']) == values(fact,'question','actor','build','clock')
    assert list(a['versions'].values()) == fact['revisions']
    assert a['selection'] == [s+'@1' for s in fact['members']]
    assert a['ref']['id'] == 'E08' and a['field'] == 'arrived' and t['field'] == 'started'
    assert (t['at'],a['at']) == values(fact['after'],'started_ms','arrived_ms')
    guards = dict.fromkeys(detail['guards'],True)
    exact = state['exact']
    assert exact(a,a,guards) == 'RESTORE' and exact(t,t,guards) == 'RESTORE'
    assert exact(t,t | {'field':'accepted'},guards) == 'STALE'
    assert exact(t,t | {'field':'issued'},guards) == 'STALE'
    assert exact(a,a,guards,3,4) == 'STALE' and exact(a,a,guards,4,4) == 'RESTORE'
    for k in guards:
        assert exact(a,a | {'build':'G2'},guards | {k:False}) == 'UNAVAILABLE'
    expected = module(P/'13B1-research.py')
    for name, packet in packets.items():
        expected['check_packet'](packet)
        readings = packet['rows']
        obs = {}
        for row in readings:
            original = expected['BASE'][row['source']]
            given = original | {'receipt':row['receipt_ms'],'free':row['free_ms'],'order_covered':row['scan']}
            reading = expected['observe'](given)
            assert reading == values(row,'eligible','adopt','on_time')
            obs[row['source']] = reading
        assert expected['scores'](obs) == list(values(packet['score'],*RATES))
    def displayed(name, route='outer'):
        items = {r['source']: values(r,'eligible','adopt','on_time') for r in packets[name]['rows']}
        exact_d = expected['BASE']['d']
        assert values(exact_d,'match','route','start','arrival') == ('FG-03','outer',1518000,1560000)
        items['d'] = expected['observe'](exact_d | {'route':route})
        return [f'{p}/{q}' for p,q in expected['scores'](items)]
    # An unknown travel time is a local variant, not a signed removal of match 05.
    without_time = {k:expected['observe'](v | {'travel':None} if k=='f' else v)
                    for k,v in expected['BASE'].items()}
    assert without_time['f'] == (None,'na',True) and len(without_time) == 7
    assert not any(r['source']=='f' for r in packets['omit5']['rows'])
    missing_rate = [f'{p}/{q}' for p,q in expected['scores'](without_time)]
    assert missing_rate == displayed('omit5') == ['4/5','3/4','2/5']
    # No browser. Select individual ACTUAL values from both archived viewports.
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    index = module(P/'13C1-check.py')
    h = sha(P/'index.html')
    assert h == 'f30aca5907b97132b2c91c06f9c2ff1460fa8e0bf85a7596d4abb86ab3ef7a14'
    mapping = table(P/'13C1-index.csv')
    questions = {r['id']:r for r in table(P/'acceptance.csv')}
    for width in (390,1440):
        logs = {}
        def page(role):
            record = load(P/f'visits/{role}-{width}.json')
            logs[role] = record['results']
            assert values(record,'status','offline','role','width','version','errors') == (0,True,role,width,h,[])
            assert record['runner'] == sha(P/'checks/run.cjs')
            assert record['suite'] == sha(P/f'checks/{role}.cjs')
            def observed(i):
                row = record['results'][i-1]
                assert row['kind'] == 'check'
                if role == 'owner' and 233 <= i <= 245:
                    view = [1440,900] if width == 1440 and i == 233 else [390,844]
                    assert row['viewport'] == ([844,390] if i in (234,237,240,243) else view)
                else:
                    assert row['viewport'][0] == width
                line, = [m for m in mapping if values(m,'验例','宽度','检查作者') == (
                    row['id'],str(width),role)]
                assert line['HTML摘要'] == h and i in index['terms'](line['操作前后记录号'])
                assert index['key'](row['actual']) == index['key'](row['expected'])
                question = questions[row['id']]
                assert question['level'] == '操作'
                assert values(line,'题','所经页','观察目标') == values(question,'family','pages','expect')
                assert line['结果原件'] == f'visits/{role}-{width}.json'
                return row['actual']
            return observed
        trip, plan, study, owner, wiki, trial = map(page,['journey','plan','study','owner','wiki','trial'])
        report = page('report')
        assert report(204) == fact['prior']['evidence']
        assert report(223) == 'E06.d · A决策端'
        assert report(224)[2] == '有效收报1512'
        assert report(226) == ['第 04 章 · 04c · F404.4', ['mrAtom', 'E06.d']]
        def seen(i):
            snapshot = plan(i)
            assert snapshot['leaks'] == []
            return snapshot['seen']
        assert trip(5) == trip(42) == ['M04','四骑抵达东门内侧','26:22','G1','晚22秒','晚12秒','E08.arrive']
        assert trip(6) == ['E08.arrive','F'] and trip(21) == ['K02','25:18','G1']
        assert trip(31) == ['B02','拟启超4秒','初始余量+6秒']
        assert trip(34) == ['B02',True] and trip(43) == trip(6)
        assert trip(46) == ['B02','G2','最迟启动25:10','初始余量-2秒']
        assert trip(48) == ['M04','25:40','G1']
        assert all(logs['journey'][i-1]['focus'] == ['SELECT','m-event','mPick','选择事件']
                   for i in (42,43,44,48,49))
        assert trip(73) == trip(94) == [0,0] and trip(75) == ['K02','25:18'] and trip(96) == ['B01','预置版1']
        assert trip(10) == ['W02','84','42秒'] and trip(13) == ['W03','25:18',True]
        assert trip(16) == ['K02','25:12','25:18'] and trip(19) == ['K01','29:18','30:03','30:00']
        assert trip(44) == 1 and trip(49) == 'E08.start'
        score = packets['baseline']['score']
        assert study(4) == [f'{p}/{q}' for p,q in values(score,*RATES)]
        assert study(17)[6:10] == ['待补','缺到齐反馈','是','未知']
        assert study(18)[6:10] == ['1561000 毫秒','+1000 毫秒','未知','否']
        assert study(65)[5:10] == ['1518000 毫秒 · 近路','1560000 毫秒','0 毫秒','否','是']
        assert study(66)[5:10] == ['1518000 毫秒 · 外路','1560000 毫秒','0 毫秒','是','是']
        assert study(103) == study(104) == ['#M01',False,0]
        assert study(97)[4:10] == ['缺耗时 · 资格待核','1540000 毫秒 · 近路','1558000 毫秒','−2000 毫秒','不计','是']
        assert study(269) == study(270) == study(272) == missing_rate
        assert study(271) == ['独立近路仍可核','+2/3'] and study(284) == ['+2/3']
        assert study(274) == ['05/A','FG-05/A','近路','早到 2 秒','资格待核']
        assert study(275) == ['#M07',study(100)] and study(276) == displayed('baseline')
        assert study(107) == ['#M07',True,['03 改近路','只看反例','按局'],['FG-03/A'],['0/1','0/1','1/1']]
        assert study(109) == [[],False]
        assert study(140) == ['#M07',True,['03 路径未知','只看反例','按局'],[],['不可算','不可算','1/1']]
        assert study(141) == ['只展开 0 / 1 窗','缺实启路线','这批没有这两类反例']
        assert study(156) == [displayed('baseline'),True,False]
        for i, rates in [(211,displayed('baseline')),(242,displayed('baseline',None)),
                         (256,displayed('baseline','short')),(282,displayed('omit5'))]:
            assert study(i) == study(i+1) == study(i+3) == rates
            assert [logs['study'][k-1]['route'] for k in (i,i+1,i+3)] == ['#M07','#K02','#M07']
        assert study(289) == study(290) == displayed('regrant')
        assert study(281) == ['#M01',False,0] and study(286) is study(287) is False
        assert study(288) == [packets['regrant']['snapshot']]
        assert study(111)[-1] == study(117)[-1] == study(107)[-1]
        assert study(127)[-1] == study(140)[-1] and study(119) == study(125) == [[],False]
        c = packets['baseline']['rows'][2]
        assert owner(109) == owner(110) == [c['match']+'/B','命令根 '+c['root'],
            f"{c['start_ms']} 毫秒 · 外路", f"{c['arrival_ms']} 毫秒"]
        assert trip(27) == ['B02','当前拟启25:18','压线到达']
        for i, delta, when in [(4,'1 毫秒',1560001),(6,'4 秒',1564000)]:
            assert seen(i) == ['拟启超 '+delta,'初始余量 +6 秒','期限后路况未知']
            assert f'{when} 毫秒' in seen(i+1)
        assert seen(14) == seen(17) == ['早于可动 4 秒','最早可动 25:22','初始余量 −4 秒']
        assert seen(15) == seen(18) == ['拟启超 4 秒','初始余量 −4 秒']
        assert plan(122) == [['25:22','G1 · 84'],'西坡 2 倍',1] and seen(123)[-1] == '条件到达 26:04'
        assert plan(159) == ['E08.arrive','F','post']
        assert seen(19) == ['首次可动待核','最迟启动 25:18','初始余量 待核']
        assert seen(20)[1] == '初始余量 0 秒' and seen(21)[1] == '初始余量 −0.001 秒'
        assert trial(15)[1][0] == ['另提缺证题']
        assert trial(17) == [['算术最迟 25:18 · 余量未定']]*2
        assert trial(490) == [True,False] and trial(491)[0] == 'FG01-withdraw@1'
        assert trial(494) == trial(495) == trial(498) == ['K02',True,False,0]
        assert trial(496) is True and trial(499) == ['26:22','12 秒']
        assert trip(37) == ['B02','尚未带入原题条件']
        assert trip(40) == ['B02','最迟启动25:10','初始余量-2秒']
        assert wiki(318) == ['最迟 25:10',f"初始已迟 {-routes['G2'][2]} 毫秒"]
        assert wiki(319) == [] and wiki(321) == ['最迟 25:18',f"初始余量 ＋{routes['G1'][2]} 毫秒"]
        assert trial(537) == [True,True,False]
        for i, page_id in [(533,'W03'),(535,'W02'),(543,'M06'),(545,'B02'),(547,'K02'),(555,'K02'),(558,'K02')]:
            assert trial(i) == [page_id,True,False,0]
        assert trial(550) == trial(486) == ['M04','26:22','22 秒','12 秒']
        assert trial(553) == ['M07',True] and trial(556) == 0 and trial(559) == ['K02',True,True]
        assert trial(389) == [True,True,'K02']
        assert trial(395) == trial(397) == [['当前内容不可用','重新核验身份'],0,'','当前内容不可用 · 帝国学院',0]
        assert trial(399) == ['M01',True,0]
        arrival_view(trial,report,proof,packets)
        study_returns(study,packets)
        recovery(width,logs,page,owner,index,trial,report)
        print('13  已归档实走抽核',width,' '.join(logs),h)


def isolation(packets):
    # One instance, alternating domains. Do not reload between examples.
    interface = module(P/'interface-check.py')
    c, q, x, api = values(interface,'c','q','x','a')
    raw = load(SOURCE/'10/0001/out/scenarios.json')
    ec = load(N/'economy.json')
    saved = deepcopy(packets)
    n = raw['near']
    F = Fraction
    left, right = n['orders']
    assert len(left) == len(right) == 4 and sum(a != b for a,b in zip(left,right)) == 1
    assert n['xy'] == [[10,20,100,100],[60,80,200,200]]  # both normalized offsets 1/5
    phase = abs(F(*n['phases'][0])-F(*n['phases'][1]))
    cases = []
    for events, entry, target in [(['B','A'],False,F(9,50)),(['destroy','rebuild'],False,F(77,400)),
                                   (['destroy','rebuild'],True,F(9,50))]:
        counts = [(len(set(r['eligible']) & set(r['inside'])),len(set(r['eligible'])))
                  for r in raw['garrison']]
        assert counts == [(1,4),(2,4),(2,5),(0,4)]
        if 'rebuild' in events and not entry:
            counts[1] = (1,4)  # b1's evidence cannot place b2 inside.
        curve = sum(abs(F(*p)-F(o)) for p,o in zip(counts,n['other'])) / 4
        parts = [F(1,4),phase,F(1,5),curve]
        assert sum(v*F(w) for v,w in zip(parts,n['weights'])) == target
        result = counts,parts,target,target<=F(n['tau'])
        assert c['near'](c['roster'](events,new_entry=entry)) == result
        cases.append((events,entry,result))
    interface['budget']()
    interface['position']()
    interface['receipt_cases']()
    interface['handoff']()
    assert api['rules']() == 42000
    q['check_reentry']()
    decision = interface['load']('13D1-decision')
    decision['replay_order']()
    print('D10  资料、移动和驻入六种次序，另核 13D1-qa 三种次序及回执')
    key, body = q['state']['write']['key'], q['body']
    assert body['target'] == dict(id='R1',kind='Report',revision=1) and body['chapter'] == 2
    for wrong in ({'kind':'Plan'},{'id':''},{'revision':True}):
        bad = body | {'target':body['target'] | wrong}
        assert q['replay'](key,bad,False) == 'UNAVAILABLE'
        assert q['replay'](key,bad) == 'INVALID' and q['replay'](key,body) == 'receipt'
    req = x['n23'](1)
    for wrong in (None, dict(value=True,unit='ms')):
        bad = req | {'budget':[wrong,req['budget'][1]]}
        assert api['budget_decision'](bad,req,True,False) == 'INVALID'
        reject, accepted = x['run']([['submit',1,bad],['submit',1,req]])
        assert reject['reply'] == {'state':'INVALID'} and reject['audit']['accepted'] == 0
        assert accepted['reply']['state'] == '已校验' and accepted['audit']['accepted'] == 1
    for full in (True,False):
        for t, (events,entry,result) in zip((99999,110000,110001), cases if full else reversed(cases)):
            rows = c['changed'](5,start=t,work_closed=full)
            if t < 100000:
                for denied in ('reader','source'):
                    c['receive'](rows,403,denied=denied)
                c['receive'](rows,409)
            else:
                c['receive'](rows,200)
                rate = (2,2) if t == 110000 else ((1,2) if full else (1,1))
                assert c['rates'](c['expansion'](rows,c['second'])) == (rate,(2,3))
            assert c['near'](c['roster'](events,new_entry=entry)) == result
            assert decision['garrison'](events,add_entry=entry)[2] == result[2]
            assert c['ec'] == ec and c['old'] == raw and packets == saved
            assert c['ferry'] == saved['baseline']
    c['receive'](c['changed'](5,delivered=146001),410,old=True)
    c['receive'](ec['rows'],200,old=True)
    print('D08/D09  同进程两轮交替，驻入换主、重建、重入与 EC-06 实启隔离')


def main():
    if not __debug__ or len(sys.argv) != 1:
        raise SystemExit('python3 -IBS delivery/ferry.py')
    assert Path(os.environ.get('AOE13_INPUT',P)).resolve() == P
    module(D/'proof/pack.py')['audit']('13',H)
    a, fact, ready = review()
    packages = studies(seven(a,fact))
    module(K/'11D-trial.py')['compare']()
    routes = rules(ready, fact['prior']['deadline_ms'])
    assert routes['G1'][0] == fact['prior']['travel_ms']
    knowledge(fact,packages,routes)
    product(fact,packages,routes)
    isolation(packages)
    print('T107 A0–A5 合成演算与指定原件相符。未运行浏览器、服务或实战。')


if __name__ == '__main__':
    main()
