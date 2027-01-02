"""10D · 已授权 R-FERRY/V1 教学包的离线复算，只有本题支持逐项穷举。"""
import json
import re
import runpy
from hashlib import sha256
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction
from functools import cache
from itertools import product
from pathlib import Path

K = Path(__file__).resolve().parent
METHOD = 'ferry-effect/1'
# 固定方法的 32 项 N19 规范摘要。不得从本次可变的供稿或待验的 N20 推导。
V1_PROTOCOL_SHA256 = '6e8bd77252965bddd0418d72a53cfac368c8fdafd8e0f1ddb36335005f79191c'
KEY = ('match', 'actor', 'slot', 'source', 'window')


def unique(items):
    out = dict(items)
    if len(out) != len(items):
        raise ValueError('INVALID')
    return out


DESIGN = json.loads((K / '10A-data.json').read_text(encoding='utf-8'), object_pairs_hook=unique)
# V1 行动授权独立给定的任务边界。不能从后续到场或相邻行推断。
ACTION_WINDOWS = {
    ('FG-01','U',1,'a',1):(1488000,None),
    ('FG-02','U',1,'b',1):(1499000,1749000),
    ('FG-02','U',1,'c',2):(1749000,None),
    ('FG-03','U',1,'d',1):(1499000,None),
    ('FG-04','U',1,'e',1):(1489000,None),
    ('FG-05','U',1,'f',1):(1508000,None),
    ('FG-06','U',1,'g',1):(1509000,None)
}
# 结果层另外核对当次到场登记。撤销结果依据不改变上述行动授权。
RESULT_WINDOWS = dict(ACTION_WINDOWS)
CHOICE_KEYS = set(KEY) | set(('receipt_ms free_ms ready_ms deadline_ms travel_ms latest_ms slack_ms '
                              'eligible reason build fact option survey group path goal goal_ms orders '
                              'root route scan ordered_ms accepted_ms start_ms adopt').split())
PRIOR_VERSIONS = ('prefix_revision','goal_revision')
ACTION_COLUMNS = CHOICE_KEYS | {'start_conflict'}
CHOICE_VERSIONS = (*PRIOR_VERSIONS,'action_revision')
CHOICE_REFS = set('item context prefix goal prefix_override superseded action action_override scan'.split()) | set(CHOICE_VERSIONS)
RESULT_REFS = ('result','result_revision','result_override','result_conflict')


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def v1(record):
    """同一版本名仍须对应本题的全部规则，包括压线与时钟。"""
    try:
        return (type(record) is dict and type(record.get('stratum')) is list and
                sha256(canonical(record).encode()).hexdigest()==V1_PROTOCOL_SHA256)
    except (TypeError, ValueError):
        return False


def require_protocol(bundle, issuer):
    """只核方法登记，调用方另核读权和退役。此处不展开机会行和其他投影。"""
    try:
        valid = (type(bundle) is dict and bundle.get('protocol')==V1_PROTOCOL_SHA256
                 and v1(DESIGN.get('protocol')) and v1(issuer['data'].get('protocol'))
                 and issuer['protocol_ok'](bundle) is True)
    except (KeyError, TypeError, ValueError, AttributeError):
        valid = False
    check(valid,'protocol_conflict')


def require_revision(refs, field):
    check(field in refs, 'missing_revision')
    code = refs[field]
    check(type(code) is str and len(code)==64 and all(c in '0123456789abcdef' for c in code),
          'invalid_revision')


def fraction(value):
    return None if value is None else [value.numerator, value.denominator]


def rate(values):
    known = [v for v in values if v is not None]
    return [known.count(True), len(known)] if known else None


def difference(yes, no):
    return Fraction(*yes) - Fraction(*no) if yes and no else None


def appearance(choices, complete):
    if True in choices:
        return True
    if choices and complete and None not in choices:
        return False
    return None


def blind(raw):
    """只抽取封存候选。排除后效键时连字段值也不读取，取证顺序另在 10A 验。"""
    check(CHOICE_KEYS <= set(raw) <= ACTION_COLUMNS | {'arrival_ms','on_time','refs'} and 'refs' in raw,
          'unregistered_field')
    row = {k:raw[k] for k in raw if k in ACTION_COLUMNS}
    refs = raw['refs']
    check(isinstance(refs, dict) and set(refs) <= CHOICE_REFS | set(RESULT_REFS), 'refs')
    row['refs'] = {k:refs[k] for k in refs if k in CHOICE_REFS}
    return row


