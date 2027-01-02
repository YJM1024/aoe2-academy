"""009 T107 round 3. Offline B0–B4, D08–D10. No service or browser."""
import csv
import hashlib
import json
import os
import runpy
from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

D = Path(__file__).resolve().parents[1]
P = D / '13-product'
INPUT = D / '09-ai-review/economy.json'


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(actual, expected, label):
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise AssertionError((label, actual, expected))


def table(path):
    with path.open(encoding='utf-8', newline='') as src:
        return list(csv.DictReader(src))


runpy.run_path(str(D/'proof/pack.py'))['audit'](
    '13', '78921dfd59817195662f39f3a236e08c5bd5eed0225a78cbc9b8d68c449f0f71')
single = runpy.run_path(str(D / '09-ai-review/cases.py'))['economic']
wire = runpy.run_path(str(D / '10-cross-match/receipts.py'))
study = wire['R']
rules = runpy.run_path(str(D / '12-wiki-data/12B.py'))['ec']


def ledger(p, deposit):
    # Entire authorized teaching exercise. Personal projection is checked separately.
    cash = p['wood'] - p['held']
    if deposit in (None, p['decision']):
        return [cash, cash + p['deposit']]
    return [cash + (p['deposit'] if deposit < p['decision'] else 0)] * 2


def qualify(p, deposit, slots):
    money = ledger(p, deposit)
    net = [x - p['price'] for x in money]
    a, b = p['research_ms']
    t = p['decision']
    # Enumerate finishes of predecessors. Training has its own exclusive tail.
    ready = [t + p['build_ms'], t + a, (t if slots == 2 else t + a) + b]
    finish = max(ready) + p['train_ms']
    limit = p['deadline'] - p['train_ms'] - p['build_ms']
    denied = []
    if net[1] < 0:
        denied.append('shortfall')
    if finish > p['deadline']:
        denied.append('too_late')
    eligible = False if denied else (True if net[0] >= 0 else None)
    check(rules(p, deposit, slots), dict(available=money, finish_ms=finish,
          eligible=eligible, latest_start=limit), '12B.ec')
    return net, finish, limit, eligible, denied


def evaluate(p, row):
    net, finish, limit, eligible, why = qualify(p, row['deposit_ms'], row['slots'])
    amount = net[0] if net[0] == net[1] else None
    if amount is None:
        why.append('deposit_unordered')
    start, delivery = row['start'], row['delivered']
    on_time = None if delivery is None else delivery <= p['deadline']
    action = 'na'
    if eligible:
        if start is not None and p['decision'] <= start <= limit:
            action = 'yes'
        elif row['work_closed']:
            action = 'no'
        else:
            action = 'unknown'
            why.append('start_gap')
        if delivery is None:
            why.append('delivery_gap')
    game = row['game']
    result = dict(match=game, actor='X', slot=1, source='e', window=1, build='EC1', fact='EF1',
                  free_wood_less_price=amount, earliest_ms=finish, build_limit_ms=limit,
                  decision_ms=p['decision'], deadline_ms=p['deadline'], order_ms=row['order'],
                  start_ms=start, arrival_ms=delivery, slots=row['slots'], eligible=eligible,
                  adopt=action, on_time=on_time, reasons=why,
                  refs=['economy.json#plan', f'economy.json#rows[game={game}]'])
    check(study['economy']['one'](p, row), result, ('10', game))
    return result


def roster(rows):
    eligible = [r for r in rows if r['eligible'] is True]

    def names(test):
        return [r['match'][-2:] for r in eligible if test(r)]

    members = [names(lambda r: True), names(lambda r: r['adopt'] == 'yes'),
               names(lambda r: r['adopt'] != 'unknown'), names(lambda r: r['on_time'] is True),
               names(lambda r: r['on_time'] is not None)]
    return members, [f'{len(members[i])}/{len(members[i+1])}' if members[i+1] else '—'
                     for i in (1, 3)]


