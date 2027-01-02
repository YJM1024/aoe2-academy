"""009 r1 T047 · 离线题解。无网络、真实发布、随机数或旧程序调用。"""
import csv
import json
import runpy
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
W = HERE.parents[2] / 'outputs/design-pilot/kpx-01/12/0002/out'
PROTOCOL = W.parents[2] / 'source/docs/architecture/cross-match/cases.md'


def check(condition, why):
    if not condition:
        raise ValueError(why)


def encoded(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':'),
                      allow_nan=False).encode()


def digest(obj):
    return sha256(encoded(obj)).hexdigest()


def integer(n):
    return type(n) is int and n >= 0


# 路线课堂的量纲范围。授权代次和索引水位另有协议。
ROUTE_MAX, ROUTE_MIN = 2**63 - 1, -(2**63)


def measure(n, minimum=0):
    return type(n) is int and minimum <= n <= ROUTE_MAX


@lru_cache(None)
def module(name):
    return runpy.run_path(str(HERE / ('12' + name + '.py')))


def source():
    return json.loads((W / 'fixture.json').read_text(encoding='utf-8'))


def duration(r, distance, *, extra_ms=0):
    """重算可送审的整件。非法原值拒收，最终耗时越界则无可交付值。"""
    check(measure(distance,1), 'distance')
    fixed = dict(rounding='ceil_ms', endpoint='inclusive', party=4,
                 motion='same_speed_clear_outer', short_only_if_clear=True)
    check(type(r) is dict and set(r) == fixed.keys() | {'speed_u_per_s','preparation_ms'}
          and all(type(r[k]) is type(v) and r[k] == v for k,v in fixed.items())
          and measure(r['speed_u_per_s'],1) and measure(r['preparation_ms'])
          and measure(extra_ms), 'unknown conditions')
    speed = r['speed_u_per_s']
    total = (1000 * distance + speed - 1) // speed + r['preparation_ms'] + extra_ms
    return total if measure(total,1) else None


WINDOWS = ('FG-01/A','FG-02/A','FG-02/B','FG-03/A','FG-04/A','FG-05/A','FG-06/A')
FIRST = WINDOWS[0]
HISTORICAL = {'bookA':None, 'bookB':6000, 'bookC':6001}


def _document(book, extra, members, universal):
    selector = ['G1','standard','outer','*' if universal else FIRST]
    entries = [] if extra is None else [{'selector':selector, 'additional_ms':extra}]
    return dict(schema=1, origin=book, study='R-FERRY', build='G1', package='standard',
                route='outer', window=[0,None], members=list(members), entries=entries,
                complete=True, unit='ms', purpose='eligibility', authority='class-7')


# 旧稿固定的完整内容与原有 Ref 一一对应。新编书号只是出处别名。
LOCKED = {name:_document(name, delta, [FIRST], False) for name,delta in HISTORICAL.items()}
LOCKED['unchanged'] = _document('unchanged', None, WINDOWS[1:], False)


def _ref(doc):
    name = doc['origin']
    if name in LOCKED and encoded(doc) == encoded(LOCKED[name]):
        return 'Recording/' + name + '@1'
    return 'Recording/' + name + '-' + digest(doc) + '@1'


def book_document(extra_ms, book, *, all_windows=False, shared=False):
    check(extra_ms is None or measure(extra_ms), 'extra')
    check(type(shared) is bool and type(all_windows) is bool
          and isinstance(book,str) and book and book != 'unchanged'
          and all(c.isalnum() or c in '_.-' for c in book), 'book')
    check(HISTORICAL.get(book,extra_ms) == extra_ms, 'different bytes for fixed book')
    check(not all_windows or extra_ms is not None, 'missing exception')
    return _document(book, extra_ms, WINDOWS if shared or all_windows else [FIRST], all_windows)


def book_ref(extra_ms, book, *, all_windows=False, shared=False):
    return _ref(book_document(extra_ms, book, all_windows=all_windows, shared=shared))


def v1():
    """冻结原定义的版本。标签另按每行的读取许可选取。"""
    text = PROTOCOL.read_text(encoding='utf-8').splitlines()
    check(len(text)>6 and sha256(text[6].encode()).hexdigest()
          == '495884a48feb5f5af07ca26db05cce075e360029fca0a0d041d888b8dd82bdf6',
          'unverified protocol')
    return 'Recording/R-FERRY-V1-' + digest(text[6]) + '@1'


def action_read(key, purpose, definition, mark, window, selection):
    """签本次选择所用的标签、原口径、时间窗、补证和授权边。无权未扫单列。"""
    support = {'key':key, 'adopt':mark, 'definition':definition}
    if definition:
        source_ref = 'Recording/choice-' + digest(support) + '@1'
        hits, role = 1, '原始'
    else:
        source_ref = 'AccessGrant/no-lookup-' + digest([key,purpose,selection]) + '@1'
        hits, role = 1, '权限'  # 一条禁止决定，未扫描选择字段。
    rec = dict(input=source_ref, port='R-FERRY', purpose=purpose, protocol=definition,
               protocol_locator='cases.md#7' if definition else None,
               locator=f'opportunities.csv#{WINDOWS.index(key)+2}:adopt' if definition else None,
               selector=selection, window=[window[0],window[1]+1], role=role, hits=hits,
               point_ms=None, precision_ms=1, clock='relative-D-ms', authority='class-7')
    return dict(rec,fingerprint=digest(rec))


def opportunity_specs(extra_ms, book, ready_ms, shared, all_windows, *, protocol=True, withdrawn=()):
    """生成扫描计划。shared 改物理分区，all_windows 改适用域。"""
    f = source()
    check(ready_ms is None or measure(ready_ms), 'ready')
    check(type(protocol) is bool, 'invalid evidence')
    hidden = set(withdrawn) if not isinstance(withdrawn,str) else {withdrawn}
    check(hidden <= set(WINDOWS), 'unknown choice')
    protocol_ref = v1() if protocol else None
    primary = book_document(extra_ms,book,shared=shared,all_windows=all_windows)
    rules = f['rules']
    base = duration(rules, f['layouts']['G1']['outer_u'])
    check(base is not None and rules['preparation_ms'] == 0, 'invalid original')
    specs = {}
    with (W / 'opportunities.csv').open(encoding='utf-8', newline='') as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            key = raw['match'] + '/' + raw['opportunity']
            check(key not in specs and raw['study'] == 'R-FERRY' and raw['build'] == 'G1'
                  and int(raw['outer_s']) * 1000 == base, 'membership or units')
            doc = primary if key in primary['members'] else LOCKED['unchanged']
            check(key in doc['members'], 'incomplete coverage')
            scan = dict(input=_ref(doc), port='exception', source_digest=digest(doc),
                        selector=['G1','standard','outer',key], window=doc['window'][:],
                        entries=deepcopy(doc['entries']), complete=doc['complete'])
            ready = int(raw['ready_rel_s']) * 1000
            if key == FIRST:
                check(ready == f['match']['ready_ms'] - f['match']['deadline_ms'], 'clock alignment')
                ready = None if ready_ms is None else ready_ms - f['match']['deadline_ms']
            usable = protocol and key not in hidden
            if not usable:
                raw = dict(raw,adopt='unknown',reason='unavailable')
            specs[key] = {'raw': raw, 'ready_rel_ms': ready, 'line': line, 'scan': scan,
                          'protocol':protocol_ref if usable else None,
                          'withheld':(['protocol'] if not protocol else []) +
                                     (['choice'] if key in hidden else []),
                          'deadline_ms':f['match']['deadline_ms'] if key == FIRST else None,
                          'family': 'M.G1.outer', 'rule': rules, 'base': base,
                          'permission': 'class-7', 'method': 'eligibility-2'}
    check(tuple(sorted(specs)) == WINDOWS, 'incomplete opportunity source')
    return specs


def recompute(spec):
    raw, scan = spec['raw'], spec['scan']
    check(scan['complete'] is True and raw['adopt'] in ('yes', 'no', 'unknown'), 'incomplete')
    matches = [e for e in scan['entries'] if e['selector'] in
               (scan['selector'], scan['selector'][:3] + ['*'])]
    check(len(matches) < 2, 'conflicting exceptions')
    check(measure(spec['base'],1) and all(measure(e['additional_ms']) for e in matches), 'time')
    travel = spec['base'] + sum(e['additional_ms'] for e in matches)
    if not measure(travel,1):
        travel = None
    ready = spec['ready_rel_ms']
    margin = None if travel is None or ready is None else -ready - travel
    gap = {}
    if travel is None:
        gap['gap'] = 'duration_out_of_range'
    elif margin is not None and not measure(margin,ROUTE_MIN):
        gap['gap'] = 'margin_out_of_range'
        margin = None
    arrived = int(raw['arrive_rel_s']) * 1000 if raw['arrive_rel_s'] else None
    eligible = None if travel is None or ready is None else ready <= -travel
    selected = raw['adopt']
    late = None if arrived is None else arrived > 0
    original = [int(raw['ready_rel_s'])*1000, -spec['base']]
    key = raw['match'] + '/' + raw['opportunity']
    frozen = action_read(key, 'frozen', spec['protocol'], selected, original,
                         [raw['study'],raw['build'],key,'outer','original-safe-period',
                          spec['line'],spec['withheld']])
    deadline = spec['deadline_ms']
    return dict(travel_ms=travel, margin_ms=margin, eligible=eligible, adopt=selected,
                latest_ms=None if deadline is None or travel is None else deadline-travel,
                latest_rel_ms=None if travel is None else -travel,
                ready_rel_ms=ready, original_window=original, **gap,
                choice66=frozen,
                arrived_rel_ms=arrived, late=late, reason=raw['reason'],
                match=raw['match'], evidence=['opportunities.csv#' + str(spec['line'])
                 + ':ready_rel_s,outer_s,arrive_rel_s', 'M.G1.outer', 'M.R']
                 + ([frozen['protocol_locator'],frozen['locator']] if frozen['protocol'] else [])
                 + ([scan['input'] + '#1'] if matches else []),
                dep66=dict(input=scan['input'], port=scan['port'], selector=scan['selector'],
                           source_digest=scan['source_digest'],
                           window=scan['window'], hits=len(matches), fingerprint=digest(scan),
                           role='原始' if matches else '负查询'),
                trace=digest(spec))