def canonical_root(orders, parents):
    """只追溯实见令串可达的边。不按重发后缀、时间或路线猜根。"""
    def valid(order):
        return type(order) is str and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*',order) is not None
    check(type(orders) is list and all(valid(order) for order in orders)
          and len(orders)==len(set(orders)),'order_sequence')
    if not orders:
        return None
    check(type(parents) is dict,'order_parent')
    roots=set()
    for order in orders:
        seen=set()
        while True:
            check(valid(order) and order not in seen,'order_parent')
            seen.add(order)
            if order=='m2r':
                check(parents.get(order)=='m2','order_parent')
            if order not in parents:
                roots.add(order)
                break
            check(order!='m2','order_parent')
            order=parents[order]
    check(len(roots)==1,'root')
    return roots.pop()


def chosen_root(row, order_at=None):
    actual=canonical_root(row['orders'],DESIGN.get('order_parent')) if order_at is None else order_at(row)
    check(row['root']==actual,'root')
    return actual


def unique_roots(rows):
    """先核全批根的归属，任何路线、资格或时点状态都不能先过滤。"""
    owners={}
    for row in rows:
        if row['root'] is None:
            continue
        check(type(row['root']) is str and row['root'],'root')
        window=tuple(row[k] for k in KEY)
        identity=(*window[:3],row['root'])
        check(owners.setdefault(identity,window)==window,'root_collision')


def attributed_start(row):
    """只用行动层原始实启和授权任务区间。不以 ready、最晚实启或到场登记代替归属。"""
    start=row['start_ms']
    check(start is None or type(start) is int and start>=0,'clock')
    outside=False
    if start is not None:
        key=tuple(row[k] for k in KEY)
        check(key in ACTION_WINDOWS,'task_binding')
        lower,upper=ACTION_WINDOWS[key]
        outside=start<lower or upper is not None and start>=upper
    check((row.get('start_conflict')=='OUTSIDE_TASK' if outside else 'start_conflict' not in row),
          'start_conflict')
    return None if outside else start