def scenarios(src, data):
    p, raw = src['plan'], src['rows']
    base = [evaluate(p, v) for v in raw]
    # 09 is a fixed six-game demonstration. Variants use 10, 12 and 13 instead.
    for v,r in zip(raw,base):
        keys = ('free_wood_less_price','earliest_ms','eligible','adopt','on_time')
        check(single(p,v),[r[k] for k in keys],('09',v['game']))
    check(base, data['rows'], 'R-EC exact membership and refs')
    for bad, error in [(base + base[:1], 'duplicate'),
                       (base[:4] + [dict(base[4], adopt='yes'), base[5]], 'adoption')]:
        try:
            study['audit'](bad, data['score'])
        except ValueError as issue:
            check(str(issue), error, 'corrupt roster')
        else:
            raise AssertionError(('accepted corrupt roster',error))
    members, rates = roster(base)
    check(members, [['01','05','06'], ['01'], ['01','06'], ['01','05'], ['01','05','06']], 'B0')
    check(rates, ['1/2', '2/3'], 'B0')
    check(p['latest_start'], base[0]['build_limit_ms'], 'limit')
    print('B0 ER1', members, rates)
    for when, balance, eligible in [(100001, [-20,-20], False), (100000, [-20,10], None),
                                    (99000, [10,10], True)]:
        check(qualify(p, when, 2)[:4], [balance, 140000, 110000, eligible], 'B1')
    for prior, expected in [(True, 90), (False, 60)]:
        check(rules(p, 100000, 2, prior)['available'], [expected]*2, 'B1 same tick with order')
    print('B1 100001 / unordered / 99000', '-20 / {-20,+10} / +10')
    for work, due in [(35000,145000), (35001,145001), (36000,146000)]:
        # Compare eligibility only. Any endpoints in these vectors remain EF1 observations.
        plan = dict(p, research_ms=[p['research_ms'][0], work])
        alt = [evaluate(plan, v) for v in raw]
        check([r['earliest_ms'] for r in alt], [due,due,due+20000,due,due,due], 'B2')
        check([r['arrival_ms'] for r in alt], [r['arrival_ms'] for r in base], 'B2 keep EF1')
        check(alt[3]['free_wood_less_price'], None, 'B2 retain gap')
        if due > p['deadline']:
            check(roster(alt), [[[]]*5, ['—', '—']], 'B2 no denominators')
            assert all('too_late' in r['reasons'] and r['eligible'] is False for r in alt)
            assert 'deposit_unordered' in alt[3]['reasons']
        else:
            check(roster(alt), roster(base), 'B2 inclusive')
            check(alt[3]['eligible'], None, 'B2 at deadline')
        print('B2', work, due, due+20000, roster(alt)[1])
    check(study['economy']['cohort'](src, 'ER2')['rows'], alt, 'simulation')
    for when, slots, reasons in [(100001,1,['shortfall','too_late']), (99000,1,['too_late']),
                                  (99000,2,[])]:
        check(qualify(p, when, slots)[4], reasons, 'B3')
    for start, adoption in [(110000,'yes'), (110001,'no')]:
        check(evaluate(p, dict(raw[5], start=start))['adopt'], adoption, 'closed action')
    check(evaluate(p, dict(raw[5], work_closed=False))['adopt'], 'unknown', 'open action')
    check(roster(base[:4] + [evaluate(p, dict(raw[4], delivered=None)), base[5]])[1],
          ['1/2','1/2'], '05 no endpoint')
    return base, alt


def knowledge(rows, raw):
    # These textual checks bind the independent recomputation to the named teaching passage only.
    folder = D / '11-knowledge'
    ports = {r['端口']: (r['输入'], r['知识协作']) for r in table(folder / '11C3-X07.csv')}
    check([ports['X08.'+k] for k in ('a.1','a.2','b.1')],
          [['P09.4','k2.funding'], ['P03.2','k2.orders'], ['P09.3','k3.benefit']], 'X08')
    part = (folder / '11C3-X07.md').read_text(encoding='utf-8').split('**EC1 扩线。**')[1].split('**双设施并行。**')[0]
    names, rates = roster(rows)
    for term in ('EF1 和 ER1', 'EC-' + '、'.join(names[0]) + ' 通过', '05 有令无实启覆盖',
                 '余额有 60 和 90 两解', '已知采用 ' + rates[0], '按时 ' + rates[1],
                 'ER2 推演没有合格分母', '05 交付不能补实启'):
        assert term in part, term
    series = raw[0]['net_delta_wood']
    check(series, [-60,10,-5,20], 'EC-01 only')
    first = next(i for i,n in enumerate(series) if n >= 0)
    last_run = next(i for i in range(len(series)) if min(series[i:]) >= 0)
    check([first*10, last_run*10], [10,30], 'observed points only')
    print('11C3-X07 / X08.a.1,a.2,b.1', series, 'first / suffix (s)', first*10, last_run*10)


def dependencies():
    # Independent permission assumptions. This is an expected invalidation set, not a server.
    edges = dict(cash={'ledger','match'}, schedule={'duration','match'}, eligible={'cash','schedule'},
                 lesson={'eligible'}, private={'eligible'}, rates={'eligible','action','result','study'},
                 comparison={'rates','alternate'}, contrast={'comparison_ledger','match'},
                 origin={'cash'}, actual={'action','result','match'})
    for sink in ('list','share','export','cache','history','late'):
        edges[sink] = {'rates'}
    def affected(cut):
        unavailable = set(cut)
        while True:
            previous = set(unavailable)
            unavailable.update(key for key, deps in edges.items() if deps & previous)
            if previous == unavailable:
                return sorted(unavailable & edges.keys())

    common = 'eligible lesson private rates comparison list share export cache history late'
    check(affected({'match'}), sorted(edges), 'B4 complete loss')
    for source, stopped in [('duration', common+' schedule'), ('ledger', common+' cash origin'),
                            ('comparison_ledger','contrast'), ('alternate','comparison'),
                            ('study','rates comparison list share export cache history late')]:
        check(affected({source}), sorted(stopped.split()), source)
    print('B3+B4 projected cuts', 'duration', affected({'duration'}), 'ledger', affected({'ledger'}))