def aggregate(rows):
    choices, adopted, counter, matches = [], [], [], {}
    for key in sorted(rows):
        row = rows[key]
        if row['eligible'] is not True:
            continue
        status = row['adopt']
        matches.setdefault(row['match'], []).append(status)
        if status != 'unknown':
            choices.append(key)
        if status == 'yes':
            adopted.append(key)
            if row['late'] is True:
                counter.append(key)
    present = sorted(m for m, a in matches.items() if 'yes' in a)
    known = sorted(m for m, a in matches.items() if 'yes' in a or 'unknown' not in a)
    unknown = sorted(k for k,r in rows.items() if r['eligible'] is None)
    return dict(rows=rows, choices=choices, selected=adopted, known=known, present=present,
                **({'unknown_eligibility':unknown} if unknown else {}),
                counter=counter, adopt=[len(adopted), len(choices)],
                occurrence=[len(present), len(known)], dependencies={k: digest(v) for k, v in rows.items()})


def compare(part, full):
    missing = sorted(set(full['rows']) - set(part['rows']))
    extra = sorted(set(part['rows']) - set(full['rows']))
    changed = sorted(k for k in set(part['rows']) & set(full['rows'])
                     if encoded(part['rows'][k]) != encoded(full['rows'][k]))
    groups = sorted(k for k in (set(part) | set(full)) - {'rows'}
                    if k not in full or k not in part or encoded(part[k]) != encoded(full[k]))
    check(not (missing or extra or changed or groups),
          f'hold: missing={missing}, extra={extra}, rows={changed}, aggregate={groups}')


def study(extra_ms=None, book='bookA', old=None, ready_ms=1512000, shared=False, *,
          all_windows=False, protocol=True, withdrawn=()):
    """局部演算用逐分区扫描计划查交。全量另算，连同引用和零命中比较。"""
    if not isinstance(withdrawn,str):
        withdrawn = tuple(withdrawn)
    specs = opportunity_specs(extra_ms, book, ready_ms, shared, all_windows,
                              protocol=protocol, withdrawn=withdrawn)
    if old is None:
        return aggregate({k: recompute(s) for k, s in specs.items()})
    rows = {}
    for k, spec in specs.items():
        prev = old['rows'].get(k)
        # 授权、水位、成员、方法、未命中时的原目录均需相同才能复用。
        if (prev and prev.get('trace') == digest(spec)
                and old.get('dependencies', {}).get(k) == digest(prev)):
            rows[k] = deepcopy(prev)
        else:
            rows[k] = recompute(spec)
    result = aggregate(rows)
    compare(result, study(extra_ms, book, None, ready_ms, shared, all_windows=all_windows,
                          protocol=protocol,withdrawn=withdrawn))
    return result


def changed(a, b):
    return sorted(k for k in set(a['rows']) | set(b['rows'])
                  if a['rows'].get(k) != b['rows'].get(k))


def classify(rows, field):
    """固定新资格。先逐窗分三类，再对每局的独立机会作存在判断。"""
    labels = {k:r[field] for k,r in rows.items() if r['eligible']}
    groups = {}
    for key, status in labels.items():
        groups.setdefault(key.split('/')[0],set()).add(status)
    by_game = {g:'yes' if 'yes' in statuses else 'unknown' if 'unknown' in statuses
               else 'no' for g,statuses in groups.items()}

    def counts(pop):
        yes = sorted(k for k in pop if pop[k]=='yes')
        known = sorted(k for k in pop if pop[k]!='unknown')
        unknown = sorted(set(pop)-set(known))
        interval = ([[len(yes),len(pop)],[len(yes)+len(unknown),len(pop)]] if pop else None)
        return yes,known,unknown,[len(yes),len(known)],interval

    selected,choices,unknown,adopt,bounds = counts(labels)
    present,known,unknown_games,occurrence,game_bounds = counts(by_game)
    return dict(selected=selected,choices=choices,unknown=unknown,adopt=adopt,bounds=bounds,
                present=present,known=known,unknown_games=unknown_games,occurrence=occurrence,
                game_bounds=game_bounds, counter=[k for k in selected if rows[k]['late'] is True],
                dependencies={k:digest(['R-FERRY-subwindow-1',field,r['basis'],
                              r['reads']['qualification'],
                              r['reads']['frozen' if field=='original' else 'revised']])
                              for k,r in rows.items()})


def exact_read(key, point, original, revoked):
    """独立补证表，仅查原安全时段中的同一任务。未命中也登记本窗的空分区。"""
    proof = dict(key=key, task='same-outer-start', points=[] if point is None else [point],
                 clock='relative-D-ms', complete=True)
    record = dict(input='Recording/start-'+digest(proof)+'@1', selector=[key,'same-outer-start'],
                  window=[original[0],original[1]+1], point_ms=point, clock=proof['clock'],
                  port='start-proof', role='负查询' if point is None else '原始',
                  hits=int(point is not None), authority='class-7')
    if revoked:
        record.update(input='AccessGrant/blocked-start-'+digest(key)+'@1',
                      role='权限',hits=1,point_ms=None)
    return dict(record,fingerprint=digest(record))


def rejudge(extra_ms=0, *, all_windows=True, exact=None, protocol=True, withdrawn=(), shared=False,
            revoked=()):
    """同任务、同首次可动、启动后附加准备。只重判缩窄的安全窗，不回填旧局。"""
    check(measure(extra_ms), 'extra')
    exact = {} if exact is None else exact
    check(isinstance(exact,dict) and set(exact) <= set(WINDOWS), 'invalid supplement')
    revoked = set(revoked) if not isinstance(revoked,str) else {revoked}
    check(revoked <= set(WINDOWS),'unknown supplement')
    base = study(extra_ms,'trial',all_windows=all_windows,shared=shared,protocol=protocol,
                 withdrawn=withdrawn)
    # 撤回的旧件不读内容。其余均为显式新提交，先检查整批来源可用性再取值。
    for k in sorted(set(exact)-revoked):
        r = base['rows'][k]
        check(r['choice66']['protocol'] is not None and r['adopt']=='yes',
              'incompatible original start: '+k)
    rows = {}
    for k,r in base['rows'].items():
        old, mark, eligible = r['original_window'], r['adopt'], r['eligible']
        selection = r['choice66']
        may_read = selection['protocol'] is not None and k not in revoked
        point = exact.get(k) if may_read and k in exact else None
        if k in exact and k not in revoked:
            check(type(point) is int and mark == 'yes' and old[0] <= point <= old[1],
                  'incompatible original start: '+k)
        current = timely = updated = supplement = None
        if eligible:
            current = [r['ready_rel_ms'],r['latest_rel_ms']]
            check(current[0]==old[0] and current[0] <= current[1] <= old[1], 'not a subwindow')
            timely = mark
            if mark == 'yes':
                supplement = exact_read(k,point,old,k in revoked)
                if point is not None:
                    timely = 'yes' if point <= current[1] else 'no'
                elif current[1] < old[1]:
                    timely = 'unknown'
            selector = [k,'same-outer-start',selection['fingerprint'],r['dep66']['fingerprint'],
                        supplement['fingerprint'] if supplement else None]
            updated = action_read(k,'revised',selection['protocol'],mark,current,selector)
        rows[k] = dict(eligible=eligible,original=mark,timely=timely,window=current,
                       basis=r['trace'],evidence=r['evidence'],
                       original_window=old, exact_ms=point if eligible else None, late=r['late'],
                       arrived_rel_ms=r['arrived_rel_ms'], margin_ms=r['margin_ms'],
                       **({'gap':r['gap']} if 'gap' in r else {}),
                       reads=dict(qualification=r['dep66'],frozen=selection,
                                  supplement=supplement,revised=updated))
    frozen, revised = classify(rows,'original'), classify(rows,'timely')
    check(all(base[n]==frozen[n] for n in ('adopt','occurrence','counter','choices','known')),
          'changed frozen labels')
    result = dict(rows=rows,frozen=frozen,revised=revised)
    if 'unknown_eligibility' in base:
        result['unknown_eligibility'] = base['unknown_eligibility']
    return result