def choose(raw, *, order_at=None):
    """按逐窗目标、时限和行动复核选择。完整批次复核结束之前不接收结果列。"""
    check(CHOICE_KEYS | {'refs'} <= set(raw) <= ACTION_COLUMNS | {'refs'} and
          set(raw['refs']) <= CHOICE_REFS, 'early_outcome')
    r = deepcopy(raw)
    check(type(r['slot']) is int and type(r['window']) is int and
          [r[k] for k in KEY] in DESIGN['decisions'], 'identity')
    check((r['build'], r['option']) == ('G1', 'outer') and r['path'] in ('open','unknown','blocked')
          and type(r['survey']) is bool and r['match'] == r['group'], 'stratum')
    refs = r['refs']
    check(isinstance(refs, dict) and 'scan' in refs and
          all(refs.get(k) for k in ('prefix', 'action', 'goal', 'item', 'context')), 'evidence')
    for field in CHOICE_VERSIONS:
        require_revision(refs,field)
    check(refs['item']==DESIGN['intake_basis'][r['match']]['item'], 'item_binding')
    check(refs['context']=='g'+r['match'][-2:],'context')
    expected_goal = (['q1','E06.a'] if r['source']=='a' else
                     ['10A-data.json','window_goals','c','goal'] if r['source']=='c' else
                     ['intake.csv',refs['item'],'goal'])
    check(refs['goal']==expected_goal, 'goal_source')
    goal, formed = r['goal'], r['goal_ms']
    check(type(goal) is bool or goal is None, 'goal_type')
    check(r['route'] in ('outer', 'short', 'unknown'), 'route')
    chosen_root(r,order_at)
    check(r['scan'] in ('full', 'gap', 'unscanned', 'na'), 'scan')
    for name in ('receipt', 'free', 'ordered', 'accepted', 'start'):
        t = r[name + '_ms']
        check(t is None or type(t) is int and t >= 0, 'clock')
    s, f, d, travel = (r[n + '_ms'] for n in ('receipt', 'free', 'deadline', 'travel'))
    # V1 的外路有非零路程。空项仅表示无证据，不用摘要、别窗或常量补回。
    check(all(t is None or type(t) is int and t > 0 for t in (d, travel)), 'duration')
    bound = DESIGN['prior_binding']['known_from_ms'] if r['source']=='a' else s
    if goal is True:
        check(type(formed) is int and type(bound) is int and d is not None and 0 <= formed <= min(bound,d) and
              (s is None or formed <= s), 'goal_time')
    else:
        check(formed is None, 'unresolved_goal')
    ready = None if s is None or f is None else max(s, f)
    latest = None if d is None or travel is None else d - travel
    slack = None if ready is None or latest is None else latest - ready
    known = [t for t in (s,f) if t is not None]
    if goal is False or r['path'] == 'blocked':
        eligible, why = False, 'BLOCKED'
    elif (latest is not None and (latest < 0 or any(t > latest for t in known))
          or travel is None and d is not None and any(t >= d for t in known)):
        eligible, why = False, 'TOO_LATE'
    elif goal is None or r['path'] != 'open' or slack is None:
        eligible, why = None, 'PREFIX_GAP'
    else:
        eligible, why = True, 'ELIGIBLE'
    check(r['eligible'] is eligible and r['reason'] == why and
          canonical([r[k] for k in ('ready_ms', 'latest_ms', 'slack_ms')])
          == canonical([ready, latest, slack]), 'prefix')
    check((r['scan']=='na') == (eligible is not True), 'scan_scope')
    scan = refs['scan']
    superseded = refs.get('superseded', [])
    override = refs.get('prefix_override', {})
    if r['source'] == 'a':
        expected=['q1','E06.a','E06.b','E06.c']+(['E06.d'] if r['fact']=='F1' else [])
        check(r['orders']==['m1'] and r['route']=='outer' and
              refs['prefix']==expected and 'action_override' not in refs and
              refs['action']==['q2','E08.query','E08.order','E08.accept','E08.start','E08/start'],
              'point_binding')
        names = {'free_ms':'E06.c', 'receipt_ms':'E06.d'}
        check(len(override) <= 1 and all(k in names and r[k] == v for k,v in override.items())
              and superseded == [names[k] for k in override] and set(superseded) <= set(refs['prefix']),
              'override')
        check(r['fact'] in ('F1', 'F1-withdraw') and
              ('E06.d' in refs['prefix']) == (s is not None) == (r['fact'] == 'F1'), 'delivery')
        if eligible:
            check(type(scan) is dict and scan['id'] == 'C5' and scan['closed_ms'] == [ready, latest]
                  and scan['grant']['fact'] == r['fact'], 'certificate')
            def covers(span):
                if span is None:
                    return False
                check(type(span) is list and len(span) == 2 and all(type(t) is int for t in span)
                      and 0 <= span[0] <= span[1], 'scan_format')
                return span[0] <= ready <= latest <= span[1]
            covered = [covers(scan.get(field)) for field in ('coverage_closed_ms', 'action_closed_ms')]
            full = (scan['complete'] is True and scan['unresolved'] == 0 and scan['hits'] == []
                    and scan['shards'] == scan['scanned'] != [] and all(covered) and
                    (scan['cell'], scan['reason']) == ('KNOWN', 'EMPTY_COMPLETE'))
            check(r['scan'] == ('full' if full else
                  'unscanned' if scan['reason'] == 'UNSCANNED' else 'gap'), 'partial_scan')
            check(not (full and r['route']=='outer' and r['start_ms'] is not None
                       and ready<=r['start_ms']<=latest),'certificate_conflict')
        else:
            check(r['scan'] == 'na' and scan is None, 'unexpected_scan')
    else:
        locator=['signals.csv',r['match'],r['source']]
        check(r['fact']=='fv1' and 'prefix_override' not in refs and 'superseded' not in refs and
              refs['prefix']==[*locator,'receipt/free/deadline/travel/path'] and
              refs['action']==[*locator,'orders/route/start'] and
              scan==[*locator,'order_covered',r['scan']] and
              r['ordered_ms'] is None and r['accepted_ms'] is None,'track')
        if 'action_override' in refs:
            changes=refs['action_override']
            check(type(changes) is dict and changes and set(changes)<={'orders','route','order_covered','start'}
                  and all(type(v) is str for v in changes.values()),'action_override')
            if 'orders' in changes:
                check(changes['orders']=='+'.join(r['orders']),'action_override')
            if 'route' in changes:
                check(changes['route']==r['route'],'action_override')
            if 'order_covered' in changes:
                status=changes['order_covered']
                check(status in ('full','gap','unscanned') and r['scan'] in ('na',status),'action_override')
            if 'start' in changes:
                value=changes['start']
                check((not value and r['start_ms'] is None) or
                      (re.fullmatch('[0-9]+',value) and int(value)*1000==r['start_ms']),'action_override')
    start = attributed_start(r)
    adopt = None
    if eligible is not True:
        reason = 'no_opportunity' if eligible is False else 'eligibility_pending'
    elif r['route'] == 'outer' and start is not None and ready <= start <= latest:
        adopt, reason = True, 'timely_outer'
    elif r['route'] == 'unknown' and start is not None and ready <= start <= latest:
        reason = 'route_unknown'
    elif r['scan'] == 'full':
        adopt = False
        reason = ('other_route' if r['route'] == 'short' else
                  'late_outer' if r['route'] == 'outer' and start is not None and start > latest
                  else 'no_timely_start')
    else:
        reason = r['scan']
    check(r['adopt'] is adopt, 'choice')
    r.update(key=[r[k] for k in KEY], choice_reason=reason,
             effective_prefix=dict(refs=[x for x in refs['prefix'] if x not in superseded], test=override))
    return r