def cases():
    d = study['dat']()
    requests, grants = d['cases'], d['grants']
    read = wire['research']
    replies = {}
    book = {}
    for name, item in requests.items():
        q = item['request']
        if q['study'] == 'R-EC':
            answer = read(q, grants[item['given']], book)
            check(answer, item['response'], name)
            replies[name] = answer
    check(len(replies), 9, 'study/1 vectors')
    check([replies[k]['code'] for k in ('expansion','pay_early','pay_late','pay_tie')],
          ['PARTIAL','OK','OK','PARTIAL'], 'registered access')
    for key, credit in [('pay_early','credited'), ('pay_late','not_credited'), ('pay_tie','pending')]:
        prefix = replies[key]['data']
        check(prefix['credit'], credit, key)
        fields = 'decision deadline wood held price research_ms build_ms train_ms'
        if credit == 'credited':
            fields += ' deposit credited_at'
        check(sorted(prefix['plan']), sorted(fields.split()), key)
        assert not {'order','start','delivered','net_delta_wood'} & prefix.keys()
    base = replies['expansion']['data']
    check(base['limits'], ['teaching','descriptive','start_gap','no_spend_receipt'], 'limits')
    check([base[k] for k in ('study','rev','snapshot','method','rule','branch')],
          ['R-EC','V1','Econ-1','ec-compare/1','ER1','observed'], 'registered source')
    print('study/1', {k:v['status'] for k,v in replies.items()})
    return requests, grants, book, base


def revoke(src, requests, grants, book):
    read = wire['research']
    group = requests['expansion']['request']
    prefix = requests['pay_early']['request']
    editor, pupil = grants['ec'], grants['lesson']
    saved = deepcopy(book)
    selected = tuple((v['game'], study['EC_FIELDS']) for v in src['rows'])
    revision = study['ec_revision'](src, selected)
    changed = deepcopy(src)
    changed['plan']['research_ms'][1] = 36000
    check(study['confirm_ec'](changed, selected, revision), 409, 'mixed rules')
    changed = deepcopy(src)
    changed['rows'][0]['start'] += 1
    check(study['confirm_ec'](changed, selected, revision), 410, 'valid replacement')
    check(study['verified_economy'](changed)[0]['score'], requests['expansion']['response']['data']['score'],
          'same rates do not restore the old read')
    changed = deepcopy(src)
    changed['rows'][0]['net_delta_wood'][0] += 1
    check(study['confirm_ec'](changed, selected, revision), 200, 'contrast is separate')

    def deny(q, auth):
        reply = read(q, auth, book)
        check([reply[k] for k in ('status','code','snapshot','data')],
              [403,'DENIED',None,None], 'lost or stale')
        assert book == saved

    row = study['ec_grant']['rows']['EC-01']
    for column in ('result','prefix'):
        original = row[column]
        try:
            row[column] = False
            deny(group, editor)
            deny(dict(group, rev='wrong'), editor)
            if column == 'result':
                check(read(prefix, pupil, book), requests['pay_early']['response'], 'independent')
            else:
                deny(prefix, pupil)
                deny(dict(prefix, key='retry'), pupil)
        finally:
            row[column] = original
    for q, auth in ((prefix,pupil), (group,editor)):
        fresh = dict(auth, epoch=auth['epoch']+1)
        deny(q, fresh)
        new = read(dict(q, key=q['key']+'.fresh'), fresh, {})
        check(new['status'], 200, 'restored')
        check(new['data']['epoch'], fresh['epoch'], 'new epoch')
        check(new['data'].get('rows',new['data'].get('plan')),
              (requests['expansion']['response']['data']['rows'] if q == group else
               requests['pay_early']['response']['data']['plan']), 'reread')
    assert saved == book
    print('B4 study/1 409 mixed, 410 stale, 403 no data, 200 fresh prefix and group')


def matrix(base, alt=None):
    def visible(x):
        return str(x) if x is not None else '未证'
    result = []
    for i, r in enumerate(base):
        amount = r['free_wood_less_price']
        balance = '−20 或 +10' if amount is None else f'{amount:+d}'.replace('-', '−')
        verdict = ('合格' if r['eligible'] else '同刻缺序' if r['eligible'] is None else
                   '资金不足' if 'shortfall' in r['reasons'] else '时间否决')
        cells = [r['match'], balance, str(r['earliest_ms']), verdict,
                 visible(r['start_ms']), visible(r['arrival_ms'])]
        if alt:
            cells.append(str(alt[i]['earliest_ms']) + ' · 时间否决')
        result.append(cells)
    return result