def attempt(fn, message):
    try:
        fn()
    except ValueError as exc:
        check(message in str(exc), f'wrong rejection {exc}')
    else:
        raise AssertionError('missed ' + message)


def test_study():
    initial = study()
    check(initial['choices'] == ['FG-01/A', 'FG-02/A', 'FG-02/B', 'FG-03/A', 'FG-04/A', 'FG-05/A']
          and initial['selected'] == initial['choices'][1:5]
          and initial['known'] == ['FG-01','FG-02','FG-03','FG-04','FG-05']
          and initial['present'] == initial['known'][1:4]
          and initial['rows']['FG-04/A']['late'] is None
          and initial['rows']['FG-06/A']['eligible'] is True
          and initial['rows']['FG-03/A']['late'] is False, 'initial members')
    a = initial['rows']['FG-01/A']
    check(a['dep66']['hits'] == 0 and a['dep66']['role'] == '负查询'
          and a['dep66']['input'] == 'Recording/bookA@1', 'negative read')
    for extra, book in [(0,'book0'),(5999,'book5999'),(6000,'bookB'),(6001,'bookC'),(7001,'book7001')]:
        local = study(extra, book, old=initial)
        row = local['rows']['FG-01/A']
        check(changed(initial, local) == ['FG-01/A'] and row['dep66']['hits'] == 1
              and row['dep66']['input'] == book_ref(extra,book)
              and row['margin_ms'] == 6000 - extra and row['eligible'] == (extra <= 6000)
              and local['adopt'] == [4, 6 if extra <= 6000 else 5]
              and local['occurrence'] == [3, 5 if extra <= 6000 else 4]
              and local['counter'] == ['FG-02/B'], 'exception')
        print(book, row['dep66']['hits'], row['margin_ms'], local['adopt'], local['occurrence'])
    b = study(6000, 'bookB', old=initial)
    c = study(6001, 'bookC', old=b)
    compare(study(old=c), initial)
    shared = study(6001, 'bookC', old=initial, shared=True)
    check(len(changed(initial, shared)) == 7 and shared['adopt'] == [4,5]
          and sum(r['dep66']['hits'] for r in shared['rows'].values()) == 1, 'shared')
    all7 = study(6001, 'all6001', old=shared, all_windows=True)
    check([r['margin_ms'] for r in all7['rows'].values()] == [-1,6999,-2001,1999,11999,999,-1001]
          and all7['adopt'] == all7['occurrence'] == [3,4]
          and all7['choices'] == ['FG-02/A','FG-03/A','FG-04/A','FG-05/A']
          and not all7['counter'] and all7['rows']['FG-02/B']['late'] is True, 'all windows')
    for delta, total in ((7000,4),(7001,3)):
        x = study(delta, 'all'+str(delta), old=all7, all_windows=True)
        check(x['adopt'] == x['occurrence'] == [3,total], 'fifth threshold')
    print('6001 ms, 1 hit in shared book vs all 7:', shared['adopt'], all7['adopt'])
    for tamper in ('scan', 'missing', 'extra', 'aggregate'):
        bad = deepcopy(c)
        if tamper == 'scan':
            bad['rows']['FG-01/A']['dep66'] = b['rows']['FG-01/A']['dep66']
        elif tamper == 'missing':
            del bad['rows']['FG-04/A']
        elif tamper == 'extra':
            bad['rows']['FG-02/C'] = bad['rows']['FG-02/A']
        else:
            bad['counter'] = []
        attempt(lambda: compare(bad, c), 'hold')
    print('bookA→B→C→A, shared partitions, 4 wrong outputs blocked')