def task_entry(data, source):
    windows=data.get('task_windows')
    item=windows.get(source) if type(windows) is dict else None
    if type(item) is not dict or set(item)!={'key','open_ms','next_ms'}:
        return None
    own=next((list(key) for key in RESULT_WINDOWS if key[3]==source),None)
    if own is None or canonical(item['key'])!=canonical(own):
        return None
    return dict(key=own,open_ms=item['open_ms'],next_ms=item['next_ms'])


def permitted_key(issuer,scenario,source):
    check(type(source) is str and upstream(issuer,scenario),'DENIED')
    key=next((list(k) for k in ACTION_WINDOWS if k[3]==source),None)
    check(key is not None,'DENIED')
    directory=issuer['data']
    schedule=directory.get('schedule')
    decisions=directory.get('decisions')
    number=key[0][-2:]
    slot='ladder/'+number
    check(type(schedule) is dict and type(decisions) is list and
          not (scenario=='omit5' and slot=='ladder/05') and schedule.get(slot)==[key[0],'g'+number],'DENIED')
    assigned=[d for d in decisions if type(d) is list and len(d)>3 and d[3]==source]
    check(len(assigned)==1 and canonical(assigned[0])==canonical(key),'DENIED')
    return key


def order_reader(issuer, scenario='base'):
    """由受托方提供当前题内父关系，仅查被该窗实令引用的链。"""
    def order_at(row):
        source=row['source']
        key=permitted_key(issuer,scenario,source)
        check(canonical([row[k] for k in KEY])==canonical(key),'DENIED')
        try:
            return canonical_root(row['orders'],issuer['data'].get('order_parent'))
        finally:
            permitted_key(issuer,scenario,source)
    return order_at


def task_reader(issuer, scenario='base'):
    """内部已授权结果计算的本窗查询。未到结果层或没有到场点时不调用。"""
    def task_at(source):
        permitted_key(issuer,scenario,source)
        entry=task_entry(issuer['data'],source)
        permitted_key(issuer,scenario,source)
        return entry
    return task_at


def earliest_arrival(row, opened):
    """整队到场至少要满足任务开界、目标形成、送达和可调。实启另按可核原值约束。"""
    return max(t for t in (opened,row['goal_ms'],row['receipt_ms'],row['free_ms']) if t is not None)


def result_reason(row, point, *, task_at=None):
    """只在选择封存后用本窗授权证据判首达。按期截止和事前耗时不限定实绩归属。"""
    if point is None:
        return None
    check(type(point) is int and point >= 0, 'arrival')
    source = row['source']
    item = task_entry(DESIGN,source) if task_at is None else task_at(source)
    bounds = RESULT_WINDOWS.get(tuple(row['key']))
    if bounds is None:
        return 'WINDOW_UNKNOWN'
    opened, upper = bounds
    expected = dict(key=row['key'], open_ms=opened, next_ms=upper)
    if canonical(item) != canonical(expected):
        return 'WINDOW_UNKNOWN'
    lower = earliest_arrival(row,opened)
    start = row['start_ms']
    if point < lower:
        return 'BEFORE_WINDOW'
    if upper is not None and point >= upper:
        return 'AFTER_WINDOW'
    if start is not None:
        if start < lower or upper is not None and start >= upper:
            return 'START_OUTSIDE'
        if point < start:
            return 'BEFORE_START'
    return None


def finish(row, raw, *, task_at=None):
    require_revision(raw['refs'],'result_revision')
    ref = (['q8','E08.arrive'] if row['source']=='a' else
           ['signals.csv',row['match'],row['source'],'arrival'])
    check(raw['refs'].get('result')==ref and row['key']==[raw[k] for k in KEY], 'result_binding')
    refs, arrival, d = raw['refs'], raw['arrival_ms'], row['deadline_ms']
    # 由原值反算隔离决定。缺标、残留可见值或伪造原因均为交接冲突，不能默许改写。
    point, claimed = arrival, None
    if 'result_conflict' in refs:
        conflict = refs['result_conflict']
        check(type(conflict) is dict and set(conflict)=={'reason','raw_ms'} and
              type(conflict['reason']) is str and type(conflict['raw_ms']) is int and
              arrival is None, 'result_conflict')
        point, claimed = conflict['raw_ms'], conflict['reason']
    check(claimed == result_reason(row, point, task_at=task_at), 'result_conflict')
    if 'result_override' in refs:
        check(canonical(refs['result_override']) == canonical(dict(arrival_ms=point)), 'result_override')
    lag = None if arrival is None or d is None else arrival-d
    on_time = None if lag is None else lag <= 0
    check(raw['on_time'] is on_time, 'projection')
    row.update(arrival_ms=arrival, on_time=on_time, arrival_lag_ms=lag)
    for name in RESULT_REFS:
        if name in refs:
            row['refs'][name] = deepcopy(refs[name])
    return row