def visit(width, raw, base, alt):
    v = load(P / 'visits' / f'economy-{width}.json')
    check([v[k] for k in ('role','offline','width','status','errors','version','suite')],
          ['economy',True,width,0,[],digest(P/'index.html'),digest(P/'checks/economy.cjs')], 'receipt')
    events = v['results']
    tests = [r for r in events if r['kind'] == 'check' and r['id'] in ('AC060','AC061')]
    check(len(tests), 231, 'scope')
    index = table(P/'13C1-index.csv')
    acceptance = table(P/'acceptance.csv')
    for item in table(P/'cases.csv'):
        ac = item['验例']
        if ac not in ('AC060','AC061'):
            continue
        test = acceptance[int(item['原题行'])-2]
        check([test['id'],test['level'],test['pages']],[ac,'操作',item['涉及页']],ac)
        entries = [index[int(n)-2] for n in item['操作索引行'].split()]
        row, = [x for x in entries if x['宽度']==str(width)]
        check([row['验例'],row['所经页'],row['HTML摘要'],row['结果原件'],int(row['逐值核对数'])],
              [ac,test['pages'],v['version'],f'visits/economy-{width}.json',
               sum(e['id']==ac for e in tests)], 'case / walk')
    linked = [r for r in table(P/'13D1-proof.csv') if r['验例'] in ('AC060','AC061')
              and r['结果文件']==f'economy-{width}.json']
    keys = {r['实读'] for r in linked}
    check((len(keys),len(linked)),[31,31],'reverse index')
    points = table(P/'13D1-points.csv')
    point_refs = {p['点编号']:set(p['实读'].split()) & keys for p in points}
    check([sum(map(bool,point_refs.values())),sum(map(len,point_refs.values()))],[22,87],'linked points')
    for r in linked:
        assert set(r['引用点'].split()) == {k for k,refs in point_refs.items() if r['实读'] in refs}
        event = events[int(r['实读'].split('#')[1])-1]
        check([r['验例'],r['判读项'],r['页面或面板所在路由'],json.loads(r['结果值'])],
              [event['id'],event['label'],event['route'],event['actual']],r['实读'])
    for r in tests:
        check(r['viewport'], [width,v['height']], r['label'])
        check(r['actual'], r['expected'], r['label'])

    def seen(i, page):
        r = events[i-1]
        ac = 'AC060' if i < 170 or i >= 369 else 'AC061'
        check([r['id'],r['kind'],r['route']], [ac,'check','#'+page], i)
        return r['actual']

    def verify(i, page, *values):
        check(seen(i, page), [page,list(values),[]], i)

    origin = ['EC-01','01:40.000·支付点','99000已先入30木','可用90木，计划付后余10木']
    for n in (72,114,327,360,374,403,406,418):
        verify(n,'M04',*origin)
    verify(75,'M05','没有实际扣款回执','预留未扣20木',origin[-1])
    verify(78,'M05','wood80','held20','credited99000','price80')
    verify(82,'W03','最早140000','余5000毫秒','最晚实启110000')
    verify(85,'W03','research_ms20000、30000','build_ms25000','train_ms10000','deadline145000')
    verify(92,'K02','可用90木','最早140000','另查扩建实启和首件交付')
    verify(96,'B02','到账100001','可用60木，缺20木','不能发出可执行排程')
    verify(102,'B02','缺20木','超15000毫秒')
    verify(105,'B02','余10木','超15000毫秒')
    verify(108,'B02','资金先后待核')
    verify(111,'B02','第二研究36000','最早146000','超1000毫秒','最早140000')
    keys = 'order start building_done tech_done first_work delivered'.split()
    for i, key in enumerate(keys):
        verify(121+7*i,'M04',key+str(raw[0][key]),'work_closedtrue')
    verify(160,'B02','10秒+10木','20秒−5木','30秒+20木','不能签投资回收')
    verify(167,'M04','原字段start','01:41.000·101000')
    rates = ['采用1/2·按期2/3','合格01、05、06','01/01、06','01、05/01、05、06']
    verify(170,'M07',*rates)
    check(seen(172,'M07'), matrix(base), 'roster')
    verify(179,'M04','EC-04','同刻顺序待核','余额待核')
    verify(187,'W04',*rates,'采用—·按期—','六局时间均否决','EC-05·X席原件')
    check(seen(189,'W04'), matrix(base, alt), 'ER2')
    verify(191,'K02',*rates,'采用—·按期—','同刻先后仍待核')
    check(seen(197,'W04'), matrix(base), 'back to ER1')
    verify(199,'M04','EC-05','实启覆盖不全','原字段start','扩建下令·101000')
    verify(203,'M04','EC-05','02:23.000·143000','原字段delivered','首件按期')
    verify(208,'M04','EC-06','原字段start','111000','110000')
    verify(211,'M04','EC-06','首件迟交','不能由此推断')
    for n in (221,257,292):
        verify(n,'M04',*origin,'X席本人','信号e·窗1','游戏时间100000')
    for n in (228,264,299,352,363):
        verify(n,'M04','EC-02','01:40.000·支付点','截至支付点未入账','可用60木，按计划还缺20木')
    verify(369,'M04','首件开工·130000','建筑完工·126000','交付结论已撤回')
    verify(371,'M04','交付结论已撤回')
    for n in (379,385,389,394,399):
        verify(n,'M07','当前内容不可用')
    verify(410,'M04','原字段delivered','首件按期')
    verify(413,'M07','EC-01·X席原件',*rates)
    print('13 AC060+061 archived', width, 'checks', len(tests),'links 31 × 22 with 87 references')


def row_consistent(row, p):
    """Independent D08 predicate for the authorized exercise. Do not run on a prefix."""
    if not {'order','start','work_closed','delivered'} <= row.keys() or type(row['work_closed']) is not bool:
        return False
    t = p['decision']
    same_line = [row.get(k) for k in ('building_done','first_work','delivered')]
    points = [x for x in [t,row['order'],row['start'],*same_line] if x is not None]
    tech = row.get('tech_done')
    if not all(type(x) is int for x in points):
        return False
    if any(a > b for a,b in zip(points,points[1:])):
        return False
    if tech is not None and (type(tech) is not int or tech < t or
                             any(tech > x for x in same_line[1:] if x is not None)):
        return False
    latest = p['deadline'] - p['train_ms'] - p['build_ms']
    empty = row['work_closed'] and row['start'] is None
    return not (empty and any(x <= latest for x in same_line if x is not None))