def test_grid():
    """从题面取八列，分别核算并对照两个阅读入口和依赖。"""
    doc = (HERE/'12E.md').read_text(encoding='utf-8')
    f = source()
    deadline, ready = f['match']['deadline_ms'], f['match']['ready_ms']
    length, speed = f['layouts']['G1']['outer_u'], f['rules']['speed_u_per_s']
    base = -(-length*1000 // speed) + f['rules']['preparation_ms']
    view, initial = snapshot(), study()
    expected = []
    for title, extra in (('bookA',None),('book0，明定加 0',0),('book5999',5999),
                         ('bookB，加 6000',6000),('bookC，加 6001',6001),('book7001',7001)):
        book = title.split('，')[0]
        cost = base + (extra or 0)
        latest, margin = deadline-cost, deadline-cost-ready
        yes = int(margin >= 0)
        expected.append([title,str(int(extra is not None)),str(cost),str(latest),str(margin),
                         f'4/{5+yes}',f'3/{4+yes}','是' if yes else '否'])
        result = study(extra,book,old=initial)
        r = result['rows'][FIRST]
        scan = r['dep66']
        plan = opportunity_specs(extra,book,ready,False,False)[FIRST]['scan']
        check(scan['input']==book_ref(extra,book) and scan['fingerprint']==digest(plan)
              and scan['hits']==int(extra is not None) and scan['selector'][-1]==FIRST
              and scan['role']==('负查询' if extra is None else '原始')
              and scan['source_digest']==digest(book_document(extra,book))
              and r['choice66']==initial['rows'][FIRST]['choice66']
              and result['adopt']==[4,5+yes] and result['occurrence']==[3,4+yes]
              and result['counter']==['FG-02/B'], 'grid source '+book)
        for when in (ready,latest-1,latest,latest+1,1510000):
            delta = latest-when
            row = study(extra,book,ready_ms=when)['rows'][FIRST]
            team = project(view,when,extra_ms=extra or 0)['team'][A]
            check((row['travel_ms'],row['latest_ms'],row['margin_ms'],row['eligible'])
                  == (team['duration_ms'],team['latest_ms'],team['margin_ms'],team['eligible'])
                  == (cost,latest,delta,delta>=0),'grid time '+book)

    def verify(text):
        observed = [line.strip('|').replace('−','-').split('|')
                    for line in text.splitlines() if line.startswith('|book')]
        check(observed==expected, 'grid mismatch')

    verify(doc)
    for old,new in (('|1510999|','|1508999|'),('|3/4|否|','|3/5|否|'),('|6000|4/6|','|6000|4/5|')):
        attempt(lambda: verify(doc.replace(old,new,1)), 'grid mismatch')
    print('text 6 x 8, study and project 6 x 5, 3 corrupt grids held')


def test_rejudge():
    check((W/'opportunities.csv').read_bytes()==PROTOCOL.with_name('opportunities.csv').read_bytes(),
          'source table drift')
    a, b, third, fourth = WINDOWS[1:5]
    start = rejudge()
    check(start['revised']['adopt']==[4,6] and start['revised']['occurrence']==[3,5]
          and start['revised']['counter']==[b] and start['revised']['unknown']==[WINDOWS[6]]
          and start['rows'][b]['original_window']==[-46000,-42000]
          and start['rows'][b]['arrived_rel_ms']==3000,'original protocol')
    for i,k in enumerate(WINDOWS,2):
        edge = start['rows'][k]['reads']['frozen']
        check(edge['locator']==f'opportunities.csv#{i}:adopt' and edge['protocol_locator']=='cases.md#7'
              and edge['protocol']==v1() and edge['purpose']=='frozen','actual labels')
    narrow = rejudge(1)
    r = narrow['revised']
    check(r['adopt']==r['occurrence']==[0,2] and r['bounds']==[[0,7],[5,7]]
          and r['game_bounds']==[[0,6],[4,6]] and r['unknown']==[a,b,third,fourth,WINDOWS[6]]
          and not r['counter'] and narrow['frozen']['counter']==[b]
          and narrow['rows'][b]['reads']['supplement']['hits']==0,'one millisecond')
    for n,total in ((6001,4),(7000,4),(7001,3)):
        result = rejudge(n)
        frozen, current = result['frozen'], result['revised']
        check(frozen['adopt']==frozen['occurrence']==[3,total]
              and current['adopt']==current['occurrence']==[0,total-3]
              and current['unknown']==[a,third,fourth]
              and current['unknown_games']==['FG-02','FG-03','FG-04']
              and current['bounds']==current['game_bounds']==[[0,total],[3,total]]
              and result['rows'][b]['reads']['revised'] is None, 'known vs unknown')
    empty = rejudge(18001)['revised']
    check(empty['adopt']==[0,0] and not empty['unknown'] and empty['bounds'] is None,'empty')
    for shared in (False,True):
        local = rejudge(6001,all_windows=False,shared=shared)
        for group in (local['frozen'],local['revised']):
            check(group['adopt']==[4,5] and group['occurrence']==[3,4]
                  and group['counter']==[b],'local subwindow')
    for t in (-46000,-43000,-42001,-42000):
        result = rejudge(1,exact={b:t})
        item = result['rows'][b]
        reads = item['reads']
        check(item['timely']==('yes' if t<=-42001 else 'no')
              and reads['supplement']['point_ms']==t and reads['supplement']['hits']==1
              and reads['supplement']['window']==[-46000,-41999]
              and reads['revised']['window']==[-46000,-42000]
              and reads['revised']['point_ms'] is None
              and reads['supplement']['fingerprint'] in reads['revised']['selector']
              and result['frozen']==narrow['frozen']
              and [k for k in WINDOWS if result['revised']['dependencies'][k]
                   !=narrow['revised']['dependencies'][k]]==[b], 'exact point and scope')
    for points,field in (({a:-50000},'present'),({a:-42000},'unknown_games'),
                         ({a:-42000,b:-43000},'present'),({a:-42000,b:-42000},'known')):
        group = rejudge(1,exact=points)['revised']
        check('FG-02' in group[field] and (field!='known' or 'FG-02' not in group['present']),
              'FG-02 existential')
    for n in (0,1,6001):
        for invalid in (-46001,-41000,-42000.0,None,True):
            attempt(lambda: rejudge(n,exact={b:invalid}),'incompatible')
        for hidden in ({'withdrawn':b},{'protocol':False}):
            attempt(lambda: rejudge(n,exact={b:-43000},**hidden),'incompatible')
            no = rejudge(n,**hidden)
            check(no['rows'][b]['original']=='unknown' and not no['frozen']['counter']
                  and no['rows'][b]['reads']['frozen']['role']=='权限'
                  and no['rows'][b]['reads']['frozen']['locator'] is None, 'withheld')
    class Unreadable(dict):
        def get(self,*args):
            raise AssertionError('blocked point accessed')
    for hidden in ({'withdrawn':b},{'protocol':False}):
        attempt(lambda: rejudge(6001,exact=Unreadable({a:-50000,b:-43000}),**hidden),
                'incompatible')
    for k in (FIRST,WINDOWS[6]):
        attempt(lambda: rejudge(7001,exact={k:-45000}),'incompatible')
    attempt(lambda: rejudge(1,exact={'FG-02/C':-43000}),'invalid supplement')
    renewed = rejudge(1,exact={b:-43000})
    revoked = rejudge(1,exact=Unreadable({b:object()}),revoked=b)
    check(revoked==rejudge(1,revoked=b) and revoked['frozen']==renewed['frozen']
          and revoked['rows'][b]['reads']['supplement']['role']=='权限'
          and revoked['rows'][b]['timely']=='unknown' and not revoked['revised']['counter']
          and renewed==rejudge(1,exact={b:-43000}), 'revoke and reinstate')
    before = study()
    hidden = study(old=before,withdrawn=b)
    missing = study(old=hidden,protocol=False)
    check(changed(before,hidden)==[b] and hidden['adopt']==hidden['occurrence']==[3,5]
          and missing['adopt']==missing['occurrence']==[0,0]
          and study(old=missing)==before, 'protocol and choice withdrawal')
    print('V1, resliced labels, subwindows and groups, empty lookup, supplement and denial')


def test_identity():
    """同一出处改规则、改范围、只换版面，均可从每条 66 还原唯一原件。"""
    identity = {}
    previous = study()
    for name, extra, shared, universal, expected in (
            ('book7001',7001,False,False,[4,5]), ('book7001',7001,False,True,[3,3]),
            ('book7001',7001,True,False,[4,5]), ('book0',0,False,False,[4,6]),
            ('book0',6001,False,False,[4,5]), ('other',6001,False,False,[4,5]),
            ('other',None,False,False,[4,6]), ('other',0,False,False,[4,6]),
            ('other',4000,False,True,[4,6]), ('other',4001,False,True,[3,5]),
            ('other',18001,False,True,[0,0]), ('bookA',None,False,False,[4,6])):
        kwargs = dict(all_windows=universal, shared=shared)
        result = study(extra,name,old=previous,**kwargs)
        doc = book_document(extra,name,**kwargs)
        ref = book_ref(extra,name,**kwargs)
        check(result['adopt'] == expected, 'changed adoption')
        if expected[1] == 0:
            check(result['occurrence'] == [0,0], 'empty denominator')
        for k, row in result['rows'].items():
            dep = row['dep66']
            target = doc if k == FIRST or shared or universal else LOCKED['unchanged']
            expected_ref = ref if target is doc else 'Recording/unchanged@1'
            check(dep['input'] == expected_ref and dep['source_digest'] == digest(target)
                  and k in target['members'] and dep['window'] == target['window']
                  and dep['hits'] == int(extra is not None and (universal or k == FIRST)),
                  'source projection')
            check(identity.setdefault(dep['input'],encoded(target)) == encoded(target),
                  'same identity for distinct bytes')
        previous = result
    compare(previous,study())
    check(len(identity) == 13, 'distinct immutable records')
    attempt(lambda:study(6001,'bookB'), 'different bytes')
    attempt(lambda:study(1,'unchanged'), 'book')
    print('12 identity transitions, 84 scans, 13 distinct books, original recovered')


U, V, VD = 'G1.U.duration', 'G1.V.power', 'G2.V.duration'
A, B = 'G1.outer', 'G2.outer'
ROUTES = (A, B, 'G1.short', 'G2.short')


def check_route_value(body):
    """在冻结和生成检验票时重算。固定原题仍须另做独立对照。"""
    key = body['key']
    if key in ROUTES:
        check(measure(body.get('value'),1) and body['unit'] == 'ms'
              and duration(body.get('rules'),body.get('distance')) == body['value'],
              'invalid route duration')
    elif key.endswith('.distance'):
        check(key.removesuffix('.distance') in ROUTES and measure(body.get('value'),1)
              and body['unit'] == 'illustrative_distance','invalid route distance')


def freeze(c, proposals, purpose):
    """独立字段各签一份净导出，避免只撤速度时将长度连带丢弃。"""
    D, C = module('D'), module('C')
    check(purpose in ('wiki', 'analysis') and c['purpose'] == purpose, 'wrong purpose')
    check(C['validate'](c), 'invalid acquisition')
    exports = {}

    def capture(name, p, short=False):
        anchors, deps, grants = ((p['dist65'], p['distdeps'], p['distgrants']) if short
                                 else (p['e65'], p['deps'], p['grants']))
        details = C['details'](c, anchors, deps)
        check(encoded(grants) == encoded(details['grants'])
              and C['check_details'](details,purpose,c['clock']), 'incomplete evidence')
        if not all(C['allowed'](c['grants'].get(g), g, c['clock'], purpose)
                   and c['grants'][g] == proof and 'teach' in proof['operations']
                   for g, proof in grants.items()):
            return
        # 基础长度投影独立于规则、例外及上层整队判断。
        value = p['distance'] if short else p['value']
        unit = 'illustrative_distance' if short else p['unit']
        body = dict(schema=2, purpose=purpose, scope='class', key=name, details=details,
                    build=p['build'], package='standard', version=c['version'],
                    field='distance' if short else 'duration', roots=p['roots'],
                    value=value, unit=unit, grants=grants, e65=anchors, deps=deps)
        if not short and 'rules' in p:
            body.update(rules=p['rules'], distance=p['distance'])
        check_route_value(body)
        exports[name] = deepcopy(body)
    # 同一冻结批次每个独立目录只重建一次，仍逐个核结构及权威候选的全部字节。
    originals = {}
    for key, p in sorted(proposals.items()):
        check(D['verify'](p) and p['key'] == key, 'not the current candidate')
        family = p['roots'][0] if 'distance' in p else 'M'
        if family not in originals:
            originals[family] = D['propose'](c, family)
        check(encoded(p) == encoded(originals[family].get(key)), 'not the current candidate')
        if 'distance' in p:
            check(measure(p['distance'],1), 'invalid route distance')
            capture(key + '.distance', p, True)
        if p['status'] == 'candidate' and key != V:
            capture(key, p)
    return exports


def classroom_control(body):
    """课堂独立检验对照值。I 的证明题不依赖 M，静态条件不读取原局。"""
    key = body['key']
    if key in (U, VD):
        return body['value'] == (2000 if key == U else 1000) and body['unit'] == 'ms'
    base, _, field = key.partition('.')
    route = field.split('.')[0]
    root, = body['roots']
    master = source() if root == 'M' else json.loads((HERE / '12C.json').read_text(encoding='utf-8'))['I']
    d = master['layouts'][base][route + '_u']
    if field.endswith('.distance'):
        return body['value'] == d and body['unit'] == 'illustrative_distance'
    return (encoded(body['rules']) == encoded(master['rules']) and body['distance'] == d
            and master['rules']['preparation_ms'] == 0
            and body['value'] == duration(master['rules'], d) and body['unit'] == 'ms')


def order(body, epoch, evaluated=False, reviewer='checker'):
    """构造课堂给定的独立同意回执。无合格评测的分析组合不能投放。"""
    check_route_value(body)
    target = 'Recording/' + digest(body) + '@1'
    report = 'Recording/' + digest(['control', target, reviewer]) + '@1'
    decision = dict(subject=target, purpose=body['purpose'], epoch=epoch, reviewer=reviewer,
                    author='editor', report=report, verdict='同意', evaluation=None, manifest=None)
    if body['purpose'] == 'analysis' and evaluated is True:
        manifest = 'Manifest/' + digest(['method54', 'class-v1', target]) + '@1'
        decision.update(manifest=manifest, evaluation='Evaluation/' +
                        digest(['class-base', manifest, 'independent-test', 'passed']) + '@1')
    return decision


def authorized_body(body, use_at):
    """冻结时、发布时和消费时查同一组取得、可用、许可及所读原件。"""
    info, purpose = body['details'], body['purpose']
    return (integer(use_at) and integer(info['clock']) and use_at >= info['clock']
            and body['schema'] == 2 and body['scope'] == 'class'
            and body['e65'] == sorted(info['links65']) and body['deps'] == sorted(info['links66'])
            and encoded(body['grants']) == encoded(info['grants'])
            and encoded(body['version']) == encoded(info['version'])
            and all('teach' in g['operations'] for g in info['grants'].values())
            and module('C')['check_details'](info,purpose,use_at))


def release(purpose, key, epoch, decision_id, target, when):
    return 'Release/' + digest([purpose,key,epoch,decision_id,target,when]) + '@1'


def pair_record(context, items):
    """固定左右端、距离成员、发布批次和允许的比较口径，规则另作判断。"""
    endpoints = []
    for key in (A+'.distance',B+'.distance'):
        if key not in items:
            return None
        item = items[key]
        endpoints.append([key,item['build'],item['package'],item['unit'],
                          item['ref19'],item['event']])
    return digest([context,endpoints,'outer-pair@1','right-minus-left','replace-left-distance'])


def _view(epoch, purpose, items, pair, use_at):
    context = [epoch,purpose,use_at]
    assigned = {k:digest([context,k,v['event']]) for k,v in items.items()}
    pair_ref = pair_record(context,items) if pair else None
    return dict(epoch=epoch, purpose=purpose, items=items, pair=pair_ref is not None, use_at=use_at,
                assigned=assigned, pair_ref=pair_ref)


def allowed(view, key, use_at=None):
    """在已取当前权利和禁止线的内部快照上验单项。失败只拒该项。"""
    try:
        item = view['items'][key]
        assigned = view['assigned'][key]
        purpose, epoch, when = view['purpose'], view['epoch'], view['use_at']
        now = when if use_at is None else use_at
        body = {k:v for k,v in item.items() if k not in ('ref19','event','decision','receipt','rights')}
        ticket = item['receipt']
        return (purpose in ('wiki','analysis') and body['purpose'] == purpose and body['key'] == key
                and integer(epoch) and integer(ticket['epoch']) and 7 <= ticket['epoch'] <= epoch
                and integer(now) and integer(when) and now >= when
                and item['rights'] == sorted(body['grants'])
                and assigned == digest([[epoch,purpose,when],key,item['event']])
                and encoded(ticket) == encoded(order(body,ticket['epoch'],purpose=='analysis'))
                and item['ref19'] == ticket['subject']
                and item['decision'] == 'ReviewDecision/' + digest(ticket) + '@1'
                and item['event'] == release(purpose,key,ticket['epoch'],item['decision'],item['ref19'],when)
                and authorized_body(body,when) and (when == now or authorized_body(body,now)))
    except (KeyError,ValueError,TypeError,IndexError,AttributeError):
        return False


def publish(c, proposals, epoch=7, purpose='wiki', pair=True, *, approved=True,
            evaluated=False, decisions=None, use_at=None):
    """只模拟已具相应用途独立回执的题。decisions 显式给定时逐项核对，缺件不投放。"""
    check(integer(epoch) and epoch >= 7 and type(pair) is bool and type(approved) is bool,
          'scope')
    when = c['clock'] if use_at is None else use_at
    check(integer(when) and when >= c['clock'], 'time')
    items = {}
    for key, body in freeze(c, proposals, purpose).items():
        if not approved or not authorized_body(body,when) or not classroom_control(body):
            continue
        expected = order(body, epoch, evaluated)
        receipt = expected if decisions is None else decisions.get(key)
        if (encoded(receipt) != encoded(expected) or receipt['author'] == receipt['reviewer']
                or purpose == 'analysis' and not receipt['evaluation']):
            continue
        decision_id = 'ReviewDecision/' + digest(receipt) + '@1'
        event = release(purpose,key,epoch,decision_id,receipt['subject'],when)
        items[key] = dict(body, ref19=receipt['subject'], event=event, decision=decision_id,
                          receipt=deepcopy(receipt), rights=sorted(body['grants']))
    return _view(epoch,purpose,items,pair,when)


def withdrawn_keys(names):
    blocked = {names} if isinstance(names, str) else set(names)
    check(blocked <= (set(module('C')['sample']()['grants']) | {'pair'}), 'unknown_grant')
    return blocked


def snapshot(withdrawn=(), root='M', epoch=7, purpose='wiki', pair=True, *,
             approved=True, evaluated=False, use_at=None):
    """新批、独立重验后读取。正在封锁的中间态另调用 deny。"""
    C, D = module('C'), module('D')
    raw = C['sample']()
    raw['purpose'] = purpose
    withdrawn = withdrawn_keys(withdrawn)
    # 端点配对是独立登记的交接许可，不能当作 12C 原件的授权项。
    c = C['derive'](raw, withdrawn=withdrawn - {'pair'})
    return publish(c, D['propose'](c, root), epoch, purpose, pair and 'pair' not in withdrawn,
                   approved=approved, evaluated=evaluated, use_at=use_at)


def deny(view, withdrawn, epoch):
    """旧源刚撤权，不自动签出替代品。代次只升，旧授权不得回滚。"""
    check(integer(epoch) and epoch > view['epoch'], 'epoch')
    blocked = withdrawn_keys(withdrawn)
    return _view(epoch,view['purpose'],{k:deepcopy(v) for k,v in view['items'].items()
                 if allowed(view,k) and blocked.isdisjoint(v['rights'])},
                 has_pair(view) and 'pair' not in blocked,view['use_at'])


def has_pair(view, use_at=None):
    context = [view['epoch'],view['purpose'],view['use_at']]
    return (view['pair'] is True and bool(view.get('pair_ref'))
            and all(allowed(view,k+'.distance',use_at) for k in (A,B))
            and view['pair_ref'] == pair_record(context,view['items']))


def uses_distance(route, length):
    return (route['key'] + '.distance' == length['key']
            and route['roots'] == length['roots'] and route['distance'] == length['value']
            and set(length['e65']) <= set(route['e65'])
            and set(length['deps']) <= set(route['deps']))


def project(view, ready_ms=1512000, *, extra_ms=0, start_ms=None, clear=True, formation=True,
            use_at=None):
    """已授课堂试算权的当前快照。固定左规则只换右距离，局内观察另取。"""
    check(ready_ms is None or measure(ready_ms), 'ready')
    check(measure(extra_ms) and (start_ms is None or measure(start_ms)), 'parameters')
    items = {k:v for k,v in view['items'].items() if allowed(view,k,use_at)}
    out = {'static': {}, 'team': {}, 'contrast': {}, 'uses': {}}
    errors = {}

    def answer(path, value, reason, minimum=ROUTE_MIN):
        if measure(value,minimum):
            return value
        errors[path] = reason + '_out_of_range'
        return None

    for key in ROUTES:
        if key not in items:
            continue
        cost = answer('static.'+key, items[key]['value'] + (extra_ms if key == A else 0),
                      'duration',1)
        if cost is None:
            continue
        out['static'][key] = cost
        if not (clear is True and formation is True and ready_ms is not None):
            continue
        latest = 1560000 - cost
        path = 'team.' + key + '.'
        team = dict(duration_ms=cost, latest_ms=latest, eligible=latest >= ready_ms,
                    margin_ms=answer(path+'margin_ms',latest-ready_ms,'margin'))
        out['team'][key] = team
        if start_ms is not None and start_ms >= ready_ms:
            team['projected_ms'] = answer(path+'projected_ms',start_ms+cost,'arrival',0)
            team['selected_margin_ms'] = answer(path+'selected_margin_ms',latest-start_ms,'margin')
    if has_pair(view,use_at):
        left, right = A + '.distance', B + '.distance'
        contrast, uses = out['contrast'], out['uses']
        if left in items and right in items:
            contrast['delta_u'] = items[right]['value'] - items[left]['value']
            uses['delta_u'] = [left, right, 'pair']
        if (A in out['static'] and B in out['static'] and uses_distance(items[A],items[left])
                and uses_distance(items[B],items[right])):
            contrast['delta_ms'] = out['static'][B] - out['static'][A]
            uses['delta_ms'] = [A, B, 'pair']
        if A in out['static'] and right in items and uses_distance(items[A],items[left]):
            swapped = duration(items[A]['rules'], items[right]['value'],extra_ms=extra_ms)
            if swapped is None:
                errors['contrast.swapped_ms'] = 'duration_out_of_range'
            else:
                contrast['swapped_ms'] = swapped
                uses['swapped_ms'] = [A, right, 'pair']
    if errors:
        out['range_error'] = errors
    return out


def observation(authorized=True):
    if authorized is not True:
        return None
    return {k: source()['match'][k] for k in ('started_ms', 'arrived_ms', 'deadline_ms')}


def test_admission():
    """布局无效时连规则待办都不应出现。合法原距与可交付耗时逐层验。"""
    C, D = module('C'), module('D')
    limit = ROUTE_MAX
    for root in ('M','I'):
        for purpose in ('wiki','analysis'):
            args = dict(purpose=purpose,evaluated=purpose=='analysis')
            raw = C['sample']()
            raw['purpose'] = purpose
            withheld = [root+'.'+k for k in C['BRANCHES'][root] if k != A]
            for distance in (0,1,limit,limit+1):
                raw[root]['layouts']['G1']['outer_u'] = distance
                c = C['derive'](raw,withdrawn=withheld)
                p = D['propose'](c,root)
                bodies = freeze(c,p,purpose)
                key = A+'.distance'
                check((key in bodies) == (distance in (1,limit)), 'distance bounds')
                check((A in bodies) == (distance == 1), 'duration bounds')
                if key not in bodies:
                    check(A not in p and not any(r['origin']==root+'.R'
                          for r in c['records19'].values()),'rejected before rules')
                else:
                    check(bodies[key]['value'] == distance and root+'.R' not in bodies[key]['grants'],
                          'independent evidence')
                    attempt(lambda:order(dict(bodies[key],value=0),7),'invalid route distance')
                    if A in bodies:
                        check(bodies[A]['value']==500, 'small duration')
                        attempt(lambda:order(dict(bodies[A],value=0),7),'invalid route duration')
                    else:
                        check(D['route_issue'](c,root,A)['stage']=='duration','derived range')
                view = publish(c,p,**args)
                check(A not in view['items'] and key not in view['items']
                      and view['items'][U]['value']==2000,'control and independent fields')
            raw[root]['layouts']['G1']['outer_u'] = 0
            raw[root]['rules']['party'] = 3
            del raw[root]['rules']['speed_u_per_s']
            invalid = C['derive'](raw,withdrawn=withheld)
            check(A not in D['propose'](invalid,root)
                  and D['route_issue'](invalid,root,A)['stage']=='distance'
                  and not any(r['origin']==root+'.R' for r in invalid['records19'].values()),
                  'not a rule issue')
            raw[root]['layouts']['G1']['outer_u'] = 84
            corrected = C['derive'](raw,withdrawn=withheld)
            check(D['route_issue'](corrected,root,A)['actions']==['N26','supplement'],
                  'now the rule issue can be read')
            pending = publish(corrected,D['propose'](corrected,root),epoch=8,**args)
            check(key in pending['items'] and A not in pending['items'], 'only length')
    print('2 roots x 2 purposes: layout first, derived bounds, rule review after repair')


def test_limits():
    v, maximum = snapshot(), ROUTE_MAX
    rules = source()['rules']
    for bad in (None, False, True, 0, -1, 1.0, '1', maximum+1):
        attempt(lambda:duration(rules,bad),'distance')
        attempt(lambda:duration(dict(rules,speed_u_per_s=bad),1),'conditions')
    check(duration(dict(rules,speed_u_per_s=1000),maximum)==maximum
          and duration(dict(rules,speed_u_per_s=999),maximum) is None
          and duration(dict(rules,speed_u_per_s=maximum),maximum)==1000,
          'intermediate arithmetic')
    check(project(v,extra_ms=maximum-50000)['contrast']['swapped_ms']==maximum,
          'replacement upper endpoint')
    x = project(v,extra_ms=maximum-49999)
    check(x['range_error']=={'contrast.swapped_ms':'duration_out_of_range'}
          and x['contrast']==dict(delta_u=16,delta_ms=8000-(maximum-49999)), 'swap only')
    edge = maximum-42000
    for ready in (1560001,1560002):
        row = project(v,ready,extra_ms=edge,start_ms=ready)['team'][A]
        expected = ROUTE_MIN if ready==1560001 else None
        check(row['duration_ms']==maximum and row['latest_ms']==1560000-maximum
              and row['projected_ms'] is None and row['margin_ms']==expected
              and row['selected_margin_ms']==expected and row['eligible'] is False,'signed bound')
    x = project(v,extra_ms=edge+1)
    check(A not in x['team'] and A not in x['static'] and len(x['static'])==3
          and x['contrast']==dict(delta_u=16)
          and x['range_error']=={'static.G1.outer':'duration_out_of_range'},'overflow scope')
    good = study(edge,'upper')
    held = study(edge+1,'larger',old=good)
    check(good['rows'][FIRST]['eligible'] is False and held['rows'][FIRST]['eligible'] is None
          and held['unknown_eligibility']==[FIRST] and changed(good,held)==[FIRST]
          and study(edge,'upper',old=held)==good,'partial recompute')
    all_held = rejudge(maximum,exact={'FG-02/B':-42000})
    check(all_held['unknown_eligibility']==list(WINDOWS)
          and all_held['frozen']['adopt']==all_held['revised']['adopt']==[0,0]
          and all_held['rows']['FG-02/B']['original']=='yes'
          and all_held['rows']['FG-02/B']['arrived_rel_ms']==3000
          and all(r['timely'] is None and r['gap']=='duration_out_of_range'
                  for r in all_held['rows'].values()),'no delivery, no new denominator')
    attempt(lambda:project(v,extra_ms=maximum+1),'parameters')
    attempt(lambda:rejudge(maximum+1),'extra')
    print('exact milliseconds, independent bounds, missing new eligibility and recovery')


def test_routes():
    initial, f = snapshot(), source()
    original = project(initial)
    check(original['static'] == {A:42000, B:50000, 'G1.short':18000, 'G2.short':18000}
          and original['contrast'] == {'delta_u':16, 'delta_ms':8000, 'swapped_ms':50000},
          '4 routes')
    for vec in f['vectors']:
        row = project(initial, vec['ready_ms'])['team'][vec['build'] + '.outer']
        check(row['duration_ms'] == vec['outer_ms'] and row['latest_ms'] == vec['latest_ms']
              and row['margin_ms'] == vec['margin_ms'] and row['eligible'] == (vec['margin_ms'] >= 0),
              'route threshold')
    for i, vec in enumerate(f['branches']):
        row = project(initial, vec['ready_ms'], start_ms=vec['start_ms'])['team'][A]
        sample = study(ready_ms=vec['ready_ms'])
        check(row['margin_ms'] == vec['initial_slack_ms'] and row['eligible'] == vec['eligible']
              and row['projected_ms'] == 1564000 and row['selected_margin_ms'] == -4000
              and sample['adopt'] == [vec['known_adoptions'],vec['known_choices']]
              and sample['occurrence'] == [3,5-i], 'selected start')
    check(project(initial, extra_ms=6001)['team'][A] ==
          dict(duration_ms=48001, latest_ms=1511999, margin_ms=-1, eligible=False), 'changed')
    check(not project(initial, None)['team'] and not project(initial, formation=None)['team']
          and not project(initial, clear=False)['team'] and project(initial, None)['static'][A] == 42000
          and study(ready_ms=None)['rows']['FG-01/A']['eligible'] is None, 'lack of ready')
    cut = deny(initial, ['M.G2.outer'], 8)
    check(project(cut)['static'] == {A:42000, 'G1.short':18000, 'G2.short':18000}
          and not project(cut)['contrast'] and A in project(cut)['team'], 'child')
    check(not project(deny(initial, ['pair'], 8))['contrast'], 'pair')
    no_pair = snapshot(withdrawn={'pair'}, epoch=8)
    check(project(no_pair)['static'] == original['static'] and not project(no_pair)['contrast']
          and not project(snapshot({'pair','M.G2.outer'}, epoch=8))['contrast']
          and not project(snapshot(pair=False))['contrast'], 'separate pair license')
    attempt(lambda:snapshot({'not_a_grant'}), 'unknown_grant')
    attempt(lambda:deny(initial,'not_a_grant',8), 'unknown_grant')
    check(project(deny(initial, ['M.R'], 8))['contrast'] == {'delta_u':16}, 'rule')
    m_off = deny(cut, ['M'], 9)
    check(not project(m_off)['static'] and not project(m_off)['contrast']
          and observation() == dict(started_ms=1540000, arrived_ms=1582000, deadline_ms=1560000)
          and observation(False) is None, 'mother')
    partial = snapshot(['M','I.R'], 'I', 10)
    full = snapshot(['M'], 'I', 11)
    check(partial['items'][A+'.distance']['value'] == 84 and not project(partial)['static']
          and project(full)['static'] == {A:42000} and not project(full)['contrast']
          and full['items'][A]['ref19'] != initial['items'][A]['ref19']
          and set(full['items'][A]['rights']) == {'actor', 'I', 'I.R', 'I.G1.outer'}
          and not project(deny(full, ['I'], 12))['static'], 'independent root')
    print('4 routes, 4 thresholds, 2 selected starts, actual 1540000→1582000, M 4→3→0, I 0→1→0')


def test_publish():
    C, D = module('C'), module('D')
    raw = C['sample']()
    c = C['derive'](raw)
    p = D['propose'](c)
    bodies = freeze(c, p, 'wiki')
    approvals = {key: order(body, 7) for key, body in bodies.items()}
    live = publish(c, p, decisions=approvals)
    check(live == snapshot() and V not in live['items'] and p[V]['status'] == 'conflict',
          'initial conflict')
    u = live['items'][U]
    check(u['value'] == 2000 and u['roots'] == ['alpha','beta']
          and all(x in c['links65'] for x in u['e65'])
          and all(x in c['links66'] for x in u['deps'])
          and live['items'][VD]['value'] == 1000, 'evidence')
    for key, item in live['items'].items():
        check(item['ref19'] == 'Recording/' + digest(bodies[key]) + '@1'
              and item['receipt']['subject'] == item['ref19'], 'frozen')
    for bad in (dict(reviewer='editor'), dict(purpose='analysis'), dict(verdict='待补'),
                dict(epoch=6), dict(subject=live['items'][VD]['ref19'])):
        changed_receipt = {**approvals, U: dict(approvals[U], **bad)}
        seen = publish(c,p, decisions=changed_receipt)['items']
        check(U not in seen and seen.get(VD) == live['items'][VD], 'decision')
    check(not publish(c,p,decisions={})['items'] and not snapshot(approved=False)['items'], 'wait')
    forged = deepcopy(p)
    forged[U]['value'] = 2
    attempt(lambda: publish(c,forged), 'not the current candidate')
    attempt(lambda: publish(c,p,purpose='analysis'), 'wrong purpose')
    check(not snapshot(purpose='analysis')['items'] and
          snapshot(purpose='analysis',evaluated=True)['items'][A]['receipt']['evaluation'], '68')
    quarantine = deny(live, ['alpha'], 8)
    check(U not in quarantine['items'] and quarantine['items'][VD] == live['items'][VD],
          'block before reissue')
    fresh = C['derive'](raw, withdrawn=['alpha'])
    attempt(lambda: publish(fresh,p,epoch=9), 'not the current candidate')
    new = D['propose'](fresh)
    check(U not in publish(fresh,new,epoch=9,decisions=approvals)['items'], 'old signatures')
    after = publish(fresh,new,epoch=9)['items'][U]
    check(after['value'] == u['value'] and after['ref19'] != u['ref19']
          and after['rights'] == ['actor','beta'] and after['roots'] == ['beta']
          and after['event'] != u['event'] and b'alpha' not in encoded(after)
          and all(e in fresh['links65'] for e in after['e65'])
          and all(d in fresh['links66'] for d in after['deps']), 'new independent proof')
    check(D['propose'](C['derive'](raw,withdrawn=['gamma']))[V]['status'] == 'unverified'
          and V not in snapshot(['gamma'],epoch=8)['items'], 'conflict stays open')
    raw['grants']['alpha']['operations'].remove('teach')
    partial = C['derive'](raw)
    check(U not in publish(partial, D['propose'](partial))['items'], 'not licensed to teach')
    print('U 2 roots→blocked→beta only, V conflict→pending, changed bytes/receipts/rights rejected')


def test_temporal():
    """两个用途都走 C→D→19→N27→N28→F。先从题设逐子件列出应停集合。"""
    C, D, F = module('C'), module('D'), module('F')
    routes = {A,B,'G1.short','G2.short'}
    keys = routes | {r+'.distance' for r in routes}
    lost = {'M':keys, 'M.R':routes, 'M.G2.outer':{B,B+'.distance'}}
    full = {'delta_u':16,'delta_ms':8000,'swapped_ms':50000}
    for purpose in ('wiki','analysis'):
        def send(raw, epoch=7, when=None, previous=None):
            c = C['derive'](raw)
            C['verify'](raw,c)
            p = D['propose'](c)
            locked = freeze(c,p,purpose)
            evaluated = purpose == 'analysis'
            receipts = {k:order(b,epoch,evaluated) for k,b in locked.items()}
            view = publish(c,p,epoch,purpose,evaluated=evaluated,use_at=when,
                           decisions=receipts if previous is None else previous)
            return view, receipts

        def visible(view,t,expected):
            actual = {k for k in keys if F['published'](view,k,epoch=view['epoch'],purpose=purpose,
                                                        use_at=t)['status'] == 'ok'}
            check(actual == expected, f'{purpose} at {t}: wrong permissions {actual^expected}')
            check(F['published'](view,U,epoch=view['epoch'],purpose=purpose,
                                 use_at=t)['item']['value'] == 2000, 'independent')
            delta = full if actual == keys else ({'delta_u':16} if actual == keys-routes else {})
            check(project(view,use_at=t)['contrast'] == delta, 'contrast after expiration')

        prototype = C['sample']()
        prototype['purpose'] = purpose
        original, old = send(prototype)
        for side in (A,B):
            r = deepcopy(prototype)
            r['stamps']['M.'+side] = dict(acquired=19,available=22)
            src = C['derive'](r)
            changed = D['propose'](src)
            other = publish(src,changed,purpose=purpose,pair=False,evaluated=purpose=='analysis')
            check(other['items'][side+'.distance']['ref19'] != original['items'][side+'.distance']['ref19'],
                  'distance provenance changed')
            other.update(pair=True,pair_ref=original['pair_ref'])
            check(project(other)['contrast'] == {} and len(project(other)['static']) == 4,
                  'reused pair for another input')
            fresh = publish(src,changed,purpose=purpose,evaluated=purpose=='analysis')
            check(project(fresh)['contrast'] == full and fresh['pair_ref'] != original['pair_ref'],
                  'new independent pairing')
        wrong_purpose = deepcopy(original)
        wrong_purpose['pair_ref'] = snapshot(purpose='wiki' if purpose=='analysis' else 'analysis',
                                             evaluated=True)['pair_ref']
        check(not project(wrong_purpose)['contrast'], 'different use of pair')
        if purpose == 'analysis':
            for key in ('evaluation','manifest'):
                damaged = deepcopy(original)
                damaged['items'][B]['receipt'][key] = None
                check(not allowed(damaged,B) and allowed(damaged,A), 'missing analysis component')
        for name, hold in lost.items():
            for start,end,present in ((18,31,True),(19,31,False),(20,31,False),(30,31,False),
                                      (31,40,False),(10,30,False),(10,20,False)):
                r = deepcopy(prototype)
                r['grants'][name]['valid'] = [start,end]
                view,_ = send(r)
                visible(view,30,keys if present else keys-hold)
                if present:
                    visible(view,31,keys-hold)
                    visible(send(r,when=31)[0],31,keys-hold)
            # 新取得而非日期倒填。若母目录重取，所有子件也必须在新授权后重取。
            fresh = deepcopy(prototype)
            fresh['clock'] = 32
            fresh['grants'][name]['valid'][0] = 30
            fresh['stamps'][name] = dict(acquired=30,available=32)
            if name == 'M':
                visible(send(fresh)[0],32,set())
                for key in fresh['stamps']:
                    if key.startswith('M.'):
                        fresh['stamps'][key] = dict(acquired=31,available=32)
            restored, _ = send(fresh,epoch=9)
            visible(restored,32,keys)
            old_applied,_ = send(fresh,previous=old)
            for k in hold:
                item = restored['items'][k]
                check(item['details']['stamps'][name]['acquired'] == 30
                      and item['ref19'] != original['items'][k]['ref19']
                      and k not in old_applied['items']
                      and not allowed(restored,k,31), 'no old provenance')
        for field in ('revoked_at','retain_until'):
            r = deepcopy(prototype)
            r['grants']['M.R'][field] = 32
            later,_ = send(r,when=31)
            visible(later,31,keys)
            visible(later,32,keys-routes)
            check(not allowed(later,A,30) and not allowed(later,A,True), 'no time travel')
        # 旧件从视图撤下后不得重插。独立支路继续有效。
        stale = deny(original,{'M.R'},8)
        stale['items'][A] = deepcopy(original['items'][A])
        visible(stale,30,keys-routes)
        changed_clock = deepcopy(original)
        changed_clock['items'][A]['details']['stamps']['M.R']['available'] = 19
        check(not allowed(changed_clock,A) and allowed(changed_clock,B), 'damaged evidence')
        attempt(lambda:send(prototype,when=29), 'time')
        print(purpose, 'acquisition, effective rights, expiry, reacquisition, stale input checked')


def test_correction():
    """O9 的原报告窗口仅用于异议。独立 U 一旦登记 N26 则按同格禁用。"""
    C, D, F = module('C'),module('D'),module('F')
    editor = D['drill']()['editor']
    for cutoff,known,where,expected in (
            (7100,7100,'O9/sideA/row4','clarify_only'),
            (7100,7101,'O9/sideA/row4','pending'),
            (7101,7101,'O9/sideA/row4','pending'),
            (7100,7100,'O9/sideA/row5','pending')):
        raw = C['sample']()
        raw['documents']['match'].update(known_ms=known,where=where)
        c = C['derive'](raw,cutoff=cutoff)
        check(D['correction'](c,editor,'Lee','d0') == expected, 'audit scope')
        item = publish(c,D['propose'](c))['items'][U]
        check('cutoff' not in item['details'] and 'match' not in item['rights']
              and item['roots'] == ['alpha','beta'], 'separate observations')
    for purpose in ('wiki','analysis'):
        raw = C['sample']()
        raw['purpose'] = purpose
        raw['documents']['match']['started_ms'] = 4999
        c = C['derive'](raw)
        if purpose == 'wiki':
            check(D['correction'](c,editor,'Lee','d0') == 'restrict', 'review needed')
        # 由审议方将同一问题单登记在每个受限用途。不能等旧缓存失效。
        previous = D['propose'](c)
        raw['holds'][U] = 'N26-review'
        held = C['derive'](raw)
        attempt(lambda:freeze(held,previous,purpose),'not the current candidate')
        new = publish(held,D['propose'](held),epoch=8,purpose=purpose,evaluated=purpose=='analysis')
        check(F['published'](new,U,purpose=purpose) == {'status':'unavailable'}
              and F['published'](new,A,epoch=8,purpose=purpose)['status'] == 'ok', 'hold scope')
    print('O9 same window / late / shifted / wrong locator, N26 holds both uses')


class Blocks:
    """解除禁用只改变后续批准资格。旧事件绑定的代次永不倒退。"""

    def __init__(self):
        self.active, self.generation = set(), {}

    def add(self, name):
        self.active.add(name)
        self.generation[name] = self.generation.get(name, 0) + 1

    def remove(self, name):
        self.active.remove(name)

    def discard(self, name):
        self.active.discard(name)

    def __contains__(self, name):
        return name in self.active

    def isdisjoint(self, names):
        return self.active.isdisjoint(names)

    def token(self, target):
        names = ('b','h2') if target in ('b','h2') else (target,)
        return tuple(self.generation.get(n, 0) for n in names)


class Switch:
    """只演练两域串行事件。A 为数据，H 为分析。候签 V 不制造 N28。"""

    def __init__(self):
        self.current = {'A': None, 'H': None}
        self.seq = dict(A=0, H=0)
        self.epoch = self.fence = 7
        self.blocked = Blocks()
        self.events, self.requests, self.outbox, self.seen = {}, {}, {}, {}

    def _target(self, domain):
        e = self.events.get((domain, self.current[domain]))
        if e and e['enabled']:
            return e['target']

    def read(self, domain):
        # b 和 h2 只有分析相容组资格。a、h1 各自独立。
        target = self._target(domain)
        if target and self.events[domain,self.current[domain]]['token'] != self.blocked.token(target):
            return None
        if target in ('b', 'h2'):
            if ((self._target('A'), self._target('H')) != ('b', 'h2')
                    or not self.blocked.isdisjoint(('b', 'h2'))):
                return None
        return None if target in self.blocked else target

    def apply(self, key, entries, epoch, fence, ready=True):
        """entries[域] = (prior, action, target, rollback_to)。题设同版逐域 N27 到齐。"""
        mark = digest([entries, epoch, fence])
        if key in self.requests:
            check(mark == self.requests[key][0], 'idempotency conflict')
            return self.requests[key][1], {d:self.read(d) for d in entries}
        check(entries and set(entries) <= self.current.keys(), 'domain')
        ok = (ready is True and integer(epoch) and epoch == self.epoch
              and integer(fence) and fence == self.fence)
        group = {}
        for d, (prior, action, target, rollback) in sorted(entries.items()):
            self.seq[d] += 1
            previous = self.events.get((d, prior))
            ok &= (prior is None or integer(prior)) and self.current[d] == prior
            ok &= target in ({'a','b'} if d == 'A' else {'h1','h2'})
            enabled = action in ('enable','restore')
            if action == 'rollback':
                past = self.events.get((d, rollback))
                valid = (integer(rollback) and past is not None and past['success']
                         and past['target'] == target and rollback != prior)
                ok &= valid
                enabled = valid and past['enabled']
            else:
                ok &= rollback is None
                if action == 'stop':
                    ok &= bool(previous and previous['target'] == target and previous['enabled'])
                elif action == 'restore':
                    ok &= bool(previous and previous['target'] == target and not previous['enabled'])
                else:
                    ok &= action == 'enable' and not (previous and previous['target'] == target)
            ok &= not enabled or target not in self.blocked
            group[d] = dict(prior=prior, target=target, action=action, enabled=enabled,
                            rollback_to=rollback, sequence=self.seq[d], group=key,
                            token=self.blocked.token(target))
        # 相容组的一个成员缺失，也不可单独换 b 或 h2。
        next_view = {d:self._target(d) for d in self.current}
        if next_view['A'] == 'b' or next_view['H'] == 'h2':
            ok &= group.keys() == self.current.keys()
        next_view.update({d:e['target'] if e['enabled'] else None for d,e in group.items()})
        ok &= (next_view['A'] == 'b') == (next_view['H'] == 'h2')
        if next_view['A'] == 'b':
            ok &= group.keys() == self.current.keys() and self.blocked.isdisjoint(('b','h2'))
        for domain,e in group.items():
            seq = e['sequence']
            self.events[domain, seq] = dict(e, success=ok)
            if ok:
                self.current[domain] = seq
                for receiver in ('index', 'cache'):
                    self.outbox[key, domain, seq, e['action'], receiver] = False
        self.requests[key] = (mark, ok)
        return ok, {d:self.read(d) for d in entries}

    def notify(self, msg):
        """重复只回执，乱序按当前成功水位重取，消息不携带正文。"""
        check(msg in self.outbox, 'unknown delivery')
        if self.outbox[msg]:
            return 'duplicate'
        _, domain, seq, _, receiver = msg
        self.outbox[msg] = True
        self.seen[domain, receiver] = self.current[domain]
        return 'refresh' if seq != self.current[domain] else 'ack'


def test_switch():
    for withdrawn in ('b','h2'):
        s = Switch()
        dual = {'A':(None,'enable','b',None),'H':(None,'enable','h2',None)}
        check(s.apply('dual',dual,7,7) == (True,dict(A='b',H='h2')), 'cohort')
        s.epoch = s.fence = 8
        s.blocked.add(withdrawn)
        check(s.read('A') is None and s.read('H') is None
              and s.apply('dual',dual,7,7) == (True,dict(A=None,H=None)), 'cohort blocked')
        check(not s.apply('single',{'A':(1,'enable','a',None)},8,8)[0], 'half rollback')
        check(not s.apply('single H',{'H':(1,'enable','h1',None)},8,8)[0], 'partial manifest')
        s.blocked.remove(withdrawn)
        check(s.apply('dual',dual,7,7) == (True,dict(A=None,H=None)), 'no implicit restore')
        s.blocked.add(withdrawn)
        ok, now = s.apply('fresh',{'A':(1,'enable','a',None),'H':(1,'enable','h1',None)},8,8)
        check(ok and now == dict(A='a',H='h1'), 'independent')
        back = {'A':(s.current['A'],'rollback','b',1),'H':(s.current['H'],'rollback','h2',1)}
        check(s.apply('back',back,8,8) == (False,now), 'blocked rollback')
        s.blocked.add('a')
        check(s.read('A') is None and s.read('H') == 'h1', 'unrelated')
    print('dual revoke b or h2: both gated, retries and blocked rollback checked')
    t = Switch()
    check(t.apply('base', {'H':(None,'enable','h1',None)},7,7)[0], 'previous analysis')
    for i, action in enumerate(('enable','stop','restore','stop'),1):
        req = {'A': (i-1 or None, action, 'a', None)}
        ok, now = t.apply(str(i), req,7,7)
        check(ok and now['A'] == ('a' if i%2 else None) and t.current['A'] == i, 'undo restore')
    switch = {'A':(4,'enable','b',None), 'H':(1,'enable','h2',None)}
    check(t.apply('5', switch,7,7,ready=False) == (False, {'A':None,'H':'h1'})
          and t.current == dict(A=4,H=1) and not any(m[0] == '5' for m in t.outbox), 'partial')
    ok, now = t.apply('6',switch,7,7)
    check(ok and now == dict(A='b',H='h2') and t.current == dict(A=6,H=3), 'retry')
    check(t.apply('6',switch,7,7)[0] and t.apply('5',switch,7,7) == (False, now)
          and t.seq['A'] == 6, 'late retry')
    attempt(lambda:t.apply('6', {'A':(4,'enable','b',None)},7,7), 'idempotency')
    m = ('6','A',6,'enable','index')
    check(t.notify(m) == 'ack' and t.notify(m) == 'duplicate'
          and t.notify(('1','A',1,'enable','index')) == 'refresh'
          and t.seen['A','index'] == 6 and not t.outbox['6','A',6,'enable','cache'], 'delivery')
    for msg, sent in list(t.outbox.items()):
        if not sent:
            t.notify(msg)
    check(all(t.outbox.values()), 'lost receiver')
    t.blocked.add('a')
    t.epoch = t.fence = 8
    back = {'A':(6,'rollback','a',1),'H':(3,'rollback','h1',1)}
    for name, epoch, fence in [('old reader',7,8),('old worker',8,7),('no rights',8,8)]:
        check(t.apply(name,back,epoch,fence) == (False, now), name)
    check(not t.apply('wrong prior',switch,8,8)[0], 'old prior')
    check(t.apply('back to off',dict(back, A=(6,'rollback','a',4)),8,8)
          == (True,dict(A=None,H='h1')), 'revert disabled')
    check(not t.apply('restore blocked',{'A':(t.current['A'],'restore','a',None)},8,8)[0],
          'cannot restore authority')
    print('A=1..4 on/off/on/off, 5 failed, 6 both live, old delivery/retry held, rollback rights checked')


if __name__ == '__main__':
    test_study()
    test_grid()
    test_rejudge()
    test_identity()
    test_admission()
    test_limits()
    test_routes()
    test_publish()
    test_temporal()
    test_correction()
    test_switch()