def window(raw, *, order_at=None, task_at=None):
    return finish(choose(blind(raw),order_at=order_at), raw,task_at=task_at)


def attempts(rows, *, order_at=None):
    """独立执行题也先查所有任务的根，完整重复见证不增重。"""
    rows=list(rows)
    for r in rows:
        check(type(r['slot']) is int and type(r['window']) is int and
              all(type(r[k]) is str and r[k].strip() for k in ('match','actor','source')),'identity')
        check('key' not in r or canonical(r['key'])==canonical([r[k] for k in KEY]),'identity')
        check(r['route'] in ('outer','short','unknown'),'route')
        chosen_root(r,order_at)
    unique_roots(rows)
    return execution_roots(rows)


def execution_roots(rows):
    """归属核完才选外路。无及时启动的全扫不能证明任务结束前始终没启动。"""
    ledger = {}
    witnesses = {}
    for r in rows:
        cancelled=r.get('cancelled_before_start',False)
        check(type(cancelled) is bool and cancelled==('termination' in r),'cancellation')
        t=r['start_ms']
        started=True if attributed_start(r) is not None else None
        if cancelled:
            proof=r['termination']
            check(r['root'] and t is None and type(proof) is dict and
                  set(proof)=={'key','root','coverage','cancel_ms','end_ms','restarted','no_start'} and
                  canonical(proof['key'])==canonical([r[k] for k in KEY]) and proof['root']==r['root']
                  and proof['no_start'] is True and proof['restarted'] is False,'cancellation')
            span=proof['coverage']
            check(type(span) is list and len(span)==2 and
                  all(type(v) is int and v>=0 for v in (*span,r.get('accepted_ms'),proof['cancel_ms'],proof['end_ms']))
                  and span[0]<=r['accepted_ms']<=proof['cancel_ms']<=proof['end_ms']<=span[1],'cancellation')
            started=False
        if r['root']:
            claim=(r['match'],r['actor'],r['slot'],r['root'])
            evidence=canonical([r['route'],r['orders'],r['eligible'],t,r.get('accepted_ms'),r.get('termination')])
            check(witnesses.setdefault(claim,evidence)==evidence,'incompatible_root')
        if not r['root'] or r['route'] != 'outer':
            continue
        key = [r[k] for k in ('match', 'actor', 'slot', 'root')]
        item = dict(key=key, window=[r[k] for k in KEY], orders=r['orders'], eligible=r['eligible'],
                    started=started, start_ms=r['start_ms'])
        if 'start_conflict' in r:
            item['start_conflict']=r['start_conflict']
        old = ledger.setdefault(tuple(key), item)
        check(old == item, 'root_collision')
    return [ledger[key] for key in sorted(ledger)]


def summarize_match(name, rows):
    admitted = [r for r in rows if r['eligible']]
    # 此题每局一个责任席。未知资格或其他窗未清点时，不能从仅有的否定推定整局未出现。
    complete = all(r['survey'] and r['eligible'] is not None for r in rows)
    choices = [r['adopt'] for r in admitted]
    cells = {}
    for code, arm in [('use', True), ('other', False), ('unknown', None)]:
        results = [r['on_time'] for r in admitted if r['adopt'] is arm]
        cells[code] = dict(yes=results.count(True), no=results.count(False),
                           unknown=results.count(None), mixed=True in results and False in results)
    status = 'IN' if admitted else ('PENDING' if any(r['eligible'] is None for r in rows) else 'OUT')
    return dict(match=name, status=status, windows=[r['key'] for r in rows], eligible=len(admitted),
                survey_complete=complete, appeared=appearance(choices, complete),
                adoption=rate(choices), outcomes=cells)