def observation(doc, current, expected):
    valid = all(row_consistent(r, doc['plan']) for r in doc['rows'])
    check(valid, expected is not None, 'D08 independent verdict')
    if not valid:
        for second in (30000,36000):
            try:
                current['expansion'](doc['rows'], second)
            except ValueError:
                continue
            raise AssertionError('invalid observation gave a table')
        return None
    rows = [evaluate(doc['plan'], r) for r in doc['rows']]
    keys = 'match free_wood_less_price earliest_ms eligible start_ms arrival_ms adopt on_time'.split()
    actual = current['expansion'](doc['rows'], 30000)
    check(actual, [[r[k] for k in keys] for r in rows], '13 vs 09/10/12')
    check(roster(rows)[1], [expected, '2/3'], 'D08 two independent denominators')
    check(current['rates'](actual), [[int(i) for i in expected.split('/')],[2,3]], '13 rates')
    return rows


def receive_variants(src, requests, grants, current):
    read = wire['research']
    editor = grants['ec']
    original = requests['expansion']
    q = original['request']
    ledger0 = {}
    check(read(q, editor, ledger0), original['response'], 'baseline receipt')
    prefix = dict(q, key='editor06', body=dict(view='prefix', match='EC-06'))
    before = read(prefix, editor, ledger0)
    check([before['status'],before['data']['plan']['credited_at']], [200,98000], 'editor 06')
    assert not {'rows','score','start','delivered','work_closed'} & before['data'].keys()
    check(read(prefix, grants['lesson'], {})['status'], 403, '06 outside pupil prefix')
    env = study['read'].__globals__
    counts = {403:0,409:0,410:0,200:0}

    def trial(index, expected, **change):
        doc = deepcopy(src)
        doc['rows'][index].update(change)
        rows = observation(doc, current, expected)
        with patch.dict(env, sample=lambda: doc):
            check(read(prefix, editor, deepcopy(ledger0)), before, 'no work evidence in prefix')
            for fresh in (False,True):
                request = dict(q, key='fresh.EC') if fresh else q
                for loss in ('reader','source',None):
                    ledger = deepcopy(ledger0)
                    source = deepcopy(study['ec_grant'])
                    if loss == 'source':
                        source['rows'][doc['rows'][index]['game']]['action'] = False
                    actor = dict(editor,rights=['prefix']) if loss == 'reader' else editor
                    with patch.dict(env, ec_grant=source):
                        reply = read(request, actor, ledger)
                    status = (403 if loss else 409 if rows is None else
                              410 if not fresh and doc != src else 200)
                    counts[status] += 1
                    check(reply['status'], status, ('D08',index,change,loss,fresh))
                    if status == 200:
                        data = reply['data']
                        check(data['rows'], rows, 'observer')
                        for metric in ('adoption','appearance','arrival'):
                            fraction = '2/3' if metric == 'arrival' else expected
                            check(data['score'][metric], list(map(int,fraction.split('/'))), metric)
                        assert len(ledger) == len(ledger0)+int(fresh)
                    else:
                        check([reply['data'],reply['snapshot']], [None,None], 'no partial disclosure')
                        assert ledger == ledger0
        check(read(q, editor, deepcopy(ledger0)), original['response'], 'restored original')

    for closed in (True, False):
        for at in (99998,99999,100000,110000,110001,111000,None):
            expected = (None if at in (99998,99999) else '2/2' if at in (100000,110000)
                        else '1/2' if closed else '1/1')
            trial(5, expected, start=at, work_closed=closed)
        for field in ('building_done','first_work','delivered','tech_done'):
            for at in (109999,110000,110001):
                conflict = closed and field != 'tech_done' and at <= 110000
                trial(4, None if conflict else '1/3' if closed else '1/2',
                      work_closed=closed, **{field:at})
    trial(5, '1/2', delivered=146001)
    trial(5, None, order=100002, start=100001)
    trial(1, None, tech_done=99999)
    trial(0, None, first_work=None, tech_done=140001)
    trial(5, None, start=True)
    print('D08 43 independent inputs, 2 keys × 3 grants', counts)