def completion_options(row, *, single_start=False):
    """只用已获准的行动时界与已核结果。不得为缺测行另开结果登记或采用隔离的原值。"""
    key=tuple(row[k] for k in KEY)
    check(row['eligible'] is True and key in ACTION_WINDOWS,'completion_scope')
    opened,upper=ACTION_WINDOWS[key]
    lower=earliest_arrival(row,opened)
    start=row['start_ms']
    conflict=row['refs'].get('result_conflict',{}).get('reason')
    # 若任何实际结果点都不能归到这一次任务，先核归属。不能把这类空格当作失败。
    if ('start_conflict' in row or conflict in ('WINDOW_UNKNOWN','START_OUTSIDE')
            or start is not None and start<lower
            or upper is not None and (lower>=upper or start is not None and start>=upper)):
        return []
    earliest=start if start is not None else lower
    if row['on_time'] is not None:
        outcomes=[row['on_time']]
    elif earliest<=row['deadline_ms']:
        outcomes=[False,True]
    else:
        # 包含最终未到的配置，只排除按期假设，不给已观察的 on_time 赋值。
        outcomes=[False]
    if row['adopt'] is not None:
        uses=[row['adopt']]
    else:
        # V1 问是否曾在窗内启动外路。未扫区里可能另有一次启动，不能覆盖已证启动。
        # 另做只许本次启动的条件对照。两种算法都不增加事实、命令根或机会。
        latest=row['latest_ms']
        if upper is not None:
            latest=min(latest,upper-1)
        if row['arrival_ms'] is not None:
            latest=min(latest,row['arrival_ms'])
        if row['scan']=='full':
            can_use=row['route']=='unknown' and start is not None and lower<=start<=latest
        else:
            check(row['scan'] in ('gap','unscanned'),'completion_scan')
            # 同一毫秒不能另启近路和外路。已见未明路线可在原点补明。
            can_use=lower<=latest and not (row['route']=='short' and lower==start==latest)
            if single_start:
                # 仅此对照把有证路线和实启当成唯一一次，二者均不得替换。
                can_use=row['route']!='short' and lower<=(start if start is not None else lower)<=latest
        uses=[False,True] if can_use else [False]
    return list(product(uses,outcomes))


def scenarios(rows, *, single_start=False):
    """只在已列、已合格的机会中补全缺格。每行一组允许的 (选择,结果)，不生成事件。"""
    rows=list(rows)
    check(type(single_start) is bool,'completion_method')
    if not rows:
        return None, [], 0
    check(len({tuple(r[k] for k in KEY) for r in rows})==len(rows),'duplicate_window')
    unique_roots(rows)
    choices=[completion_options(row,single_start=single_start) for row in rows]
    if not all(choices):
        return None, [], 0
    values, trials = [], []
    for pairs in product(*choices):
        use = rate(t for a, t in pairs if a)
        other = rate(t for a, t in pairs if not a)
        delta = difference(use, other)
        if delta is not None:
            values.append(delta)
        patches = [dict(key=r['key'], adopt=a, on_time=t) for r, (a, t) in zip(rows, pairs)
                   if r['adopt'] is None or r['on_time'] is None]
        trials.append(dict(hypotheses=patches, use_arrival=use,
                           other_arrival=other, delta=fraction(delta)))
    bounds = [fraction(min(values)), fraction(max(values))] if values else None
    return bounds, trials, len(trials) - len(values)


def checked_choices(raw, freeze, choice_digest, order_at):
    choices = [blind(r) for r in raw]
    verified = [choose(r) if order_at is None else choose(r,order_at=order_at) for r in choices]
    check(len({tuple(r['key']) for r in verified}) == len(verified), 'duplicate_window')
    unique_roots(verified)
    if freeze is not None or choice_digest is not None:
        stamp = sha256(canonical(dict(freeze=freeze,rows=choices)).encode()).hexdigest()
        check(freeze and choice_digest == stamp, 'choice_seal')
    return verified


def tabulate(raw, freeze=None, choice_digest=None, *, task_at=None, order_at=None):
    # 纯逐窗算术没有 N20 和当前读权。复用或交回报告另须整包核登记。
    check(v1(DESIGN.get('protocol')),'protocol_conflict')
    raw = list(raw)
    verified = checked_choices(raw,freeze,choice_digest,order_at)
    roots = execution_roots(verified)
    windows = sorted((finish(r,src,task_at=task_at) for r,src in zip(verified,raw,strict=True)),key=lambda r:r['key'])
    grouped = defaultdict(list)
    for r in windows:
        grouped[r['match']].append(r)
    matches = [summarize_match(n, rows) for n, rows in grouped.items()]
    games = [m for m in matches if m['eligible']]
    weights = [Fraction(*m['adoption']) for m in games if m['adoption']]
    admitted = [r for r in windows if r['eligible']]
    use = rate(r['on_time'] for r in admitted if r['adopt'] is True)
    other = rate(r['on_time'] for r in admitted if r['adopt'] is False)
    bounds, trials, undefined = scenarios(admitted)
    # 每个集合按完整机会键定位。合格窗恰分为四类，单项统计仍保留另一个字段缺失的行。
    cells = {name: [r['key'] for r in admitted if (r['adopt'] is None) == x
                    and (r['on_time'] is None) == y]
             for name, x, y in [('choice', True, False), ('arrival', False, True), ('both', True, True)]}
    cells.update(eligibility=[r['key'] for r in windows if r['eligible'] is None],
                 appearance=[m['match'] for m in games if m['appeared'] is None],
                 execution=[r['key'] for r in roots if r['started'] is None])
    complete = [r for r in admitted if r['adopt'] is not None and r['on_time'] is not None]
    result = dict(games=len(games), eligible=len(admitted), both=len(complete),
                joint_games=len({r['match'] for r in complete}),
                adoption=rate(r['adopt'] for r in admitted),
                appearance=rate(m['appeared'] for m in games),
                equal_match=fraction(sum(weights) / len(weights) if weights else None),
                execution=rate(r['started'] for r in roots),
                eligible_execution=rate(r['started'] for r in roots if r['eligible']),
                arrival=rate(r['on_time'] for r in admitted), use_arrival=use, other_arrival=other,
                delta=fraction(difference(use, other)), bounds=bounds, undefined=undefined,
                counterexamples=dict(timely_but_failed=[r['key'] for r in complete if r['adopt'] and not r['on_time']],
                                     other_but_met=[r['key'] for r in complete if not r['adopt'] and r['on_time']]),
                unscanned=[r['key'] for r in windows if r['scan'] == 'unscanned'],
                unknown=cells, windows=windows, matches=matches, attempts=roots, trials=trials)
    missing = {'adoption':'no_known_choice', 'appearance':'no_classified_match',
               'equal_match':'no_seat_value', 'execution':'no_classified_root',
               'eligible_execution':'no_classified_eligible_root', 'arrival':'no_known_outcome',
               'use_arrival':'no_known_use_outcome', 'other_arrival':'no_known_other_outcome',
               'delta':'empty_arm', 'bounds':'no_defined_completion'}
    result['unavailable'] = {k: v if admitted or k == 'execution' else 'no_eligible_window'
                             for k,v in missing.items() if result[k] is None}
    if admitted and not trials:
        result['unavailable']['bounds']='unresolved_task_binding'
    return result


@cache
def source_service():
    """演算进程的来源实例。只缓存服务引用，每次使用仍要读取当前许可。"""
    return runpy.run_path(str(K / '10A.py'))


def upstream(issuer, scenario):
    """原模板和当前签发由受托资料方分别核验。无法取得明确许可即拒绝。"""
    try:
        return issuer['upstream_ok'](scenario,'full') is True
    except (KeyError, ValueError, TypeError, AttributeError, PermissionError):
        return False


def evaluate(a, *, issuer=None):
    """仅接收 10A 服务本轮交付的原包。issuer 由服务内部注入，不是报文字段。"""
    if issuer is None:
        issuer = source_service()
    check(type(a) is dict and upstream(issuer,a.get('scenario')), 'DENIED')
    scenario = a['scenario']
    try:
        return verified_report(a,issuer)
    finally:
        # 重算中途失权覆盖原有结论或来源冲突，不得以旧件继续发出。
        check(upstream(issuer,scenario),'DENIED')


def source_index(bundle):
    """仅取资料方的原件登记。多视角、多副本不增加独立机会。"""
    identities, games, index = set(), set(), []
    for game in bundle['intake']:
        check(game['match'] not in games,'duplicate_match')
        games.add(game['match'])
        check(type(game['items']) is list and
              DESIGN['intake_basis'][game['match']]['item'] in game['items'],'item_binding')
        for item in game['items']:
            check(type(item) is str and item.strip() and item not in identities,'duplicate_item')
            identities.add(item)
        index.append({k:v for k,v in game.items() if k not in ('status','unselected')})
    return sha256(canonical(index).encode()).hexdigest()


def same_packet(a, trusted):
    """完整来源复核。仅受托签发与读取服务可据已核票把来源换版解释成退役。"""
    check(a.get('protocol')==trusted.get('protocol')==V1_PROTOCOL_SHA256,'protocol_conflict')
    source_index(trusted)
    # 独立按资格交接的原序重算。只用当时可核的五元键、前缀和目标，不能混入行动或结果。
    prior=[]
    for row in trusted['rows']:
        for name in PRIOR_VERSIONS:
            require_revision(row['refs'],name)
        prior.append([[row[k] for k in KEY],*(row['refs'][k] for k in PRIOR_VERSIONS)])
    check(trusted.get('source_revision')==sha256(canonical(prior).encode()).hexdigest(),'source_binding')
    if canonical(a)==canonical(trusted):
        return
    # 旧票绑定 observed_digest。单改旧包内容或伪造外层摘要不能冒充合法换版。
    def stamp(skip):
        return sha256(canonical({k:v for k,v in a.items() if k not in skip}).encode()).hexdigest()
    check(a.get('digest')==stamp({'digest'}) and
          a.get('observed_digest')==stamp({'digest','observed_digest','scenario','simulation'}),
          'source_conflict')
    check(a['observed_digest']==trusted['observed_digest'],'source_replaced')
    raise ValueError('source_conflict')