def continuity(src, current):
    """D09. Independent four-point distance for the original equal-length, one-edit pair."""
    raw = load(D.parents[1]/'outputs/design-pilot/kpx-01/10/0001/out/scenarios.json')
    n = raw['near']
    first, second = n['orders']
    assert len(first) == len(second) and sum(a != b for a,b in zip(first,second)) == 1
    phase_a, phase_b = [F(*v) for v in n['phases']]
    xy = [(F(x,w),F(y,h)) for x,y,w,h in n['xy']]
    dx, dy = [abs(a-b) for a,b in zip(*xy)]
    assert dx == dy  # normalized RMS distance for these two coordinates only
    fixed = [F(1,len(first)), abs(phase_a-phase_b), dx]
    cases = [((),False,F(9,50)), (('B','A'),False,F(9,50)), (('B',),False,F(29,150)),
             (('destroy','rebuild'),False,F(77,400)), (('destroy','rebuild'),True,F(9,50))]
    original = current['expansion'](src['rows'],30000)
    for events, enters, want in cases:
        rows = deepcopy(raw['garrison'])
        for point in rows[1:]:
            if events == ('B',):
                point['eligible'].remove('b1')
            elif 'rebuild' in events:
                point['eligible'][point['eligible'].index('b1')] = 'b2'
        if enters:
            rows[1]['inside'].append('b2')
        counts = [(len(set(r['inside']) & set(r['eligible'])),len(set(r['eligible']))) for r in rows]
        gap = sum(abs(F(*count)-F(compare)) for count,compare in zip(counts,n['other']))/4
        total = sum(w*p for w,p in zip(map(F,n['weights']),fixed+[gap]))
        assert total == want
        def compare():
            actual = current['near'](current['roster'](events, new_entry=enters))
            assert actual == (counts,fixed+[gap],total,total <= F(n['tau']))
        compare()
        bad = deepcopy(src)
        bad['rows'][5]['start'] = 99999
        observation(bad,current,None)
        edited = deepcopy(src)
        edited['rows'][5].update(start=110001,work_closed=False)
        observation(edited,current,'1/1')
        compare()
        check(current['expansion'](src['rows'],30000), original, 'D09 original')
    missing = deepcopy(raw['garrison'])
    missing[1]['inside'] = None
    assert current['near'](missing) is None
    check(current['old']['garrison'],raw['garrison'],'D09 unchanged roster')
    print('D09 alternating source and EC', [str(c[2]) for c in cases])


def isolated_inputs(ports):
    x, api, qa = (ports[k] for k in ('x','a','q'))
    valid = load(D/'11-knowledge/11A1.json')['request']
    check(x['n23'](1),valid,'11 original task')
    for prior in (False,True):
        start = [['analyse',1]] if prior else []
        tests = [(True,'INVALID'), (-1,'INVALID'), (2**63,'INVALID'),
                 (61,'KEY_CONFLICT' if prior else 'INVALID'), (60,'已校验')]
        for value, state in tests:
            changed = deepcopy(valid)
            changed['budget'][0]['value'] = value
            for wrong in (True,False):
                body = dict(changed, targets=['Option/outer@2']) if wrong else changed
                expected = 'UNAVAILABLE' if wrong else state
                check(api['budget_decision'](body, valid, True, prior), expected, 'D09 API')
                reply = x['run'](start+[['submit',1,body]])[-1]
                check(reply['reply']['state'],expected,'D09 N23')
                check(reply['audit']['accepted'],int(prior or expected=='已校验'),'D09 no second write')
    send = load(P/'13D1-api-cases.json')['S02']['send']
    body, key = send['body'], send['key']
    check(body,qa['body'],'S02 original request')
    for fields in (dict(kind='Plan'),dict(id=''),dict(revision=True)):
        change = dict(body,target=dict(body['target'],**fields))
        check([qa['replay'](key,change,access) for access in (False,True)],
              ['UNAVAILABLE','INVALID'],'S02 target')
    check([qa['replay'](key,dict(body,chapter=4)), qa['replay']('q2',body),
           qa['replay'](key,body)], ['KEY_CONFLICT','STALE','receipt'], 'S02 recovery')
    print('D09 20 N23 checks, 9 S02 checks')


def inventory(src, ports, decision):
    """Recompute both credit possibilities before deciding the eligibility of any row."""
    current = ports['c']
    raw, p = src['rows'], src['plan']
    columns = 'match free_wood_less_price earliest_ms eligible start_ms arrival_ms adopt on_time'.split()
    vectors = [
        (69, [-31,-1], [0,6,0], [None,None]),
        (70, [-30, 0], [3,2,1], [[1,2],[2,3]]),
        (99, [ -1,29], [3,2,1], [[1,2],[2,3]]),
        (100,[  0,30], [5,1,0], [[1,3],[2,3]]),
        (80, [-20,10], [3,2,1], [[1,2],[2,3]])]
    origin = current['expansion'](raw,30000)
    for stock, bounds, counts, rates in vectors:
        variant = dict(p, wood=stock)
        for time in (100000, None):
            rows = deepcopy(raw)
            rows[3]['deposit_ms'] = time
            check(current['funds'](variant,time), bounds, '04 credit bounds')
            registered = study['verified_economy'](dict(src, plan=variant, rows=rows))[0]
            entry = registered['rows'][3]
            assert entry['free_wood_less_price'] is None and 'deposit_unordered' in entry['reasons']
            check([sum(r['eligible'] is flag for r in registered['rows']) for flag in (True,False,None)],
                  counts, 'complete observation')
            for second in (30000,35000,35001,36000):
                durations = [p['research_ms'][0], second]
                observations = [evaluate(dict(variant,research_ms=durations),r) for r in rows]
                represented = current['expansion'](rows,second,plan=variant)
                check(represented, [[r[k] for k in columns] for r in observations], 'inventory × time')
                result = rates if second <= 35000 else [None,None]
                check(current['rates'](represented), result, 'inventory × time denominators')
                analytical = decision['ec_inventory'](durations,rows,stock)
                check(decision['measure'](analytical)[0], [result[0],*result], 'adopt, appear, deliver')
                check([r[5] for r in represented], [r['delivered'] for r in raw], 'retained facts')
                check(current['display'](represented[3], plan=variant)[1],
                      ' 或 '.join((f'+{x}' if x>0 else str(x).replace('-', '−')) for x in bounds),
                      '04 payment display')
                if second == 30000:
                    check(observations, registered['rows'], '10 white-listed rows')
                    if stock == 100:
                        check(roster(observations)[0],
                              [['01','02','04','05','06'],['01'],['01','02','06'],
                               ['01','05'],['01','05','06']], 'denominators at 100')
        check(current['expansion'](raw,30000), origin, '80 wood recovery')
        print('stock',stock,bounds,counts,rates)
    # A zero possible deposit fixes the balance but cannot establish event order.
    zero = dict(p,wood=100,deposit=0)
    exact = study['verified_economy'](dict(src,plan=zero))[0]['rows'][3]
    check([exact['eligible'],exact['free_wood_less_price'],'deposit_unordered' in exact['reasons']],
          [True,0,True], 'zero receipt')
    for change in (dict(deadline=150000),dict(price=79),dict(train_ms=9999),
                   *(dict(research_ms=[20000,t]) for t in (35000,35001,36000))):
        altered = dict(src,plan=dict(p,**change))
        check(ports['q']['inspect_ec'](altered),409,'registered terms')
        for second in (30000,36000):
            try:
                current['expansion'](raw,second,plan=altered['plan'])
            except ValueError:
                continue
            raise AssertionError(('accepted changed ER1 terms',change))
    check(current['expansion'](raw,30000), origin, 'registered terms recovery')


def restricted_reads(src, requests, grants):
    """Current registered lesson 01/02/04 can never inherit editing rights."""
    editor = grants['ec']
    pupil = grants['lesson']
    read = wire['research']
    names = ('pay_early','pay_late','pay_tie','expansion')
    book = {}
    for k in names:
        case = requests[k]
        check(read(case['request'],grants[case['given']],book),case['response'],k)
    env = study['read'].__globals__

    def contract(reply, status):
        check(reply['status'],status,'09 work record')
        if status != 200:
            assert reply['snapshot'] is reply['data'] is None

    wire['validation_order'](study['dat'](),contract)

    def retry(k, status, auth=None, fresh=False):
        case = requests[k]
        grant = auth if auth is not None else grants[case['given']]
        ledger = deepcopy(book)
        q = dict(case['request'], key='renew.'+k) if fresh else case['request']
        result = read(q,grant,ledger)
        check(result['status'],status,(k,'read scope'))
        if status != 200:
            assert ledger == book and result['snapshot'] is result['data'] is None
        elif not fresh:
            check(result,case['response'],'unchanged visible content')
        return result

    # 04 unseen amount changes, 01 visible amount changes, 02 still outside the window.
    with patch.dict(env,sample=lambda: dict(src,plan=dict(src['plan'],deposit=31))):
        for name, status in zip(names,(410,200,200,410)):
            retry(name,status)
    # Authorized evidence correction and revocation follow different paths.
    gap = deepcopy(src)
    gap['rows'][4]['delivered'] = None
    with patch.dict(env,sample=lambda:gap):
        retry('expansion',410)
        updated = retry('expansion',200,fresh=True)['data']
        check(roster(updated['rows'])[1],['1/2','1/2'],'05 correction')
    denied = deepcopy(study['ec_grant'])
    denied['rows']['EC-05']['result'] = False
    with patch.dict(env,ec_grant=denied):
        retry('expansion',403)
        retry('expansion',403,fresh=True)
        retry('pay_early',200)
    # Original credit no longer established, old key unusable, reproject with a separate key.
    for at in (None,100000,100001):
        original = src['rows'][0]
        doc = dict(src,rows=[dict(original,deposit_ms=at),*src['rows'][1:]])
        with patch.dict(env,sample=lambda:doc):
            retry('pay_early',410)
            pending = retry('pay_early',200,fresh=True)['data']
            check(pending['credit'],'not_credited' if at==100001 else 'pending','classroom')
            assert not {'deposit','credited_at'} & pending['plan'].keys()
            retry('expansion',410)
    # An authorized prefix must remain available even without any work fields.
    heads = [dict((k,r[k]) for k in ('game','slots','deposit_ms')) for r in src['rows']]
    with patch.dict(env,sample=lambda:dict(src,rows=heads)):
        for name in names[:3]:
            retry(name,200)
        retry('expansion',409)
    for change in ({'latest_start':90000},{'deadline':150000},{'research_ms':[20000,35001]}):
        with patch.dict(env,sample=lambda:dict(src,plan=dict(src['plan'],**change))):
            for name in ('pay_early','expansion'):
                retry(name,200 if 'latest_start' in change else 409)
    for side in ('issuer','receiver'):
        amended = deepcopy(study['ec_grant'])
        if side == 'issuer':
            amended['rows']['EC-04']['prefix'] = False
        recipient = pupil if side == 'issuer' else dict(pupil,matches=['EC-01','EC-02'])
        with patch.dict(env,ec_grant=amended):
            retry('pay_tie',403,recipient)
            retry('pay_tie',403,recipient,fresh=True)
            retry('pay_early',200,recipient)
            retry('expansion',403 if side=='issuer' else 200,editor)
    # Regrant with a new generation cannot play a previous key.
    fresh = dict(pupil,epoch=pupil['epoch']+1)
    retry('pay_tie',403,fresh)
    check(retry('pay_tie',200,fresh,True)['data']['credit'],'pending','still no order')
    retry('expansion',200)
    print('R-EC classroom prefix 01/02/04, withheld fields and renewal OK')