def current_packet(a,issuer):
    """先筛来包显式冲突，不用未核的令串查询受托父表。现件复核通过后才比整包。"""
    check(upstream(issuer,a['scenario']),'DENIED')
    require_protocol(a,issuer)
    rows=[blind(r) for r in a['rows']]
    unique_roots(rows)
    # 只用来件可见的令及固定别名。现行多级关系由来源按实际授权行独立重取。
    claims=[]
    for row in rows:
        check(type(row['orders']) is list,'order_sequence')
        for order in row['orders']:
            root=canonical_root([order],{'m2r':'m2'})
            claims.append(dict(row,root=root))
    unique_roots(claims)
    trusted=issuer['build'](a['scenario'])
    require_protocol(trusted,issuer)
    checked_choices(trusted['rows'],trusted['freeze'],trusted['choice_digest'],order_reader(issuer,a['scenario']))
    same_packet(a,trusted)
    return trusted


def index_stamp(a, issuer):
    """受托登记含逐窗目标和前缀修订，不读取行动、到达，也不另取 q1。"""
    scene=a['scenario']
    check(upstream(issuer,scene),'DENIED')
    require_protocol(a,issuer)
    current=issuer['roster'](scene)
    check(upstream(issuer,scene),'DENIED')
    require_protocol(a,issuer)
    return (issuer['source_digest'](current['intake']),sha256(canonical(current).encode()).hexdigest(),
            current['source_revision'])


def confirm_index(a, issuer, before):
    """仅限完整读口在同批取齐并比对受托包后使用。未揭晓的阶段不查询后续修订。"""
    after=index_stamp(a,issuer)
    if (before!=after or source_index(a)!=after[0] or a.get('source_revision')!=after[2]
            or issuer['revisions_equal'](a) is not True):
        # 仅名册改变不足以认定合法换版。逐件与本窗明细复核，未裁决矛盾必须先隔离。
        current_packet(a,issuer)
        raise ValueError('source_conflict')
    # 复核途中的登记变化也停止交付，即使资料行和先前的末验值都没变。
    require_protocol(a,issuer)


def verified_report(a, issuer):
    check(type(a) is dict and type(a.get('scenario')) is str
          and a['scenario'] in issuer['CHANGES'] | issuer['GOAL_CASES'], 'registration')
    before=index_stamp(a,issuer)
    build = issuer['build']
    current_packet(a,issuer)
    original=a
    if a['scenario'] == 'whatif':
        base = build()
        require_protocol(base,issuer)
        check(canonical(a['rows']) == canonical(base['rows']), 'branch_conflict')
        a = base
    require_protocol(a,issuer)
    check((a['study'], a['rev'], a['use']) == ('R-FERRY', 'V1', 'study'), 'registration')
    report = {k: a[k] for k in ('study', 'rev', 'snapshot', 'fingerprint', 'digest', 'epoch',
                                'watermark', 'branch', 'protocol', 'freeze', 'choice_digest', 'observed_digest')}
    report.update(method=METHOD, scope='synthetic-only', use='study', inference='descriptive_only',
                  interval=None, recommendation=None, **tabulate(a['rows'],a['freeze'],a['choice_digest'],
                                                               order_at=order_reader(issuer,original['scenario']),
                                                               task_at=task_reader(issuer,original['scenario'])))
    confirm_index(original,issuer,before)
    return report


def summary(report):
    check(v1(DESIGN.get('protocol')) and report.get('protocol')==V1_PROTOCOL_SHA256
          and (report.get('study'),report.get('rev'),report.get('method'))==('R-FERRY','V1',METHOD),
          'protocol_conflict')
    fields = ('study', 'rev', 'branch', 'epoch', 'watermark', 'fingerprint', 'method', 'scope',
              'inference', 'interval', 'recommendation',
              'games', 'eligible', 'both', 'joint_games', 'adoption', 'appearance', 'equal_match',
              'execution', 'eligible_execution', 'arrival', 'use_arrival', 'other_arrival', 'delta',
              'bounds', 'undefined', 'unavailable')
    data = {k: report[k] for k in fields}
    data['missing'] = {k: len(v) for k, v in report['unknown'].items()}
    data['unscanned'] = len(report['unscanned'])
    data['excluded'] = sum(r['eligible'] is False for r in report['windows'])
    return data


if __name__ == '__main__':
    source = source_service()['build']
    print(json.dumps(evaluate(source()), ensure_ascii=False, indent=2))