def reentry(src, ports, decision):
    """D10. Alternate pure teaching examples. The G1 erratum cannot sign EC rules."""
    current = ports['c']
    issue = load(P/'13D1-api-cases.json')['S04']['native']
    case = next(t['request'] for t in load(D/'12-wiki-data/12F-cases.json')
                if t['request']['request']=='open-first')
    condition = issue['condition']
    scope = case['scopes'][condition['side']]
    assert condition['origin'] == case['request'] and scope['build']['id'] == condition['build'] == 'G1'
    assert scope['build']['id'] != src['build'] and issue['field'] == '/layouts/G1/outer_u'
    a,b = load(D/'10-cross-match/10C.json')['rows'][:2]

    def data():
        original = decision['wiki_hits']('s1')
        check([r['id'] for r in original],['t1','u2'],'G2 scout')
        original[0]['revision'] = True
        check(decision['wiki_hits']('s1')[:1],decision['wiki_hits']('s2'),'G2 filter')
        check(decision['wiki_hits']('s2')[0]['revision'],1,'copy')

    def motion():
        for at, execution in ((14000,19),(14001,14),(30000,4)):
            changed = dict(b,c2=dict(b['c2'],at=at))
            assert current['movement'](a,changed)[0] == [F(1,25),F(execution,100)]
        assert b['c2']['at']==30000

    def occupant():
        assert decision['garrison'](('B',))[2] == F(29,150)
        assert decision['garrison'](('B','A'))[2] == F(9,50)

    def rebuilt():
        steps = ('destroy','rebuild')
        assert decision['garrison'](steps)[2] == F(77,400)
        assert decision['garrison'](steps,add_entry=True)[2] == F(9,50)

    baseline = current['expansion'](src['rows'],30000)
    originals = [decision[k] for k in ('wiki_ports','economy','station','nearby','early')]
    snapshot = deepcopy(originals)
    for order in permutations((data,motion,occupant,rebuilt)):
        for job in order:
            job()
            check(current['rates'](current['expansion'](src['rows'],35001)),[None,None],'scenario')
            check(current['expansion'](src['rows'],30000),baseline,'recover economics')
            check(originals,snapshot,'unchanged other subjects')
    print('D10 24 call orders, G1 scope separate from EC1')


def classroom(width):
    """Independent lesson vectors, not an EC teaching grant."""
    log = load(P/'visits'/f'lesson-{width}.json')
    check([log[k] for k in ('role','width','version','suite','offline','status','errors')],
          ['lesson',width,digest(P/'index.html'),digest(P/'checks/lesson.cjs'),True,0,[]],'lesson')
    def item(n, page, ac):
        event = log['results'][n-1]
        check([event['id'],event['kind'],event['route'],event['viewport'][0]],
              [ac,'check','#'+page,width],n)
        check(event['actual'],event['expected'],n)
        return event['actual']
    error = dict(focus=True,invalid=True,linked=True,alert='alert',live='assertive',
                 visible='请填写 0 至 100 之间的整数信心', pending=0)
    check(item(755,'K04','AC080'),error,755)
    check(item(757,'K04','AC080'),[True,'101'],757)
    check(item(771,'K04','AC080'),[0,0],771)
    approved = item(772,'K04','AC080')
    assert '信心 100%' in approved['actual'] and not approved['leaks']
    check(item(810,'M04','AC080'),dict(actual=['当前内容不可用'],leaks=[]),810)
    check(item(811,'M04','AC080'),[0,0,0],811)
    check(item(813,'K04','AC080'),['','',0],813)
    check(item(33,'K05','AC082'),dict(actual=['仍在等待确认','已锁 1/2 房'],leaks=[]),33)
    for n in (815,819):
        check(item(n,'K05','AC082'),error,n)
    for n in (817,820,825):
        check(item(n,'K05','AC082'),[0,0],n)
    for n in (818,826):
        check(item(n,'K05','AC082'),['',''],n)
    check(item(824,'K05','AC082'),dict(actual=['已锁 1/2 房','原答 1/2 份'],leaks=[]),824)
    print('K04/K05 independent classroom checks',width)


def main():
    check(digest(INPUT), '3abff9fe2d874106e2b3bd50eebfa02f04189aaa73a00e18e3c1a79bd21f1e48', '09')
    src = load(INPUT)
    requests, grants, book, data = cases()
    base, alt = scenarios(src, data)
    knowledge(base, src['rows'])
    dependencies()
    revoke(src, requests, grants, book)
    with patch.dict(os.environ, AOE13_INPUT=str(P)):
        ports = runpy.run_path(str(P/'interface-check.py'))
        decision = ports['load']('13D1-decision')
    inventory(src, ports, decision)
    restricted_reads(src, requests, grants)
    receive_variants(src, requests, grants, ports['c'])
    isolated_inputs(ports)
    continuity(src, ports['c'])
    reentry(src, ports, decision)
    for width in (390,1440):
        visit(width, src['rows'], base, alt)
        classroom(width)
    check(src, load(INPUT), 'original unchanged')


if __name__ == '__main__':
    main()
