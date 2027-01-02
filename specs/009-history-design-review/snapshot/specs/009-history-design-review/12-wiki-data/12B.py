"""009 r1 T041～042. Small teaching calculations only. No publication or I/O on import."""
import csv
import json
import math
import re
from copy import deepcopy
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path
from weakref import WeakKeyDictionary

K = Path(__file__).resolve().parent
ROOT = K.parents[2]
W = ROOT / 'outputs/design-pilot/kpx-01/12/0002/out'
ECO = K.parent / '09-ai-review/economy.json'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def inputs(name):
    return {k: v for k, v in read(W/'vectors.json')[name].items() if k != 'expected'}


def check(valid):
    if not valid:
        raise ValueError('invalid_request')


def exact(a, b):
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)


def keys(obj, fields):
    check(type(obj) is dict and set(obj) == set(fields.split()))


def count(*values):
    check(all(type(v) is int and v >= 0 for v in values))


def ref(kind, code):
    return dict(kind=kind, id=code, revision=1)


def amount(value, unit):
    return dict(value=value, unit=unit, step=1)


def supplies(food, gold):
    return dict(food=amount(food, 'food'), gold=amount(gold, 'gold'))


def jobs():
    return job_data(inputs('tech'))


def job_data(t):
    return {k: (sec*1000, food, gold) for k, (sec, food, gold) in
            zip('ABCD', [*zip(t['work_s'], t['food'], t['gold'], strict=True), t['D']], strict=True)}


def facilities(state, running=False):
    seats = state['facilities']
    check(type(seats) is list and len(seats) in (1, 2))
    free = {}
    for seat in seats:
        keys(seat, 'slot type free_ms')
        i, t = seat['slot'], seat['free_ms']
        count(i)
        check(i not in free and 1 <= i <= len(seats))
        check(exact(seat['type'], ref('BuildingType', 'lab')))
        if running:
            check(exact(t, None if i == 1 else 0))
        else:
            count(t)
        free[i] = t
    return free


def context_header(c):
    keys(c, 'scenario_mode actor at_ms state')
    check(c['scenario_mode'] == 'hypothetical')
    count(c['at_ms'])
    return c['at_ms'], c['state']


def validate_resume(context,*,table=None):
    at, s = context_header(context)
    check(exact(context['actor'], ref('Civilization', 'a')))
    keys(s, 'facilities food gold completed deadline_ms running')
    check(s['completed'] == [])
    count(s['deadline_ms'], s['food'], s['gold'])
    facilities(s, True)
    r = s['running']
    keys(r, 'task generation technology slot paid progress_ms checked_ms')
    length, food, gold = (jobs() if table is None else table)['A']
    p = r['progress_ms']
    if p is not None:
        count(p)
        check(p <= at and p < length)
    check(exact(r, dict(task='drill-a', generation=1, technology=ref('Technology', 'A'),
                        slot=1, paid=dict(food=food, gold=gold), progress_ms=p, checked_ms=at)))


def pending(s):
    work, food, gold = zip(jobs()['B'], jobs()['C'])
    due = supplies(sum(food), sum(gold))
    missing = supplies(max(0, sum(food)-s['food']), max(0, sum(gold)-s['gold']))
    tail = max(work) if len(s['facilities']) == 2 else sum(work)
    return due, missing, tail


def _resume_result(original):
    at, s = original['selector']['at_ms'], original['selector']['state']
    due, tail = supplies(**original['due']), original['tail_ms']
    check(all(s[k]>=v for k,v in original['due'].items()))
    work, p = original['work']['A'], s['running']['progress_ms']
    ends = [min(at, work-1), 0] if p is None else [p, p]
    remaining = [work-x+tail for x in ends]
    finish = [at+t for t in remaining]
    margin = [s['deadline_ms']-t for t in reversed(finish)]
    feasible = True if margin[0] >= 0 else False if margin[1] < 0 else None
    return dict(route='B+C', remaining_ms=remaining, finish_ms=finish, margin_ms=margin,
                feasible=feasible, due=due)


def _resume_classroom():
    """Internal single-use handoff. Caller checks payment but cannot supply a replacement snapshot."""
    class Ticket:
        __slots__=('__weakref__',)
    active = WeakKeyDictionary()

    def precheck(context,given=''):
        scan = resume_inputs(context,given)
        token = Ticket()
        active[token] = (scan,deepcopy(scan))
        return scan,token

    def run(context,*,checked=None,given=''):
        if checked is None:
            check(given=='')
            return _resume_result(resume_inputs(context))
        check(type(checked) is Ticket and checked in active)
        scan,frozen = active.pop(checked)
        check(exact(scan,frozen) and exact(context,frozen['selector']) and given==frozen['conditions'])
        return _resume_result(frozen)

    return precheck,run


resume_precheck,resume = _resume_classroom()


def closure(goals, requires, done=()):
    needed = set()

    def visit(t, path):
        if t in done or t in needed:
            return
        if t in path:
            raise ValueError('cycle ' + '>'.join((*path, t)))
        for p in requires[t]:
            visit(p, (*path, t))
        needed.add(t)
    for g in goals:
        visit(g, ())
    return sorted(needed)


PREREQ = {'A': (), 'B': ('A',), 'C': ('A',), 'D': ()}


def plan(goals, at, free, done=(), requires=PREREQ, *, all_orders=False, table=None):
    """Enumerate every legal order and assignment for constant-rate, prepaid-capable drills."""
    todo = closure(goals, requires, done)
    if table is None:
        table = jobs()
    check(bool(free))
    due = [sum(table[t][i] for t in todo) for i in (1, 2)]
    options = []
    for order in permutations(todo):
        for slots in product(sorted(free), repeat=len(order)):
            ends = dict.fromkeys(done, at)
            occupied, timeline = free.copy(), []
            for t, i in zip(order, slots):
                if not set(requires[t]).issubset(ends):
                    break
                start = max([at, occupied[i]] + [ends[p] for p in requires[t]])
                occupied[i] = ends[t] = start + table[t][0]
                timeline.append((t, i, start, ends[t]))
            else:
                options.append((max(ends.values(), default=at), timeline))
    if all_orders:
        return sorted(options)
    finish, timeline = min(options)
    return dict(due=due, finish=finish, timeline=timeline)


def route_inputs(c):
    at, s = context_header(c)
    keys(s, 'facilities food gold completed deadline_ms')
    free = facilities(s)
    count(s['food'], s['gold'])
    deadline = s['deadline_ms']
    if deadline is not None:
        count(deadline)
    done = s['completed']
    check(type(done) is list)
    check(all(any(exact(t, ref('Technology', j)) for j in PREREQ) for t in done))
    done = [t['id'] for t in done]
    check(len(set(done)) == len(done))
    unknown = c['actor'] is None
    a = exact(c['actor'], ref('Civilization', 'a'))
    check(unknown or a or exact(c['actor'], ref('Civilization', 'b')))
    return at, free, deadline, done


def route_value(c):
    return route_with_scan(c)[:2]


def damage(building, effective, extra=0, armor=None):
    c = inputs('combat')
    a, b = c['attack']
    a += c['upgrade'][1] if effective else 0
    x, y = c['armor'] if armor is None else armor
    if x is None or (building and y is None):
        return None
    base = max(0, a-x)
    channel = max(0, b+extra-y) if building else 0
    return max(1, math.floor((base+channel)*Q(3, 2)))


def hit_value(c):
    keys(c, 'scenario_mode actor target at_ms state')
    check(c['scenario_mode'] == 'hypothetical' and exact(c['actor'], ref('UnitType', 'archer')))
    s = c['state']
    keys(s, 'tech effective_ms hits')
    count(c['at_ms'], s['hits'])
    check(exact(s['tech'], ref('Technology', 'attack')))
    target, t = c['target'], s['effective_ms']
    if t is not None:
        count(t)
    if target is None:
        return 'unverified', {'gap': 'target'}
    building = exact(target, ref('BuildingType', 'target'))
    check(building or exact(target, ref('UnitType', 'target')))
    if t is None or s['hits'] != 1:
        return 'unverified', {'gap': 'effective_ms' if t is None else 'projectile_rule'}
    return 'ok', {'hypothesis': {'damage': amount(damage(building, t <= c['at_ms']), 'hp')}}


# Omission selects the original private exercise. An explicitly absent course
# must never re-open the original file on behalf of a different reader.
_EXERCISE = object()
ROUTE_MAX = (1 << 63) - 1
ROUTE_MIN = -(1 << 63)
COURSE_FIELDS = ('distance_u', 'duration_ms', 'latest_ms', 'margin_ms', 'arrival_ms')


def travel_value(c, *, course=_EXERCISE):
    keys(c, 'scenario_mode actor target at_ms state')
    check(c['scenario_mode'] == 'hypothetical' and exact(c['actor'], ref('UnitType','courier')))
    check(exact(c['target'], ref('Map','drill')))
    count(c['at_ms'])
    check(c['at_ms'] <= ROUTE_MAX)
    s = c['state']
    keys(s, 'route terrain clear party same_speed')
    check(s['route'] in ('outer','short'))
    check(s['terrain'] is None or exact(s['terrain'], ref('TerrainType','road')))
    check(all(s[k] is None or type(s[k]) is bool for k in ('clear','same_speed')))
    if s['party'] is not None:
        count(s['party'])
    if s['clear'] is False or s['same_speed'] is False or s['party'] not in (None, 4):
        return 'inapplicable', {'limitations': ['outside_movement_conditions']}
    for key in ('terrain','clear','party','same_speed'):
        if s[key] is None:
            return 'unverified', {'gap': key}
    if course is _EXERCISE:
        result = fg(route=s['route'], ready_ms=c['at_ms'], required=('duration_ms',))
    else:
        check(type(course) is dict and exact(course.get('ref'), ref('GameRule', s['route']+'1')))
        result = course_fg(course, ready_ms=c['at_ms'], required=('duration_ms',))
    duration = result['duration_ms']
    if duration is None:
        return 'unverified', {'gap':'duration_out_of_range'}
    return 'ok', {'hypothesis': {'duration': amount(duration, 'ms')}}


def evaluate(field, context, *, course=_EXERCISE):
    try:
        check(field == 'route.travel_ms' or course is _EXERCISE)
        if field == 'stats.compare':
            return compare(context)
        if field == 'hit.hp':
            return hit_value(context)
        if field == 'research.route':
            return route_value(context)
        if field == 'route.travel_ms':
            return travel_value(context, course=course)
        check(field == 'research.resume')
        scan,ticket = resume_precheck(context)
        s = scan['selector']['state']
        due = supplies(**scan['due'])
        missing = supplies(**{k:max(0,v-s[k]) for k,v in scan['due'].items()})
        if any(q['value'] for q in missing.values()):
            return 'ok', {'hypothesis': dict(feasible=False, route='B+C', due=due, shortage=missing)}
        data = {'hypothesis': resume(context,checked=ticket)}
        if s['running']['progress_ms'] is None:
            return 'unverified', dict(data, gap='progress_ms')
        return 'ok', data
    except ValueError:
        return 'invalid_request', None


def course_fg(course, *, ready_ms=1512000, deadline_ms=1560000, extra_ms=0, required=COURSE_FIELDS):
    """Pure arithmetic for one approved A.route result. No lookup or repair."""
    check(type(required) is tuple and required and all(k in COURSE_FIELDS for k in required)
          and len(set(required))==len(required))
    keys(course, 'ref distance unit rules')
    obj, distance = course['ref'], course['distance']
    check(type(obj) is dict and obj.get('id') in ('outer1', 'outer2', 'short1', 'short2'))
    check(exact(obj, ref('GameRule', obj['id'])) and course['unit'] == 'illustrative_distance')
    check(type(distance) is int and 1 <= distance <= ROUTE_MAX)
    rules = course['rules']
    expected = dict(preparation_ms=0, rounding='ceil_ms', endpoint='inclusive',
                    party=4, motion='same_speed_clear_outer')
    if obj['id'].startswith('short'):
        expected['short_only_if_clear'] = True
    check(type(rules) is dict and set(rules) == set(expected) | {'speed_u_per_s'})
    check(all(exact(rules[k], v) for k, v in expected.items()))
    speed = rules['speed_u_per_s']
    count(ready_ms, deadline_ms, extra_ms, speed)
    check(1 <= speed <= ROUTE_MAX)
    check(max(ready_ms,deadline_ms,extra_ms) <= ROUTE_MAX)
    result = dict.fromkeys(required)
    if 'distance_u' in result:
        result['distance_u'] = distance
        if len(result)==1:
            return result
    # Integer arithmetic is exact even when the product does not fit int64.
    duration = (distance*1000 + speed-1)//speed + rules['preparation_ms'] + extra_ms
    if duration > ROUTE_MAX:
        return result
    if 'duration_ms' in result:
        result['duration_ms'] = duration
    if 'latest_ms' in result or 'margin_ms' in result:
        latest = deadline_ms-duration  # both operands are in [0, ROUTE_MAX]
        if 'latest_ms' in result:
            result['latest_ms'] = latest
        if 'margin_ms' in result:
            margin = latest-ready_ms
            if ROUTE_MIN <= margin <= ROUTE_MAX:
                result['margin_ms'] = margin
    if 'arrival_ms' in result:
        arrival = ready_ms+duration
        if arrival <= ROUTE_MAX:
            result['arrival_ms'] = arrival
    return result


def fg(build='G1', route='outer', ready_ms=1512000, deadline_ms=1560000, extra_ms=0,
       speed=None, distance=None, *, required=COURSE_FIELDS):
    """Standalone exercise tied to the original W material and optional substitutions."""
    check(build in ('G1','G2') and route in ('outer','short'))
    book = read(W/'fixture.json')
    check(type(book) is dict)
    check(book.get('program') == 'fixed_route_drill' and book.get('unit') == 'illustrative_distance')
    if distance is None:
        layouts = book.get('layouts')
        check(type(layouts) is dict and type(layouts.get(build)) is dict)
        distance = layouts[build].get(route+'_u')
    check(type(distance) is int and 1 <= distance <= ROUTE_MAX)
    rules = book.get('rules')
    check(type(rules) is dict)
    fields = ['speed_u_per_s','preparation_ms','rounding','endpoint','party','motion']
    if route == 'short':
        fields.append('short_only_if_clear')
    selected = {k:rules.get(k) for k in fields}
    if speed is not None:
        selected['speed_u_per_s'] = speed
    course = dict(ref=ref('GameRule',route+build[-1]), distance=distance,
                  unit=book.get('unit'), rules=selected)
    return course_fg(course, ready_ms=ready_ms, deadline_ms=deadline_ms, extra_ms=extra_ms,
                     required=required)


def ec(plan, deposit_ms, slots, prior=None):
    """Decision inputs only. No outcome, instruction or delivered goods argument."""
    check(prior is None or type(prior) is bool)
    count(slots)
    check(slots in (1, 2))
    at, deadline = plan['decision'], plan['deadline']
    wood, receipt = plan['wood']-plan['held'], plan['deposit']
    if deposit_ms is not None:
        count(deposit_ms)
    if deposit_ms is None or (deposit_ms == at and prior is None):
        available = [wood, wood+receipt]
    else:
        available = [wood + receipt*int(deposit_ms < at or (deposit_ms == at and prior is True))]*2
    work = plan['research_ms']
    finish = at + max(plan['build_ms'], sum(work) if slots == 1 else max(work)) + plan['train_ms']
    allowed = [v >= plan['price'] and finish <= deadline for v in available]
    return dict(available=available, finish_ms=finish,
                eligible=allowed[0] if allowed[0] == allowed[1] else None,
                latest_start=deadline-plan['build_ms']-plan['train_ms'])


def prove(label, actual, expected):
    if not exact(actual, expected):
        raise AssertionError((label, actual, expected))
    print(label, json.dumps(actual, ensure_ascii=False, separators=(',', ':')))


def rejected(label, operation):
    try:
        operation()
    except (AssertionError, ValueError) as error:
        print(label, 'rejected', type(error).__name__)
        return
    raise AssertionError('false report accepted: '+label)


def scheduling():
    ports = read(W/'ports.json')
    active = read(K/'resume.json')
    for item in [*ports[:10], active]:
        r, e = item['request'], item['expect']
        q = r['query']
        v = evaluate(q['field'], q['context'])
        prove(r['request'], v, [e['status'], e['data']])
    c = ports[6]['request']['query']['context']
    later = dict(c, at_ms=5000)
    prove('relative time', route_value(later), ['ok', {'hypothesis': {'route':'B+C',
          'feasible':False, 'finish':amount(42000,'ms')}}])
    unstarted = plan('BC', 0, {1: 0, 2: 0})
    prove('A+B+C', unstarted, {'finish': 42000, 'due': [90, 60],
          'timeline': [['A', 1, 0, 12000], ['B', 1, 12000, 32000], ['C', 2, 12000, 42000]]})
    for done in ([], ['A']):
        ms = [plan('BC', 0, dict.fromkeys(range(1, n+1), 0), done) for n in (2, 1)]
        prove('A-ready='+str(bool(done)), [[v['finish'], *v['due']] for v in ms],
              [[30000, 50, 60], [50000, 50, 60]] if done else [[42000, 90, 60], [62000, 90, 60]])
    cyclic = dict(PREREQ, A=('B',))
    rejected('A>B>A', lambda: plan('BC', 0, {1: 0}, requires=cyclic))
    prove('D independent', plan('D', 0, {1: 0}, requires=cyclic)['finish'], 45000)
    prove('wait lab2', plan('BC', 0, {1: 0, 2: 30000})['finish'], 50000)
    single = deepcopy(c)
    single['state']['facilities'].pop()
    rejected('critical path sold as executable', lambda: prove(
        'one lab', evaluate('research.route', single)[1]['hypothesis']['finish']['value'], 42000))
    # Distinguish structural invalidity from a qualified failure.
    c0 = active['request']['query']['context']
    for n, p, remaining, finish, margin, yes in [
            (2, 5000, [37000]*2, [42000]*2, [3000]*2, True),
            (1, 5000, [57000]*2, [62000]*2, [-17000]*2, False),
            (2, None, [37000, 42000], [42000, 47000], [-2000, 3000], None),
            (1, None, [57000, 62000], [62000, 67000], [-22000, -17000], False),
            (2, 0, [42000]*2, [47000]*2, [-2000]*2, False),
            (2, 2000, [40000]*2, [45000]*2, [0]*2, True)]:
        test = deepcopy(c0)
        test['state']['facilities'] = test['state']['facilities'][:n]
        test['state']['running']['progress_ms'] = p
        status, data = evaluate('research.resume', test)
        v = data['hypothesis']
        prove(f'resume {n}/{p}', [status, data.get('gap'), v['remaining_ms'], v['finish_ms'],
                                 v['margin_ms'], v['feasible'], v['due']],
              ['unverified' if p is None else 'ok', 'progress_ms' if p is None else None,
               remaining, finish, margin, yes, supplies(50, 60)])
    for at, p, ends in [(0, None, [42000, 42000]), (12000, None, [42001, 54000]),
                       (12000, 11999, [42001, 42001])]:
        t = deepcopy(c0)
        r = t['state']['running']
        t['at_ms'] = r['checked_ms'] = at
        r['progress_ms'] = p
        prove('bounds', resume(t)['finish_ms'], ends)
    invalid = []
    for key, value in [('slot', True), ('generation', True), ('progress_ms', 5001),
                       ('progress_ms', -1), ('checked_ms', 4999), ('mystery', 1),
                       ('paid', {'food': 39, 'gold': 0}), ('progress_ms', False)]:
        t = deepcopy(c0)
        t['state']['running'][key] = value
        invalid.append(t)
    for field, bad in [('food', True), ('completed', [ref('Technology', 'A')]),
                       ('facilities', c['state']['facilities']), ('deadline_ms', None)]:
        t = deepcopy(c0)
        t['state'][field] = bad
        invalid.append(t)
    prove('invalid', [evaluate('research.resume', t)[0] for t in invalid], ['invalid_request']*12)
    poor = deepcopy(c0)
    poor['state']['food'] -= 1
    prove('underfunded', evaluate('research.resume', poor), ['ok', {'hypothesis': {
        'route': 'B+C', 'feasible': False, 'due': supplies(50, 60), 'shortage': supplies(1, 0)}}])
    rejected('insufficient funds hidden', lambda: resume(poor))
    # Waiting and speed changes after 5k progress. A is blocked 2k, works 3k at 1x, then at 2x.
    segments = [(2000, 0), (3000, 1), (4000, 2)]
    prove('pause+rate', completion(12000, 5000, 5000, segments), 12000)
    prove('gap', completion(12000, 5000, 5000, [(3000, 1), (2000, None)]), None)


def completion(work, progress, at, segments):
    left = work-progress
    for duration, speed in segments:
        if left <= 0:
            return at
        if speed is None:
            return None
        if speed and left <= speed*duration:
            return at + math.ceil(Q(left, speed))
        left -= duration*speed
        at += duration
    return at if left == 0 else None


def apply_steps(base, steps):
    """Finite classroom subset, exact rationals. The caller supplies one established order."""
    x = Q(base)
    log = []
    for op, operand, unit, rounding in steps:
        check(unit == ('scalar' if op == 'mul' else 'hp'))
        check(rounding in ('floor', 'none', 'ceil', 'even'))
        check(op in ('set', 'add', 'mul', 'min', 'max'))
        y = Q(operand)
        raw = {'set': y, 'add': x+y, 'mul': x*y, 'min': min(x, y), 'max': max(x, y)}[op]
        v = {'floor': math.floor(raw), 'ceil': math.ceil(raw),
             'even': round(raw), 'none': raw}[rounding]
        log.append([op, str(x), str(raw), str(v)])
        x = Q(v)
    return x, log


def active_steps(nodes, edges):
    """Priority is strict. A suppressed exception cannot suppress other nodes."""
    left, muted = set(nodes), set()
    while left:
        heads = left - {low for high, low in edges if high in left}
        if not heads:
            raise ValueError('priority cycle')
        muted.update(low for high, low in edges if high in heads-muted)
        left -= heads
    return set(nodes) - muted


def operators():
    o = inputs('operator')
    add = ('add', o['plus'], 'hp', 'none')
    scale = ('mul', Q(*o['ratio']), 'scalar', 'none')
    vals = [apply_steps(o['base'], order) for order in permutations([add, scale])]
    prove('two orders', [str(v) for v, _ in vals], ['18', '17'])
    prove('mul then add', vals[1][1], [['mul', '10', '15', '15'], ['add', '15', '17', '17']])
    rejected('noncommuting order hidden', lambda: prove('orders equal', vals[0][0] == vals[1][0], True))
    same = {apply_steps(10, order)[0] for order in permutations([add, ('mul', 1, 'scalar', 'none')])}
    prove('commute', [str(v) for v in same], ['12'])
    v = [apply_steps(o['round_base'], [(*scale[:3], r), ('mul', 2, 'scalar', 'floor')])[0]
         for r in ('floor', 'none')]
    prove('intermediate rounding', list(map(str, v)), ['14', '15'])
    rejected('round evidence missing', lambda: apply_steps(5, [(*scale[:3], None)]))
    rejected('food as hp', lambda: apply_steps(5, [('add', 2, 'food', 'none')]))
    prove('half even', [str(apply_steps(n, [('mul', Q(1, 2), 'scalar', 'even')])[0])
                        for n in (5, 7)], ['2', '4'])
    for edges, chosen in [([('drill','r7')], ['drill']),
                          ([('drill','r7'), ('force','drill')], ['force','r7'])]:
        prove('exception', sorted(active_steps({s for e in edges for s in e}, edges)), chosen)
    rejected('mutual exclusion cycle', lambda: active_steps(['x', 'y'], [('x','y'), ('y','x')]))
    b = inputs('bonus')
    roots = b['roots']
    def boosted(group, witnesses):
        return b['base'] + b['plus']*(int(bool(witnesses)) if group else len(set(witnesses)))
    prove('team', [boosted(True, roots), boosted(False, roots), boosted(False, roots[:2])], [10,12,10])
    world = [(x, not x) for x in (True, False)]
    prove('shared unknown', sorted({8 + 2*int(x) for x, _ in world}), [8,10])
    prove('complement', sorted({8 + 2*int(x) + 2*int(y) for x, y in world}), [10])
    prove('building only', [[damage(target, False, patch) for target in [True, False]]
                            for patch in [0,2]], [[13,7],[16,7]])
    prove('unknown order', [damage(True, before) for before in (False, True)], [13,16])
    prove('armor gap', [damage(target, False, armor=(3,None)) for target in (True,False)], [None,7])
    rejected('invented hit', lambda: prove('unit', damage(False, False), 13))
    # Only the recorded cost claims, no assertions about real version or actual training.
    raw = (W/'sources.md').read_text(encoding='utf-8')
    line = next(s for s in raw.splitlines() if '99311' in s and 'Faith' in s)
    parts = [(int(f), int(g)) for f, g in re.findall(r'(\d+) 食、(\d+) 金', line)]
    devotion, old, new = parts[:3]
    total = [a+b for a, b in zip(devotion, new)]
    prove('notice only', [total, new, [x-y for x, y in zip(total, old)]],
          [[650,900], [550,750], [-100,-100]])


def observe(times, endpoint, continuous_ids=True):
    done, pair, next_pair, start, cmd, remove = (v if v is not None and v <= endpoint else None
                                                 for v in times)
    def elapsed(x, y):
        return y-x if continuous_ids and None not in (x, y) else None
    return [elapsed(done, pair), elapsed(pair, next_pair), elapsed(start, remove), elapsed(cmd, remove)]


def balances(events, received, settled, held=0):
    balance, cost, forecast, carried, sent, net = events
    assert carried >= 0
    amounts = (0, forecast) if received is None else (forecast if received else 0,)
    return [[balance-cost+r-sent-held, net if settled else 0,
             0 if settled else net, sent-net] for r in amounts]


def construction():
    text = (ROOT/'docs/architecture/des-05.md').read_text(encoding='utf-8')
    first = next(s for s in text.splitlines() if s.startswith('| 甲 |'))
    done, pair, follow = [int(first.split('|')[i]) for i in (4, 6, 7)]
    prove('DES05 A', [pair-done,follow-pair], [9000,1002])
    row = next(s for s in text.splitlines() if s.startswith('| 乙 |'))
    cancelled = next(s for s in text.splitlines() if '跨窗反例' in s)
    obs = [int(row.split('|')[i]) for i in (4, 6, 7)]
    obs += [int(n) for n in re.findall(r'行在 (\d+) ms', cancelled)]
    prove('DES05 raw', obs, inputs('observed')['times'])
    prove('last window', observe(obs, 1148225), [3159,1001,819,13])
    prove('first window', observe(obs, 1147224), [3159,None,819,13])
    prove('command only', observe(obs, 1009008), [None]*4)
    no_cmd = obs.copy()
    no_cmd[4] = None
    prove('no command', observe(no_cmd, 1148225), [3159,1001,819,None])
    prove('generation break', observe(obs, 1148225, False), [None]*4)
    cells = {(1,1), (1,2)}
    prove('east/south', [{(1,1), p} <= cells for p in [(2,1), (1,2)]], [False, True])
    def queue(capacity, free, length, population):
        if capacity < 2:
            return 'full'
        return free+length if population else None
    prove('queue', [queue(n, 10000, 20000, pop) for n, pop in [(2,True),(1,True),(2,False)]],
          [30000,'full',None])
    w = inputs('wood')['events']
    before = w[0]-w[1]+w[2]
    final = balances(w, True, True)
    prove('wood', [before, *final[0], sum(final[0][:2])], [175,135,36,0,4,171])
    prove('transit', balances(w, True, False), [[135,0,36,4]])
    prove('missing refund', balances(w, None, True), [[60,36,0,4],[135,36,0,4]])
    rejected('invented 100 available', lambda: prove('spend', all(
        row[0] >= 100 for row in balances(w, None, True)), True))
    prove('hold before/after', [50-50, (50-50)-0], [0,0])


def map_stats(data, copies, seeds, layouts, roots, spawn):
    accepted, unknown, signatures, seen = [], [], {}, {}
    # s4 replays the s1 seed by explicit protocol, without seat evidence of its own.
    # Confirm determinism independently of arrival order, then use original runs only.
    for name in sorted(set(copies)):
        if name in ('failed', 'redrawn'):
            continue
        seed, layout = seeds.get(name), layouts[name]
        if seed is not None:
            count(seed)
        check(type(layout) is str and bool(layout.strip()))
        if seed is not None and signatures.setdefault(seed, layout) != layout:
            raise ValueError('inconsistent deterministic layout')
        if name == 's4':
            check(seed == seeds['s1'] and layout == layouts['s1'])
            continue
        seats = data[name]
        check(type(seats) is list and len(seats) == 2)
        check(all(x is None or x == 'blocked' or (type(x) is int and x >= 0) for x in seats))
        root = roots.get(name)
        if root is None:
            unknown.append(name)
        else:
            check(type(root) in (str,int) and bool(str(root).strip()))
            payload = [seed,layout,seats,spawn[name]]
            if root in seen:
                check(exact(seen[root],payload))
            else:
                seen[root] = payload
                accepted.append(name)
    observations = [v for k in accepted for v in data[k] if v is not None]
    complete = [k for k in accepted if None not in data[k]]
    mean = sum(Q(sum(v != 'blocked' for v in data[k]), len(data[k])) for k in complete)
    rate = Q(sum(v != 'blocked' for v in observations), len(observations)) if observations else None
    gaps = [spawn[k] for k in accepted if spawn[k] is not None]
    return [len(accepted), len(accepted)*2, len(observations), len(complete),
            str(mean/len(complete)) if complete else None, str(rate) if rate is not None else None,
            sum(gaps)/len(gaps) if gaps else None, unknown, len({layouts[k] for k in accepted})]


def terrain():
    m = inputs('map')
    roots = dict(s1=1, s2=2, s3=3, s4=1)
    data = m['distances']
    def sample(names, assigned=roots, layouts=m['fingerprints']):
        return map_stats(data, names, m['seeds'], layouts, assigned, m['spawn_gap'])
    base = [3,6,5,2,'3/4','4/5',36.0,[],3]
    prove('layouts', sample(m['sources']), base)
    gaps = sorted(v for v in m['spawn_gap'].values() if v is not None)
    mu = Q(sum(gaps), len(gaps))
    variance = sum((g-mu)**2 for g in gaps)/len(gaps)
    distances = [v for key in ('s1','s2','s3') for v in data[key] if type(v) is int]
    prove('gap distribution', [gaps[0], gaps[-1], gaps[math.ceil(len(gaps)/2)-1],
          math.sqrt(variance)], [30,42,30,6.0])
    prove('distance rings', [sum(distances)/len(distances), sum(u<=12 for u in distances),
          sum(u>12 for u in distances)], [12.0,3,1])
    prove('101 replay', sample(m['sources']+['s4']), base)
    prove('101 first', sample(['s4']+m['sources']), base)
    rejected('root with contradictory layouts',lambda:sample(m['sources'],dict(roots,s2=1)))
    prove('101 alone', sample(['s4']), [0,0,0,0,None,None,None,[],0])
    seats = data['s1']
    for malformed in ([10], [], [10,12,14], [10,False]):
        data['s1'] = malformed
        rejected('seat shape', lambda: sample(m['sources']))
    data['s1'] = seats
    missing = {k:v for k, v in roots.items() if k != 's3'}
    prove('root missing', sample(m['sources'], missing), [2,4,4,2,'3/4','3/4',36.0,['s3'],2])
    rejected('seed collision', lambda: sample(m['sources']+['s4'], roots,
                                             dict(m['fingerprints'], s4='other')))
    data['s2'][1] = None
    prove('missing seat', sample(m['sources']), [3,6,4,1,'1','1',36.0,[],3])
    data['s2'][1] = 'blocked'
    prove('restore seat', sample(m['sources']), base)
    prove('detour', [math.ceil(Q(u*1000, 1)) <= 12000+1000 for u in (13,14)], [True,False])
    mode = inputs('mode')
    a = mode['a']
    def outcome(b):
        low, high = b
        return 'A' if a < low else 'B' if a > high else 'tie' if low == a == high else 'unknown'
    prove('victory', [outcome(b) for b in mode['b']], ['A','tie','unknown'])


def rows(name):
    with (W/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def opportunities(penalty, all_windows=False):
    """Legacy eligibility sensitivity uses only frozen V1 labels and an explicit scope."""
    check(type(all_windows) is bool)
    result = ferry(penalty, None if all_windows else {'FG-01/A'})
    report = result['frozen']
    values = [v for level in ('windows','games') for v in (len(report[level]['yes']),report[level]['known'])]
    if 'unknown_eligibility' in result:
        return dict(known_counts=values, unknown_eligibility=result['unknown_eligibility'],
                    gap='duration_out_of_range')
    return values


def available_routes(revoked=(), independent=()):
    """Internal cells of a new authorized computation; never project these blanks to old callers."""
    result = {}
    for build, road in product(('G1','G2'), ('outer','short')):
        member = build+'.'+road
        if not {'M','R',member}.intersection(revoked):
            duration = fg(build, road)['duration_ms']
        elif member == 'G1.outer' and 'I' not in revoked and {
                'rule', 'length', 'identity', 'grant', 'release'} <= set(independent):
            # Independent drill inputs I at a NEW edition, not a call into fixture M.
            duration = (84*1000+2-1)//2 + 0
        else:
            duration = None
        result[member] = duration
    return list(result.values())


def course_tests():
    # The client supplies only the hypothetical state. The selected course is
    # a separate trusted argument. Neither it nor its clock can be reconstructed
    # by replacing missing fields with the subject of the original exercise.
    state = dict(route='outer',terrain=ref('TerrainType','road'),clear=True,party=4,same_speed=True)
    c = dict(actor=ref('UnitType','courier'), target=ref('Map','drill'), at_ms=1512000,
             scenario_mode='hypothetical', state=state)
    rules = dict(preparation_ms=0, rounding='ceil_ms', endpoint='inclusive',
                 party=4, motion='same_speed_clear_outer', speed_u_per_s=3)
    course = dict(ref=ref('GameRule','outer1'), distance=95, unit='illustrative_distance', rules=rules)
    def go(obj):
        return evaluate('route.travel_ms', c, course=obj)
    check(exact(go(course), ['ok', {'hypothesis': {'duration': amount(31667,'ms')}}]))
    check(course_fg(course) == dict(distance_u=95,duration_ms=31667,latest_ms=1528333,
                                    arrival_ms=1543667,margin_ms=16333))
    check(course_fg(dict(course, distance=117, ref=ref('GameRule','outer2')))['duration_ms']==39000)
    check(course_fg(dict(course, distance=126))['duration_ms']==42000)
    wrong = [None, {}, dict(course, ref=ref('GameRule','outer2')),
             dict(course, ref=dict(course['ref'],revision=True)), dict(course, distance=0),
             dict(course, distance=True), dict(course, unit='ms'), dict(course, rules=None)]
    for key,bad in zip(rules, [False,'floor_ms','exclusive',3,'fast',0], strict=True):
        missing = rules.copy()
        del missing[key]
        wrong.extend([dict(course,rules=missing),dict(course,rules=dict(rules,**{key:bad}))])
    for obj in wrong:
        check(go(obj)==('invalid_request',None))
    check(evaluate('route.travel_ms',dict(c, course=course))==('invalid_request',None))
    for key in state:
        if key!='route':
            saved = state[key]
            state[key] = None
            check(go(None)==('unverified',{'gap':key}))
            state[key] = saved
    state['clear'] = False
    check(go(None)[0]=='inapplicable')
    state.update(clear=True,route='short')
    short = dict(course, ref=ref('GameRule','short1'),distance=36)
    check(go(course)==go(short)==('invalid_request',None))
    for bad in (False,1,None):
        check(go(dict(short,rules=dict(rules,short_only_if_clear=bad)))==('invalid_request',None))
    short['rules'] = dict(rules,short_only_if_clear=True)
    prove('same selected course', go(short), ['ok',{'hypothesis':{'duration':amount(12000,'ms')}}])


def range_tests():
    hi = ROUTE_MAX
    def example(d, v, ready=0, deadline=0, **kw):
        return fg(distance=d, speed=v, ready_ms=ready, deadline_ms=deadline, **kw)
    for key in ('distance','speed','ready_ms','deadline_ms','extra_ms'):
        for n in (-1, hi+1, True, 1.0, '1'):
            try:
                fg(**{key:n})
            except ValueError:
                continue
            raise AssertionError((key,n))
    for invalid in ((), [], ('duration_ms','duration_ms'), ('not_a_result',), 'margin_ms', None):
        try:
            fg(required=invalid)
        except ValueError:
            continue
        raise AssertionError(invalid)
    check(example(hi,hi,required=('duration_ms',))=={'duration_ms':1000})
    check(example(1,hi)['duration_ms']==1)
    check(example(hi,1000,0,hi)['arrival_ms']==hi)
    check(example(hi,1000,1)==dict(distance_u=hi,duration_ms=hi,latest_ms=-hi,
                                   margin_ms=ROUTE_MIN,arrival_ms=None))
    check(example(hi,1000,2)==dict(distance_u=hi,duration_ms=hi,latest_ms=-hi,
                                   margin_ms=None,arrival_ms=None))
    check(example(hi,1000,1,hi,required=('arrival_ms','margin_ms'))==
          dict(arrival_ms=None,margin_ms=-1))
    check(example(hi,999,0,hi)==dict(distance_u=hi,duration_ms=None,latest_ms=None,
                                     margin_ms=None,arrival_ms=None))
    check(example(hi,1000,0,hi,extra_ms=1,required=('latest_ms',))==dict(latest_ms=None))
    check(fg(extra_ms=hi-42000)['duration_ms']==hi and fg(extra_ms=hi-41999)['duration_ms'] is None)
    prove('finite results only', example(hi,1000,1,hi), dict(distance_u=hi,duration_ms=hi,
          latest_ms=0,margin_ms=-1,arrival_ms=None))
    # Accepted old points remain evidence about the old window only.
    key = 'FG-02/B'
    point = {key:-46000}
    closed = ferry(hi-42000,[key],exact=point)
    check(closed['windows'][key]['eligible'] is False and 'unknown_eligibility' not in closed)
    lost = ferry(hi-41999,[key],exact=point)
    row = lost['windows'][key]
    check(row['label']=='yes' and row['old_latest_ms']==-42000 and row['exact_ms']==-46000)
    check(lost['unknown_eligibility']==[key] and row['gap']=='duration_out_of_range')
    check(all(row[field] is None for field in ('latest_ms','eligible','frozen','timely')))
    check(lost['timely']['games']['yes']==['FG-02','FG-03','FG-04'])
    check(opportunities(hi)==dict(known_counts=[4,5,3,4],unknown_eligibility=['FG-01/A'],
                                  gap='duration_out_of_range'))
    check(opportunities(hi,True)['known_counts']==[0,0,0,0])
    check(len(ferry(hi)['unknown_eligibility'])==7 and exact(ferry(hi,[]),ferry()))
    rejected('extra beyond accepted input', lambda:ferry(hi+1))
    rejected('original point still required', lambda:ferry(hi,[key],exact={key:-41999}))


def movement():
    book = read(W/'fixture.json')
    match = book['match']
    c = dict(scenario_mode='hypothetical', actor=ref('UnitType','courier'), target=ref('Map','drill'),
             at_ms=1512000, state=dict(route='outer',terrain=ref('TerrainType','road'),
                                       clear=True,party=4,same_speed=True))
    for road, t in [('outer',42000), ('short',18000)]:
        c['state']['route'] = road
        prove('travel1 '+road,evaluate('route.travel_ms',c),
              ['ok',{'hypothesis':{'duration':amount(t,'ms')}}])
    for clear, result in [(False,'inapplicable'),(None,'unverified'),(True,'ok')]:
        c['state']['clear'] = clear
        prove('travel1 clear',evaluate('route.travel_ms',c)[0],result)
    for vector in book['vectors']:
        u = fg(vector['build'], ready_ms=vector['ready_ms'])
        prove('FG '+vector['build'], [u['duration_ms'], u['latest_ms'], u['margin_ms']],
              [vector['outer_ms'], vector['latest_ms'], vector['margin_ms']])
    prove('routes', available_routes(), [42000,18000,50000,18000])
    prove('delta', [fg('G2')['distance_u']-fg()['distance_u'],
                    fg('G2')['duration_ms']-fg()['duration_ms']], [16,8000])
    prove('withdraw child', available_routes(['G2.outer']), [42000,18000,None,18000])
    prove('reissue child', available_routes(), [42000,18000,50000,18000])
    prove('withdraw M', available_routes(['M']), [None]*4)
    prove('I partial', available_routes(['M'], ['length']), [None]*4)
    full = ['length','rule','identity','grant','release']
    prove('I released', available_routes(['M'], full), [42000,None,None,None])
    prove('I revoked', available_routes(['I','M'], full), [None]*4)
    prove('drop speed', available_routes(['R']), [None]*4)
    for p, expected in [(0, [42000,1518000,6000,4,6,3,5]), (6000,[48000,1512000,0,4,6,3,5]),
                         (6001,[48001,1511999,-1,4,5,3,4])]:
        u = fg(extra_ms=p)
        prove('exception+'+str(p), [u['duration_ms'],u['latest_ms'],u['margin_ms'],
                                    *opportunities(p)], expected)
    prove('separate all-seven assumption', opportunities(6001, True), [3,4,3,4])
    prove('seven margins', [-(int(x['ready_rel_s'])+int(x['outer_s']))*1000-6001
          for x in rows('opportunities.csv')], [-1,6999,-2001,1999,11999,999,-1001])
    rejected('FG-05 short adoption bias', lambda: prove('assumption',
             opportunities(6001, True), [3,3,3,3]))
    for case in book['branches']:
        a = fg(ready_ms=case['ready_ms'])
        b = fg(ready_ms=case['start_ms'])
        prove('two clocks', [a['margin_ms'], b['margin_ms'], b['arrival_ms'], a['margin_ms']>=0],
              [case['initial_slack_ms'],case['projected_margin_ms'],1564000,case['eligible']])
    prove('observed margins', [match[k]-match['arrived_ms'] for k in ('deadline_ms','breach_ms')],
          [-22000,-12000])
    prove('distance-only vs speed', [fg(distance=fg('G2')['distance_u'])['margin_ms'],
          fg('G2',speed=inputs('fork')['right_speed'])['margin_ms']], [-2000,23000])
    prove('ceil', fg(distance=1, speed=3)['duration_ms'], 334)
    rejected('zero speed', lambda: fg(speed=0))


def editing():
    # Reconstruct only the arithmetic consumed from the approved synthetic intake example.
    def facts(banned):
        pool = {}
        for r in rows('intake.csv'):
            if r['root'] in banned or r['schema'] != 'v1':
                continue
            for child in r['payload'].split('|'):
                obj, key, value, unit = child.split(':')
                if obj not in ('U','V') or (key,unit) not in (
                        ('duration','s'),('duration','ms'),('power','hp')):
                    continue
                n = int(value)*(1000 if unit == 's' else 1)
                pool.setdefault((r['build'],obj,key), {}).setdefault(n,set()).add(r['root'])
        return pool
    u, v = ('G1','U','duration'), ('G1','V','power')
    claim = facts([])
    prove('U independent', sorted(claim[u][2000]), ['alpha','beta'])
    prove('V unresolved', sorted(claim[v]), [5,6])
    prove('U provenance after ban', sorted(facts(['alpha'])[u][2000]), ['beta'])
    prove('U none', u in facts(['alpha','beta']), False)
    prove('wait subtraction', [3000-t == next(iter(claim[u])) for t in (0,1000)], [False,True])
    rejected('seconds as ms', lambda: prove('parse U', 2, next(iter(claim[u]))))


def economics():
    source = read(ECO)
    plan1, games = source['plan'], source['rows']
    plan2 = dict(plan1, research_ms=[plan1['research_ms'][0],36000])

    def prefix(row, plan):
        x = ec(plan, row['deposit_ms'], row['slots'])
        return [*x['available'], x['finish_ms'], x['eligible'], x['latest_start']]

    er1 = [prefix(r, plan1) for r in games]
    prove('ER1', er1, [[90,90,140000,True,110000],[60,60,140000,False,110000],
          [90,90,160000,False,110000],[60,90,140000,None,110000],
          [90,90,140000,True,110000],[90,90,140000,True,110000]])
    prove('ER2', [prefix(r, plan2)[2:4] for r in games],
          [[146000,False],[146000,False],[166000,False],[146000,False],[146000,False],[146000,False]])
    prove('same tick', [ec(plan1,100000,2,p)['eligible'] for p in (True,None,False)], [True,None,False])
    prove('lack funds', plan1['price']-er1[1][0], 20)
    prove('changed consequence', [prefix(dict(r, delivered=0, start=0, order=0, net_delta_wood=[9]),
                                          plan1) for r in games] == er1, True)
    # Reveal only after all decisions are frozen. Do not force a research denominator.
    actual = []
    for r, result in zip(games, er1):
        delivered, start = r['delivered'], r['start']
        in_window = (plan1['decision'] <= start <= result[4] if start is not None
                     else False if r['work_closed'] else None)
        actual.append([in_window, None if delivered is None else delivered <= plan1['deadline']])
    prove('revealed start/delivery', actual,
          [[True,True],[False,None],[False,None],[None,None],[None,True],[False,False]])
    x = games[0]['net_delta_wood']
    prove('first nonnegative tail', next(i*10000 for i in range(len(x)) if min(x[i:]) >= 0), 30000)
    rejected('replace ER1 with ER2', lambda: prove('ER1', prefix(games[0], plan2), er1[0]))


def handoff():
    # Extra supply-side checks. No grading, learner profiling or tactical recommendations.
    choices = plan('BC', 0, {1:0}, all_orders=True)
    prove('legal orders', [[''.join(row[0] for row in steps), end] for end, steps in choices],
          [['ABC',62000], ['ACB',62000]])
    t2 = deepcopy(read(W/'ports.json')[7]['request']['query']['context'])
    t2['state']['food'] = 999
    prove('surplus food', route_value(t2)[1]['hypothesis']['shortage'], amount(40, 'gold'))
    t2['actor'] = None
    t2['state']['gold'] = 100
    prove('well funded but actor unknown', route_value(t2)[0], 'unverified')
    # The task's last allowed start is also the cutoff of this separate signal question.
    due = fg()['latest_ms']
    signal = lambda ms: [ms <= due, ms <= 1560000]
    prove('signal now/revealed', [signal(t) for t in (due,due+1)], [[True,True],[False,True]])
    # Hard feasibility has no hint/skill/answer/attempt argument.
    for hints, skill, answered in [(0,1,False),(2,5,True)]:
        rejected('no legal lab '+str((hints,skill,answered)), lambda: plan('BC',0,{}))
        prove('work unaffected', plan('BC',0,{1:0})['finish'], 62000)
    track = dict(generation=True, seat=True, projectile=True, target=True, settlement=True)
    def usable(t):
        return bool(t) and all(t.get(k) for k in track)
    prove('strike evidence', [usable(track), *[usable(dict(track, **{k:False})) for k in track]],
          [True,False,False,False,False,False])
    # At the same instant tech B,C can coexist, with no positive interaction in this drill.
    simultaneous = {row[0] for row in plan('BC',0,{1:0,2:0})['timeline'] if row[2] == 12000}
    documented_strengthening = set()
    prove('coexist/strengthen', [sorted(simultaneous), ('B','C') in documented_strengthening],
          [['B','C'],False])
    # A universal prediction can be rejected without changing the rule.
    tests = [fg(ready_ms=t)['margin_ms']>=0 for t in (1512000,1522000)]
    prove('conditional only', [tests[0], all(tests)], [True,False])


def comparison_request():
    request = deepcopy(next(i['request'] for i in read(W/'ports.json') if i['request']['request']=='h1'))
    request['request'] = 'stats1'
    request['query']['field'] = 'stats.compare'
    c = request['query']['context']
    c['at_ms'] = 5000
    c['state'] = dict(civilization=ref('Civilization','a'), age='early',
                      tech=ref('Technology','attack'), effective_ms=5000)
    return request


STAT_TIMES = {'stats_early':{'known_ms':5000}, 'stats_precedes':{'known_ms':4999},
              'stats_wider_fixed':{'known_ms':5002,'cutoff_ms':5003},
              'stats_order_missing':{'known_ms':5000, 'known_seq':None},
              'stats_cutoff_order_missing':{'cutoff_seq':None},
              'stats_late':{'known_ms':5002},
              'stats_wider':{'known_ms':5002,'cutoff_ms':5003}}

# Only after F has confirmed the relevant side, read mode, epoch and authorization.
EVALUATION_STATES = ('','authorized_same_proof_restored','new_authorized_session_same_valid_snapshot',
                     'current_changed','right_changed','history_denied','revoke_right')


def stat_scope(given=''):
    scope = dict(match='OBS1', seat='P1', at_ms=5000, known_ms=5001, cutoff_ms=5001, cutoff_seq=3)
    scope.update(STAT_TIMES.get(given, {}))
    return scope


def visible_sample(o):
    for left, right in (('event','known'),('known','cutoff')):
        x = o.get('at_ms' if left == 'event' else left+'_ms')
        y = o.get(right+'_ms')
        if type(x) is not int or type(y) is not int or x < 0 or x > y:
            return False
        if x == y:
            a, b = o.get(left+'_seq'), o.get(right+'_seq')
            if type(a) is not int or type(b) is not int or not 0 <= a < b:
                return False
    return True


def validate_comparison(c):
    keys(c,'scenario_mode actor target at_ms state')
    check(c['scenario_mode'] == 'hypothetical')
    count(c['at_ms'])
    s = c['state']
    keys(s, 'civilization age tech effective_ms')
    for item, kind in ((c['actor'],'UnitType'), (c['target'],'BuildingType'),
                       (s['tech'],'Technology'), (s['civilization'],'Civilization')):
        if item is None and kind == 'Civilization':
            continue
        keys(item,'kind id revision')
        check(item['kind'] == kind and type(item['id']) is str and bool(item['id'].strip()))
        count(item['revision'])
        check(item['revision'] > 0)
    check(s['age'] is None or s['age'] in ('before','early'))
    if s['effective_ms'] is not None:
        count(s['effective_ms'])


def comparison_members(c):
    validate_comparison(c)
    s = c['state']
    return (exact(c['actor'],ref('UnitType','archer')) and
            exact(c['target'],ref('BuildingType','target')) and
            exact(s['tech'],ref('Technology','attack')) and
            s['civilization'] in (None,ref('Civilization','a'),ref('Civilization','b')))


def compare(context, given=''):
    return compare_with_scan(context,given)[:2]


def compare_with_scan(context,given=''):
    trace = {}
    status, data = _compare(deepcopy(context),given,trace)
    return status, data, trace or None


def _compare(context, given, trace):
    try:
        if not comparison_members(context):
            return 'unavailable', None
    except ValueError:
        return 'invalid_request', None
    changes = {
        'stats_missing_age':{'age':None}, 'stats_missing_civ':{'civilization':None},
        'stats_no_hit':{'hit':None}, 'stats_wrong_seat':{'seat':'P2'},
        'stats_wrong_generation':{'target_generation':3},
        'stats_missing_projectile':{'projectile':None}, 'stats_missing_settlement':{'settlement':None},
        'stats_other_build':{'build':'G2'}, 'stats_confounded':{'isolated':False},
        'stats_different_loss':{'after':105}, **STAT_TIMES
    }
    if given not in changes and given not in (*EVALUATION_STATES,'stats_missing_bonus','stats_no_match_grant'):
        return 'unavailable', None
    register = read(K/'12B-stats.json')
    table = register['teaching']
    configuration = table['stats-domain']
    c, s = context, context['state']
    civ = s['civilization']
    if ((civ is not None and civ['id'] != configuration['civilization']) or
            (s['age'] is not None and s['age'] != configuration['age'])):
        return 'inapplicable', {'limitations':['outside_stats_domain']}
    for field in ('civilization','age'):
        if s[field] is None:
            return 'unverified', {'gap':field}
    roles = ('unit','building')
    base = {k:{v:amount(table['stats-'+k][v], 'hp') for v in ('life','attack','armor')}
            for k in roles}
    data = {'facts':base, 'limitations':['theory_is_not_a_hit','sample_is_not_a_rule']}
    if s['effective_ms'] is None:
        return 'unverified', dict(data, gap='effective_ms')
    active = c['at_ms'] >= s['effective_ms']
    assumed = deepcopy(base)
    for role in roles:
        assumed[role]['attack']['value'] += table['stats-upgrade'][role] if active else 0
    order = table['stats-order']
    if given == 'stats_missing_bonus':
        order['attack'] = None
    single = None
    if order.get('attack') is None:
        data['limitations'].append('qualitative_building_bonus')
        data['facts']['qualitative'] = table['stats-qualitative']['relation']
        data.update(hypothesis=assumed, gap='stats-order.attack')
    else:
        normal = max(0, assumed['unit']['attack']['value']-assumed['building']['armor']['value'])
        bonus = max(0, order['attack']-order['armor'])
        check(order['channel'] == 'building' and order['round'] == 'floor')
        single = max(order['minimum'], math.floor((normal+bonus)*Q(*order['scale'])))
        data['hypothesis'] = dict(assumed, damage=amount(single,'hp'))
    if given == 'stats_no_match_grant':
        return 'unverified', dict(data, gap='sample')
    source = {'stats_early':'OBS1-early', 'stats_wider':'OBS1-late',
              'stats_wider_fixed':'OBS1-late-fix',
              'stats_different_loss':'OBS1-loss'}.get(given,'OBS1')
    # Fix the scope before testing time, applicability or hit. A point is a one-ms half-open read.
    point = context['at_ms']
    scope = stat_scope(given)
    simulation = deepcopy(changes.get(given, {})) if source == 'OBS1' else {}
    trace.update(port='stats-hit',purpose='match',selector=deepcopy(context),conditions=given,
                 simulation=simulation,
                 observer=scope['seat'],point_ms=point,window=[point,point+1],
                 cutoff_ms=scope['cutoff_ms'],cutoff_seq=scope['cutoff_seq'],
                 actual_source=source,source=None,hits=0,
                 directory=ref('Recording','controlled-catalog'))
    if source == 'OBS1':
        observed = dict(table['stats-hit'], **simulation)
    else:
        observed = register['variants'][source]
    if (not all(exact(observed.get(k),trace[k]) for k in ('cutoff_ms','cutoff_seq'))
            or not visible_sample(observed)):
        return 'unverified', dict(data, gap='sample.clock')
    selector = dict(match='OBS1', seat='P1', build='G1',ruleset='standard1',book='book1',revision=1,
                    civilization=civ['id'],age=s['age'],tech=s['tech']['id'],effective_ms=s['effective_ms'],
                    unit=c['actor']['id'],building=c['target']['id'],actor_instance='a17',target_instance='b28',
                    actor_generation=1,target_generation=2,projectile='p4',hit=True,settlement='event9',isolated=True)
    selector['at_ms'] = c['at_ms']
    mismatches = [k for k,v in selector.items() if not exact(observed.get(k), v)]
    if mismatches:
        return 'unverified', dict(data, gap='sample.'+mismatches[0])
    x, y = observed.get('before'), observed.get('after')
    if type(x) is not int or type(y) is not int or not 0 <= y <= x <= base['building']['life']['value']:
        return 'unverified', dict(data, gap='sample.settlement')
    sample = {k:observed[k] for k in selector}
    sample['source'] = source
    for k in ('known_ms','cutoff_ms','event_seq','known_seq','cutoff_seq'):
        sample[k] = observed[k]
    sample.update(before=amount(x,'hp'), after=amount(y,'hp'), damage=amount(x-y,'hp'))
    data['facts']['sample'] = sample
    trace.update(hits=1,source=source)
    if single is None:
        return 'unverified',data
    if x-y != min(single,x):
        return 'conflict', dict(data, gap='sample.damage')
    return 'ok', data


def stat_supports(data):
    if not data or 'facts' not in data:
        return {}
    by_source = {}
    def link(source, field):
        by_source.setdefault(source, []).append(field)
    for side in ('facts','hypothesis'):
        if side not in data:
            continue
        for role in ('unit','building'):
            for field in data[side][role]:
                p = '/'.join((side,role,field))
                link('stats-domain',p)
                link('stats-'+role,p)
                if side == 'hypothesis':
                    link('stats-upgrade',p)
    if 'damage' in data.get('hypothesis', {}):
        for source in ('stats-domain','stats-unit','stats-building','stats-order','stats-upgrade'):
            link(source,'hypothesis/damage')
    if 'qualitative' in data['facts']:
        link('stats-qualitative','facts/qualitative')
        link('stats-domain','facts/qualitative')
    sample = data['facts'].get('sample',{})
    for k in sample:
        uid = 'stats-hit' if sample['source']=='OBS1' else 'stats-hit-'+sample['source']
        link(uid,'facts/sample/'+k)
    return by_source


def valid_sample(sample):
    """Validate the separate controlled-observation registration, without consulting predicted damage."""
    if type(sample) is not dict:
        return False
    register = read(K/'12B-stats.json')
    name = sample.get('source')
    if type(name) is not str or name != 'OBS1' and name not in register['variants']:
        return False
    observed = register['teaching']['stats-hit'] if name=='OBS1' else register['variants'][name]
    if not visible_sample(observed):
        return False
    before, after = observed['before'], observed['after']
    observed.update(source=name,before=amount(before,'hp'),after=amount(after,'hp'),
                    damage=amount(before-after,'hp'))
    return exact(sample,observed)


def sample_scan(context, data, given=''):
    """Fresh diagnostic exercise only. F uses the original trace from compare_with_scan."""
    _, expected, trace = compare_with_scan(context,given)
    check(exact(expected,data))
    return trace


def research_path(context, age, given=''):
    """Internal expansion of the registered goal, after structural, scope and visibility checks."""
    check(age in (None, 'before', 'early'))
    status, reply, scan = route_with_scan(context,given,age=age)
    if scan is None or status=='conflict':
        return status, reply
    rows = [dict(row,actor=civ,excluded='D' if civ=='a' else 'B+C')
            for civ,row in scan['candidates'].items() if not row['reasons']]
    result = dict(paths=rows,decision=scan['decision'])
    gaps = (['actor'] if context['actor'] is None else []) + (['age'] if age is None else [])
    if not scan['exhaustive']:
        gaps.append('catalog')
    if gaps:
        result['gaps'] = gaps
    return status, dict(result, **{k:v for k,v in reply.items() if k!='gap'})


def unlock_key(step):
    """Read the exact A teaching operator, not an implicit channel for any other effect."""
    keys(step, 'op selector trigger field channel arg group repeat duration order round basis')
    check(step['channel'] in ('personal','team'))
    check(exact(step, dict(op='unlock',selector='self',trigger='effective',field='mark',
                           channel=step['channel'],arg=True,group='mark',repeat='oncePerSource',
                           duration='point',order=['r'],round='none',basis='mechanism')))
    return step['field'], step['channel'], step['group']


def spawn_report(drill):
    spec = drill['rules']
    check(spec['draw_protocol']=='fixed-seed-list')
    grid = spec['grid']
    width, height, players = grid[-3:]
    count(width,height,players)
    check(players == 2 and width>0 and height>0)
    seen, matches, taken, excluded = {}, {}, {}, []
    seeds, draws = {}, drill['independent']
    check(type(draws) is list and all(type(s) is str and s.strip() for s in draws))
    check(len(set(draws)) == len(draws))
    for item in drill['observations']:
        root = item['root']
        check(all(type(v) is str and v.strip() for v in (item['match'],root)))
        count(item['at_ms'])
        if item['seed'] is not None:
            count(item['seed'])
        check(matches.setdefault(item['match'],root) == root)
        check(exact(seen.setdefault(root,item),item))
    for root,item in sorted(seen.items()):
        if root not in draws or item['at_ms'] != 0 or not exact(item['grid'], grid):
            excluded.append(item['match'])
            continue
        check(type(item['seats']) is dict and set(item['seats']) == set(spec['boxes']) == {'1','2'})
        coords = [xy for xy in item['seats'].values() if xy is not None]
        check(len(coords)<2 or coords[0]!=coords[1])
        if item['seed'] is not None:
            # Same deterministic seed, without a separate draw protocol, is a replay.
            old = seeds.setdefault(item['seed'],item)
            check(exact(old['seats'],item['seats']))
            if old['root'] != root:
                excluded.append(item['match'])
                continue
        result = {}
        for seat, xy in item['seats'].items():
            if xy is None:
                result[seat] = 'missing'
                continue
            check(type(xy) is list and len(xy) == 2)
            x,y = xy
            count(x,y)
            check(x < width and y < height)
            x0,x1,y0,y1 = spec['boxes'][seat]
            result[seat] = 'inside' if x0 <= x <= x1 and y0 <= y <= y1 else 'outside'
        taken[root] = dict(match=item['match'],seed=item['seed'],seats=item['seats'],result=result)
    values = [v for task in taken.values() for v in task['result'].values()]
    return dict(details=taken, excluded=sorted(set(excluded)),
                counts=[values.count(v) for v in ('inside','outside','missing')])


def spawn_tests():
    m = read(K/'12B-spawn.json')
    x = spawn_report(m)
    prove('birth coordinates', [x['counts'],x['excluded'],[i['seed'] for i in x['details'].values()]],
          [[4,1,1],['m4'],[51,52,53]])
    prove('seat predicates', [r['result'] for r in x['details'].values()],
          [{'1':'inside','2':'inside'},{'1':'outside','2':'inside'},{'1':'inside','2':'missing'}])
    prove('initial only', spawn_report(dict(m,observations=list(reversed(m['observations'])))) == x, True)
    for n, v in enumerate(('G2','delta2','custom','p3','gen4','reroll',96,81,3)):
        z = deepcopy(m)
        z['observations'][2]['grid'][n] = v
        check(spawn_report(z)['counts']==[3,0,1])
    prove('partition axes', n+1,9)
    duplicate = deepcopy(m)
    duplicate['observations'][1]['seats']['1'][1] = 1
    rejected('inconsistent copy',lambda:spawn_report(duplicate))
    for patch in ({'at_ms':False},{'root':1},{'match':'other'},
                  {'grid':['G2',*m['rules']['grid'][1:]]}):
        z = deepcopy(m)
        z['observations'][1].update(patch)
        rejected('ambiguous source',lambda:spawn_report(z))
    for patch in ({'seats':{'1':[9,9],'2':[9,9]}},{'seed':51}):
        z = deepcopy(m)
        z['observations'][2].update(patch)
        rejected('position conflict',lambda:spawn_report(z))
    z = deepcopy(m)
    z['observations'][2]['seats']={'1':[70,70],'2':[10,9]}
    prove('swap seats',spawn_report(z)['counts'],[3,2,1])
    z = deepcopy(m)
    z['observations'][2].update(seed=51,seats=deepcopy(z['observations'][0]['seats']))
    prove('repeat root by seed',spawn_report(z)['counts'],[3,0,1])
    z = deepcopy(m)
    z['independent'].remove('r2')
    prove('unproven root',spawn_report(z)['counts'],[3,0,1])
    z = deepcopy(m)
    z['observations'][2]['at_ms'] = 1
    prove('late position',spawn_report(z)['counts'],[3,0,1])
    z = deepcopy(m)
    z['observations'][2]['seats']['1'][0] = 9
    z['observations'][3]['seats']['2'] = [79,79]
    prove('one tile and restored',spawn_report(z)['counts'],[6,0,0])


def revised_research():
    t = next(v for v in read(W/'ports.json') if v['request']['request']=='t3')
    c = deepcopy(t['request']['query']['context'])
    total = 0
    for available in product((False,True), repeat=4):
        done = [t for t,v in zip('ABCD',available) if v]
        c['state']['completed'] = [ref('Technology',t) for t in done]
        a,b,cc,d = available
        for who in ('a','b',None):
            c['actor'] = ref('Civilization',who) if who else None
            # Independent truth table, not the path search.
            allowed_a = not d and (a or not b and not cc)
            allowed_b = (a or not b and not cc) and not (b and cc)
            can = {'a':allowed_a,'b':allowed_b,None:allowed_a or allowed_b}[who]
            expected = 'conflict' if not can else 'ok' if who else 'unverified'
            status,data = evaluate('research.route',c)
            if status!=expected:
                raise AssertionError((done,who,status))
            if not who and expected=='conflict':
                check(data == {'gap':'completed','limitations':['actor']})
            for age in (None,'before','early'):
                value, report = research_path(c,age)
                if status=='conflict' or age=='before' and done:
                    check(value=='conflict')
                elif age=='before':
                    check(value=='inapplicable' and report['blocked']=='age')
                elif not who or not age:
                    check(value=='unverified')
                else:
                    check(value=='ok')
                total += 1
    prove('joint prerequisites/age', total, 144)
    c['state']['completed'] = [ref('Technology','B')]
    prove('t3+B', evaluate('research.route',c),
          ['conflict',{'gap':'completed','limitations':['actor']}])
    c['state']['completed'].append(ref('Technology','A'))
    prove('t3+AB',evaluate('research.route',c),['unverified',{'gap':'actor'}])
    c['actor'] = ref('Civilization','a')
    prove('early residual', research_path(c,'early')[1]['paths'][0]['missing'], ['C'])
    c['state']['completed'] = []
    for t, outcome in [(25000,True),(25001,False)]:
        c['state']['facilities'][1]['free_ms'] = t
        prove('facility boundary',route_value(c)[1]['hypothesis']['feasible'],outcome)
    step = read(K/'12A-cards.json')['local']['N04']['effect']
    check(step['channel']=='personal')
    prove('distinct channels',len({unlock_key(step),unlock_key(dict(step,channel='team'))}),2)
    for field in step:
        rejected('effect requires '+field,lambda:unlock_key({k:v for k,v in step.items() if k!=field}))
    prove('seven threshold', [opportunities(t,True) for t in (7000,7001)],[[3,4,3,4],[3,3,3,3]])
    p = read(ECO)['plan']
    prove('ER boundary',[ec(dict(p,research_ms=[20000,v]),99000,2)['eligible']
                         for v in (35000,35001)], [True,False])


def stat_tests():
    q = comparison_request()
    c = q['query']['context']
    result, data = compare(c)
    def values(side):
        return [[side[k][attr]['value'] for attr in ('life','attack','armor')] for k in ('unit','building')]
    prove('comparison',[result,values(data['facts']),values(data['hypothesis']),
          data['hypothesis']['damage'],data['facts']['sample']['damage']],
          ['ok',[[40,8,1],[180,5,3]],[[40,10,1],[180,7,3]],amount(16,'hp'),amount(16,'hp')])
    prove('comparison sources', sorted(stat_supports(data)),
          ['stats-building','stats-domain','stats-hit','stats-order','stats-unit','stats-upgrade'])
    for given in ('stats_no_hit','stats_wrong_seat','stats_wrong_generation','stats_missing_age',
                  'stats_missing_civ','stats_missing_projectile','stats_missing_settlement',
                  'stats_other_build','stats_confounded','stats_no_match_grant','stats_order_missing',
                  'stats_cutoff_order_missing','stats_precedes','stats_late'):
        state, without = compare(c,given)
        check('sample' not in without['facts'] and 'stats-hit' not in stat_supports(without))
        prove(given,[state,without['hypothesis']==data['hypothesis']],['unverified',True])
    state, partial = compare(c,'stats_missing_bonus')
    prove('qualitative only',[state,'damage' in partial['hypothesis'], partial['limitations'][-1]],
          ['unverified',False,'qualitative_building_bonus'])
    prove('independent sample retained',partial['facts']['sample']['damage'], amount(16,'hp'))
    state, changed = compare(c,'stats_different_loss')
    prove('independent loss',[state,changed['facts']['sample']['damage'],changed['hypothesis']['damage']],
          ['conflict',amount(15,'hp'),amount(16,'hp')])
    for given in ('stats_revoked','stats_hit_revoked','not_registered'):
        prove(given,compare(c,given),['unavailable',None])
    for given in ('stats_early', 'stats_wider', 'authorized_same_proof_restored'):
        status, v = compare(c,given)
        check(valid_sample(v['facts']['sample']))
        check(sample_scan(c,v,given)['hits']==1)
        prove(given, [status,v['facts']['sample']['known_ms']], ['ok',stat_scope(given)['known_ms']])
    bad = deepcopy(data)
    bad['facts']['sample']['seat'] = 'P2'
    rejected('wrong observation evidence',lambda:sample_scan(c,bad))
    prove('missing sample scan',sample_scan(c,compare(c,'stats_late')[1],'stats_late')['hits'],0)
    prove('no authorization no scan',sample_scan(c,compare(c,'stats_no_match_grant')[1],'stats_no_match_grant'),None)
    before = dict(c,at_ms=4999)
    status, p = compare(before)
    prove('earlier sample', [status,values(p['hypothesis']),p['hypothesis']['damage']['value']],
          ['unverified', [[40,8,1],[180,5,3]],13])
    check(p['facts'] == {k:data['facts'][k] for k in ('unit','building')})
    for k in ('civilization','age','effective_ms'):
        v = deepcopy(c)
        v['state'][k] = None
        status, p = compare(v)
        prove('gap '+k,[status,p['gap'],'hypothesis' in p],['unverified',k,False])
    invalid = deepcopy(c)
    invalid['state']['tech']['revision'] = True
    prove('stats invalid',compare(invalid),['invalid_request',None])
    invalid['state']['tech']['revision'] = 2
    prove('stats unavailable',compare(invalid),['unavailable',None])


PROTOCOL = ROOT/'outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md'


def ferry(extra=0,targets=None,*,evidence=True,exact=None):
    """V1 fixed labels and reclassified starts use the same eligible cohort. All times relative to D."""
    count(extra)
    check(extra <= ROUTE_MAX)
    records = rows('opportunities.csv')
    keys_in = {r['match']+'/'+r['opportunity'] for r in records}
    check(len(keys_in)==len(records)==7)
    if targets is None:
        targets = keys_in
    check(type(targets) in (set,list,tuple,frozenset) and all(type(k) is str and k in keys_in for k in targets))
    check(len(set(targets))==len(targets))
    if exact is None:
        exact = {}
    check(type(exact) is dict and set(exact) <= keys_in)
    check(type(evidence) is bool or type(evidence) is dict and set(evidence) <= keys_in and
          all(type(v) is bool for v in evidence.values()))
    if evidence is not False:
        protocol = PROTOCOL.read_text(encoding='utf-8')
        check('采用指在安全时段内经外路启动' in protocol)
        check((PROTOCOL.parent/'opportunities.csv').read_bytes()==(W/'opportunities.csv').read_bytes())
    windows = {}
    for row in records:
        name = row['match']+'/'+row['opportunity']
        check(row['build']=='G1' and row['study']=='R-FERRY')
        ready = int(row['ready_rel_s'])*1000
        original = -int(row['outer_s'])*1000
        valid = evidence if type(evidence) is bool else evidence.get(name,True)
        historical = row['adopt'] if valid else 'unknown'
        check(ready<=original and historical in ('yes','no','unknown'))
        measured = exact.get(name)
        if name in exact:
            check(historical=='yes' and type(measured) is int and ready<=measured<=original)
        duration = -original + (extra if name in targets else 0)
        if duration > ROUTE_MAX:
            windows[name] = dict(ready_ms=ready,old_latest_ms=original,latest_ms=None,
                                 eligible=None,label=historical,exact_ms=measured,
                                 frozen=None,timely=None,gap='duration_out_of_range')
            continue
        latest = -duration
        eligible = ready<=latest
        timely = historical
        if historical=='yes' and latest<original:
            timely = 'unknown' if measured is None else 'yes' if measured<=latest else 'no'
        windows[name] = dict(ready_ms=ready,old_latest_ms=original,latest_ms=latest,
                             eligible=eligible,label=historical,exact_ms=measured,
                             frozen=historical if eligible else None,
                             timely=timely if eligible else None)

    def summary(states):
        parts = {k:sorted(n for n,x in states.items() if x==k) for k in ('yes','no','unknown')}
        y, u, n = len(parts['yes']), len(parts['unknown']), len(states)
        return dict(parts, known=n-u, bounds=[y,y+u,n] if n else None)

    def aggregate(mode):
        selected = {k:r[mode] for k,r in windows.items() if r['eligible']}
        groups = {}
        for name, state in selected.items():
            groups.setdefault(name.split('/')[0],[]).append(state)
        games = {m:'yes' if 'yes' in votes else 'no' if all(v=='no' for v in votes)
                 else 'unknown' for m,votes in groups.items()}
        return {'windows':summary(selected),'games':summary(games)}

    result = dict(windows=windows,frozen=aggregate('frozen'),timely=aggregate('timely'))
    pending = [name for name,row in windows.items() if row['eligible'] is None]
    if pending:
        result['unknown_eligibility'] = pending
    return result


def scan_and_recheck():
    c = comparison_request()['query']['context']
    for given in ('','stats_early','stats_wider','stats_different_loss'):
        cutoff = 5003 if given=='stats_wider' else 5001
        for when, effective in product((4999,5000,5001),(4999,5000)):
            request = deepcopy(c)
            request['at_ms'] = when
            request['state']['effective_ms'] = effective
            status, data, scan = compare_with_scan(request,given)
            expect = when==effective==5000
            check(exact(scan['selector'],request) and scan['conditions']==given)
            check(scan['point_ms']==when and scan['window']==[when,when+1])
            check(scan['cutoff_ms']==cutoff and scan['cutoff_seq']==3)
            check(scan['hits']==int(expect) and (scan['source'] is not None)==expect)
            check(('sample' in data['facts'])==expect)
            check(status==('conflict' if given=='stats_different_loss' else 'ok') if expect
                  else status=='unverified')
    earlier = deepcopy(c)
    earlier['state']['effective_ms']=4999
    _,_,negative = compare_with_scan(earlier,'stats_wider')
    _,data,positive = compare_with_scan(earlier,'stats_wider_fixed')
    prove('same cutoff old/new',[negative['cutoff_ms'],negative['hits'],negative['source'],
          positive['cutoff_ms'],positive['hits'],positive['source']],
          [5003,0,None,5003,1,'OBS1-late-fix'])
    check(valid_sample(data['facts']['sample']))
    check(negative['actual_source']=='OBS1-late')
    check(negative['selector']==positive['selector'])
    for given in ('stats_revoked','stats_hit_revoked','stats_no_match_grant'):
        prove('no read '+given,compare_with_scan(c,given)[2],None)
    for given,change in (('stats_order_missing',dict(known_ms=5000,known_seq=None)),
                         ('stats_cutoff_order_missing',dict(cutoff_seq=None)),
                         ('stats_late',dict(known_ms=5002))):
        scan = compare_with_scan(c,given)[2]
        check(scan['hits']==0 and scan['actual_source']=='OBS1' and scan['conditions']==given)
        check(exact(scan['simulation'],change) and scan['cutoff_ms']==5001)
    check(negative['simulation']==positive['simulation']=={})
    check(compare_with_scan(c)[1]['facts']['sample']['known_ms']==5001)
    prove('clock restoration',compare_with_scan(c,'authorized_same_proof_restored')[2]['window'],
          [5000,5001])


def ferry_tests():
    key = 'FG-02/B'
    votes = ('yes','no','unknown')
    sheet = {x['match']+'/'+x['opportunity']:x for x in rows('opportunities.csv')}
    info = sheet[key]
    journey = fg()['duration_ms']
    check(journey==42000 and all(int(v['outer_s'])*1000==journey for v in sheet.values()))
    check(info['reason']=='interrupted' and int(info['arrive_rel_s'])==3)
    def tally(report):
        return [[s['known'],s['bounds']] for s in (report['windows'],report['games'])]
    original = ferry()
    check(exact(original['frozen'],original['timely']))
    prove('V1 starts', [original['frozen']['windows'][x] for x in votes],
          [['FG-02/A','FG-02/B','FG-03/A','FG-04/A'],['FG-01/A','FG-05/A'],['FG-06/A']])
    prove('V1 occurrence', [original['frozen']['games'][x] for x in votes],
          [['FG-02','FG-03','FG-04'],['FG-01','FG-05'],['FG-06']])
    prove('V1 known and bounds',tally(original['timely']),[[6,[4,5,7]],[5,[3,4,6]]])
    without = ferry(evidence=False)
    check(exact(without,ferry(evidence=dict.fromkeys(sheet,False))))
    prove('missing protocol',tally(without['timely']),[[0,[0,7,7]],[0,[0,6,6]]])
    check(exact(ferry(),original))
    for name,row in sheet.items():
        boundary = -1000*int(row['ready_rel_s'])-journey
        for shift in (-1,0,1):
            for targets in (None,[name]):
                result = ferry(boundary+shift,targets)
                w = result['windows'][name]
                check(w['eligible']==(shift<=0) and w['latest_ms']==w['ready_ms']-shift)
                if shift==1:
                    check(w['frozen'] is None and w['timely'] is None)
                if targets:
                    check(all(record==original['windows'][k] for k,record in result['windows'].items()
                              if k!=name))
        lost = ferry(evidence={name:False})
        check(lost['windows'][name]['timely']==lost['windows'][name]['frozen']=='unknown')
    local = ferry(6001,{'FG-01/A'})
    check(exact(local['frozen'],local['timely']))
    prove('local known and bounds',tally(local['timely']),[[5,[4,5,6]],[4,[3,4,5]]])
    for interval in (6001,7000,7001,8000,8001,13000,13001,18000,18001):
        result = ferry(interval)
        active = {k for k,slack in zip(('FG-02/A','FG-03/A','FG-04/A','FG-05/A'),
                                       (13000,8000,18000,7000)) if interval<=slack}
        n = len(active)
        no = int('FG-05/A' in active)
        expected = [[n,[n-no,n-no,n] if n else None],[no,[0,n-no,n] if n else None]]
        for level in ('windows','games'):
            states = [result[v][level] for v in ('frozen','timely')]
            check(all(set(sum([s[v] for v in votes],[]))=={k if level=='windows' else k.split('/')[0]
                                                          for k in active} for s in states))
            prove('global '+str(interval)+' '+level,[[v['known'],v['bounds']] for v in states],expected)
    late = fg(extra_ms=7001)
    prove('7001 exact latest',[late['duration_ms'],late['latest_ms'],late['margin_ms']],[49001,1510999,-1001])
    prove('7001 earliest boundaries',[fg(ready_ms=t,extra_ms=7001)['margin_ms']
          for t in (1510000,1510999,1511000)],[999,0,-1])
    single = ferry(1,[key])
    check(single['windows'][key]['timely']=='unknown' and 'FG-02' in single['timely']['games']['yes'])
    missing = ferry(1,[key],evidence={'FG-02/A':False},exact={key:-42000})
    check('FG-02' in missing['timely']['games']['unknown'])
    for start, delay, outcome in ((-43000,4000,'yes'),(-42000,3000,'no')):
        check(start+journey+delay==3000)
        r = ferry(1,[key],exact={key:start})
        prove('possible start '+str(start),r['windows'][key]['timely'],outcome)
    for start in (-46000,-42001,-42000):
        check(ferry(1,[key],exact={key:start})['windows'][key]['timely']==('no' if start==-42000 else 'yes'))
    for bad in (-41000,-46001,-42000.0,True,None):
        rejected('impossible or malformed start '+str(bad),lambda:ferry(1,[key],exact={key:bad}))
    for denied in (False,{key:False}):
        rejected('unproved choice',lambda:ferry(1,[key],evidence=denied,exact={key:-43000}))
    rejected('unproved route',lambda:ferry(exact={'FG-05/A':-42000}))
    excluded = ferry(4001,[key],exact={key:-43000})['windows'][key]
    prove('V1 admissible but excluded',[excluded[k] for k in ('eligible','exact_ms','frozen','timely')],
          [False,-43000,None,None])
    for name,point in ((key,-41000),('FG-06/A',-43000),('FG-05/A',-43000),('FG-02/C',-43000)):
        rejected('excluded still checked '+name,lambda:ferry(18001,exact={name:point}))
    rejected('unknown window',lambda:ferry(1,['FG-02/C']))
    for invalid in ([key,key],key,[key,2],[[key]],False):
        rejected('malformed scope '+str(invalid),lambda:ferry(1,invalid))
    rejected('negative extra',lambda:ferry(-1))
    rejected('fractional shift',lambda:ferry(0.5))
    rejected('boolean duration',lambda:ferry(True))
    check(exact(original,ferry(1,[])))




def route_with_scan(context,given='',*,age='early'):
    """Run once. Outer caller already checked subject, version, rights and reference membership."""
    c = deepcopy(context)
    try:
        at,free,deadline,done = route_inputs(c)
        check(age in (None,'before','early'))
    except ValueError:
        return 'invalid_request',None,None
    if given not in (*EVALUATION_STATES,'C1','unknown_civilization','route_open'):
        return 'unavailable',None,None
    book = route_book()
    if book is None:
        return 'unavailable',None,None
    actor = c['actor']['id'] if c['actor'] else None
    state = c['state']
    reads, candidates, supports = {}, {}, {}
    scan = dict(selector=c,conditions=given,completed=done,age=age,
                reads=reads,candidates=candidates,supports=supports)

    take = rule_reader(book,reads)

    directory = 'route-open' if given=='route_open' else 'route-catalog'
    catalog = take(directory,'membership')
    check(catalog['goal']=='goal' and catalog['age']=='early')
    members = catalog['members']
    check(members==['a','b'] and type(catalog['complete']) is bool)
    exhaustive = actor is not None or catalog['complete']
    subjects = members if actor is None else [actor]
    common = take('tech-common','completed')
    check(common['age']=='early' and common['completed']=='all_effective' and common['exceptions']==[])
    required = common['prerequisites']
    missing = {t:sorted(set(required[t])-set(done)) for t in done if not set(required[t])<=set(done)}
    scan.update(catalog_complete=catalog['complete'],exhaustive=exhaustive,common_missing=missing,
                parameters=['/ref','/query/context'],purpose='wiki',port='research.route',
                book={k:v for k,v in book.items() if k!='teaching'},
                membership=dict(selected=subjects,available=members),
                common_checked={t:required[t] for t in done})
    for name in subjects:
        edge = 'candidates/'+name
        tech = take('tech-'+name,edge+'/restrictions')
        check(tech['actor']==name and tech['requires']=='tech-common')
        take(tech['requires'],edge+'/effective')
        reasons = ['missing_prerequisite'] if missing else []
        if age=='before' and done:
            reasons.append('before_early')
        reasons += ['forbidden_'+t for t in tech['forbidden'] if t in done]
        reasons += ['exclusive_'+''.join(g) for g in tech['exclusive'] if set(g)<=set(done)]
        row = candidates[name] = dict(reasons=reasons,required_age=common['age'],
                                      conditional_age=age is None)
        if reasons:
            continue
        rule = take('route-'+name,edge+'/goal')
        check(rule['actor']==name and rule['only'] is True)
        prereq = take(rule['common'],edge+'/closure')['prerequisites']
        goals = rule['goal']
        row.update(goal='+'.join(goals),prerequisites={k:prereq[k] for k in closure(goals,prereq)},
                   missing=closure(goals,prereq,done))
        if age=='before':
            continue
        slots = take('slots',edge+'/timing')
        take('slots',edge+'/payment')
        check(len(free) in slots['count'] and slots['type']=='lab' and slots['capacity']==slots['rate']==1
              and slots['pay']=='start' and slots['delay_ms']==0 and slots['income'] is False)
        work = job_data(take(rule['work'],edge+'/timing_and_due'))
        row['jobs'] = {k:list(work[k]) for k in row['missing']}
        schedule = plan(goals,at,free,done,prereq,table=work)
        finish = schedule['finish']
        due = dict(zip(('food','gold'),schedule['due'],strict=True))
        shortage = {k:max(0,v-state[k]) for k,v in due.items()}
        within = None if deadline is None else finish<=deadline
        affordable = not any(shortage.values())
        row.update(finish_ms=finish,timeline=[list(t) for t in schedule['timeline']],
                   within_deadline=within,due=due,shortage=shortage,affordable=affordable,
                   feasible=affordable and within is not False)

    viable = [k for k,item in candidates.items() if not item['reasons']]
    decision = dict(compatible=viable,excluded=[k for k in candidates if k not in viable],
                    conditional_age=age is None)
    scan['decision'] = decision
    if missing or (age=='before' and done) or (not viable and exhaustive):
        decision['outcome']='contradiction'
        result = {'gap':'completed'}
        gaps = (['actor'] if actor is None else [])+(['age'] if age is None else [])
        if gaps:
            result['limitations']=gaps
        return 'conflict',result,scan
    if age=='before':
        decision['outcome']='age_blocked'
        return 'inapplicable',{'blocked':'age'},scan
    for key in ('within_deadline','affordable','feasible'):
        decision[key] = None
        if exhaustive and viable:
            votes = {candidates[k][key] for k in viable}
            if len(votes)==1:
                decision[key] = votes.pop()
    if actor is None or age is None:
        result = {'gap':'actor' if actor is None else 'age'}
        if decision['feasible'] is False:
            hyp = {'feasible':False}
            for key in ('within_deadline','affordable'):
                if decision[key] is False:
                    hyp[key] = False
            result['hypothesis'] = hyp
            decision['outcome']='joint_veto'
        else:
            decision['outcome']='unresolved'
            return 'unverified',result,scan
        status = 'unverified'
    else:
        item = candidates[actor]
        need = [amount(item['shortage'][k],k) for k in ('food','gold') if item['shortage'][k]]
        hyp = dict(feasible=item['feasible'])
        if need:
            hyp['shortage']=need[0] if len(need)==1 else need
            if item['within_deadline'] is False:
                hyp['within_deadline']=False
        else:
            hyp.update(route=item['goal'],finish=amount(item['finish_ms']-at,'ms'))
        decision['outcome']='single'
        status,result = 'ok',{'hypothesis':hyp}
    paths = []
    for key,value in hyp.items():
        if type(value) is list:
            paths.extend('hypothesis/'+key+'/'+str(i) for i in range(len(value)))
        else:
            paths.append('hypothesis/'+key)
    if actor is not None:
        for uid in ('tech-'+actor,'route-'+actor,'slots'):
            supports[uid]=paths.copy()
    else:
        for uid in reads:
            if uid=='work-cost':
                continue
            supports[uid]=[p for p in paths if not (uid=='slots' and p=='hypothesis/affordable')]
    return status,result,scan




def route_dependents(scan,uid,fields=None):
    """Affected reads to revisit on correction, never a new authorization or a conclusion."""
    edge = scan['reads'].get(uid)
    if edge is None or (fields is not None and not set(edge['fields']).intersection(fields)):
        return []
    return edge['consumers'].copy()


def route_tests():
    base = next(v['request']['query']['context'] for v in read(W/'ports.json')
                if v['request']['request']=='t3')
    def ask(at=0,deadline=45000,food=90,gold=100,done='',actor=None,given='',age='early',slots=2):
        q = deepcopy(base)
        q['actor'] = ref('Civilization',actor) if actor else None
        q['at_ms'] = at
        s=q['state']
        s.update(deadline_ms=deadline,food=food,gold=gold,facilities=s['facilities'][:slots],
                 completed=[ref('Technology',k) for k in done])
        status,data,log = route_with_scan(q,given,age=age)
        check(log['selector']==q and log['conditions']==given)
        for uid,edge in log['reads'].items():
            raw = read(ROOT/edge['file'])
            for key in edge['locator'].strip('/').split('/'):
                raw = raw[key]
            check(exact(edge['value'],{k:raw[k] for k in edge['fields']}))
            check(edge['ref']==ref('Evidence',uid) and edge['consumers'])
        check(set(log['supports'])<=set(log['reads']))
        check(bool(log['supports'])==('hypothesis' in data))
        return status,data,log

    late = dict(feasible=False,within_deadline=False)
    poor = dict(feasible=False,affordable=False)
    mixed = dict(feasible=False)
    both = dict(late,affordable=False)
    for at,deadline,food,gold,verdict in [
            (0,41999,90,100,late),(0,42000,90,100,None),(0,45000,90,100,None),
            (3000,45000,90,100,None),(3001,45000,90,100,late),(3001,45001,90,100,None),
            (3000,45000,89,100,mixed),(3000,45000,89,99,poor),(3001,45000,89,99,both),
            (3001,None,90,100,None),(3001,None,90,59,poor)]:
        result = ask(at,deadline,food,gold)
        status,data,trace = result
        check(status=='unverified' and data['gap']=='actor')
        check(trace['candidates']['a']['finish_ms']==at+42000)
        check(trace['candidates']['b']['finish_ms']==at+45000)
        prove('route '+str((at,deadline,food,gold)),data.get('hypothesis'),verdict)
        open_status,open_data,open_scan = ask(at,deadline,food,gold,given='route_open')
        check(open_status=='unverified' and open_data=={'gap':'actor'} and not open_scan['exhaustive'])
    prove('slot competition',ask(0,44000,slots=1)[1]['hypothesis'],late)
    prove('completed A removes veto',ask(3001,done='A',food=50,gold=60)[1],{'gap':'actor'})
    prove('D settled',ask(done='D',food=0,gold=0)[2]['candidates']['b']['due'],{'food':0,'gold':0})
    prove('known both',ask(3001,actor='b',gold=60)[1]['hypothesis'],
          dict(late,shortage=amount(40,'gold')))
    prove('known money only',ask(actor='b',gold=60)[1]['hypothesis'],
          dict(mixed,shortage=amount(40,'gold')))
    prove('known open',ask(3001,actor='a',given='route_open')[1]['hypothesis'],
          dict(route='B+C',finish=amount(42000,'ms'),feasible=False))
    prove('age optimistic veto',research_path(ask(3001)[2]['selector'],None)[1]['hypothesis'],late)
    for done,reasons in [('B',[['missing_prerequisite']]*2),('ABCD',[['forbidden_D'],['exclusive_BC']]),
                         ('BCD',[['missing_prerequisite','forbidden_D'],['missing_prerequisite','exclusive_BC']])]:
        status,data,log = ask(done=done)
        check(status=='conflict' and data==dict(gap='completed',limitations=['actor']))
        check(all('finish_ms' not in row for row in log['candidates'].values()))
        check(set(log['reads'])=={'tech-common','tech-a','tech-b','route-catalog'})
        prove('candidate exclusions '+done,[log['candidates'][k]['reasons'] for k in 'ab'],reasons)
        opened = ask(done=done,given='route_open')
        check(opened[0]==('unverified' if done=='ABCD' else 'conflict'))
    before = ask(done='B')[2]
    after = ask(done='AB')[2]
    prove('common prerequisite restored',[before['common_missing'],after['common_missing']],
          [{'B':['A']},{}])
    check(route_dependents(before,'tech-common',['prerequisites']) and not route_dependents(before,'slots'))
    check(route_dependents(after,'slots') and not route_dependents(after,'work-cost',['expected']))
    check(route_dependents(after,'work-cost',['D']) and route_dependents(before,'tech-a',['forbidden']))
    check(not route_dependents(ask(actor='a')[2],'tech-b'))
    check(not route_dependents(ask(done='ABC')[2],'route-b'))
    check(route_with_scan(base,'revoke_object_and_change_epoch')==('unavailable',None,None))
    check(exact(route_with_scan(base,'authorized_same_proof_restored')[:2],route_with_scan(base)[:2]))
    for invalid in (None,0,[ref('Technology','A')]*2):
        c = deepcopy(base)
        c['state']['completed']=invalid
        check(route_with_scan(c)==('invalid_request',None,None))
    rejected('route late falsely sufficient',lambda:prove('wrong',ask(3001)[1],{'gap':'actor'}))
    rejected('route mixed falsely late',lambda:prove('wrong',ask(3000,food=89)[1]['hypothesis'],late))
    rejected('open catalog falsely exhaustive',lambda:prove('wrong',
             ask(3001,given='route_open')[1],{'gap':'actor','hypothesis':late}))




def route_book():
    book = read(K/'12B-route.json')
    if exact({k:v for k,v in book.items() if k!='teaching'},
             {'class':'synthetic','recording':'book1','build':'G1','ruleset':'standard1','revision':1}):
        return book


def rule_reader(book,reads):
    def take(uid,consumer):
        if uid not in reads:
            if uid=='work-cost':
                source = inputs('tech')
                value = {k:source[k] for k in ('work_s','food','gold','D')}
                path,where = W/'vectors.json','/tech'
            else:
                path,where,value = K/'12B-route.json','/teaching/'+uid,book['teaching'][uid]
            reads[uid] = dict(ref=ref('Evidence',uid),locator=where,file=str(path.relative_to(ROOT)),
                              fields=list(value),value=value,consumers=[])
        reads[uid]['consumers'].append(consumer)
        return reads[uid]['value']
    return take


def resume_inputs(context,given=''):
    """Authorized inputs for the caller's precheck. Only funded requests may enter resume."""
    check(given in (*EVALUATION_STATES,'C1','C1-resume'))
    c = deepcopy(context)
    book = route_book()
    check(book is not None)
    reads = {}
    take = rule_reader(book,reads)
    catalog = take('route-catalog','membership')
    tech = take('tech-a','actor')
    common = take(tech['requires'],'effective')
    rule = take('route-a','goal')
    slots = take('slots','occupied')
    check('a' in catalog['members'] and catalog['goal']=='goal' and
          catalog['age']==common['age']=='early' and common['completed']=='all_effective')
    check(tech['actor']==rule['actor']=='a' and tech['forbidden']==['D'] and tech['exclusive']==[]
          and rule['goal']==['B','C'] and rule['only'] is True and rule['common']==tech['requires'])
    required = common['prerequisites']
    check(required['B']==required['C']==['A'] and required['A']==[] and not common['exceptions'])
    check(slots['type']=='lab' and slots['capacity']==slots['rate']==1 and slots['pay']=='start'
          and slots['delay_ms']==0 and slots['income'] is False)
    table = job_data(take(rule['work'],'paid_and_pending'))
    validate_resume(c,table=table)
    state = c['state']
    n = len(state['facilities'])
    check(n in slots['count'])
    due = {resource:sum(table[node][i] for node in rule['goal'])
           for i,resource in enumerate(('food','gold'),1)}
    work = {k:table[k][0] for k in ['A',*rule['goal']]}
    durations = [work[node] for node in rule['goal']]
    tail = max(durations) if n==2 else sum(durations)
    return dict(selector=c,conditions=given,port='research.resume',purpose='wiki',
                parameters=['/ref','/query/context'],reads=reads,work=work,due=due,tail_ms=tail,
                book={k:v for k,v in book.items() if k!='teaching'})




def resume_reads():
    c = read(K/'resume.json')['request']['query']['context']
    expected = resume(c)
    given = 'C1-resume'
    scan,ticket = resume_precheck(c,given)
    prove('same register', [scan['due'],scan['work'],scan['tail_ms']],
          [{'food':50,'gold':60},{'A':12000,'B':20000,'C':30000},30000])
    check('tech-b' not in scan['reads'] and 'route-b' not in scan['reads'])
    check('expected' not in scan['reads']['work-cost']['value'])
    check(exact(resume(c,checked=ticket,given=given),expected))
    rejected('second use',lambda:resume(c,checked=ticket,given=given))
    rejected('untrusted snapshot',lambda:resume(c,checked=scan,given=given))
    scan,ticket = resume_precheck(c,given)
    scan['work']['A'] = 1
    rejected('replaced duration',lambda:resume(c,checked=ticket,given=given))
    scan,ticket = resume_precheck(c,given)
    rejected('changed conditions',lambda:resume(c,checked=ticket,given='current_changed'))
    scan,ticket = resume_precheck(c,given)
    wrong = deepcopy(c)
    wrong['state']['deadline_ms']-=1
    rejected('same result other input',lambda:resume(wrong,checked=ticket,given=given))
    short = deepcopy(c)
    short['state']['food']-=1
    scan,ticket = resume_precheck(short,given)
    check(scan['due']['food']==short['state']['food']+1)
    rejected('unfunded attempt',lambda:resume(short,checked=ticket,given=given))
    rejected('expired authorization',lambda:resume_precheck(c,'expired_rights'))
    for env in EVALUATION_STATES:
        scan,ticket = resume_precheck(c,env)
        check(exact(resume(c,checked=ticket,given=env),expected))
    r = next(v['request']['query']['context'] for v in read(W/'ports.json')
             if v['request']['request']=='t3')
    m = comparison_request()['query']['context']
    for env in EVALUATION_STATES:
        check(route_with_scan(r,env)[2]['conditions']==env)
        check(compare_with_scan(m,env)[2]['conditions']==env)
    for env in ('unknown_environment','revoke_object_and_change_epoch','expired_rights'):
        check(route_with_scan(r,env)==compare_with_scan(m,env)==('unavailable',None,None))
    bad = deepcopy(r)
    bad['state']['gold']=True
    check(route_value(bad)==evaluate('research.route',bad)==('invalid_request',None))
    lines = PROTOCOL.read_text(encoding='utf-8').splitlines()
    for line,text in ((7,'采用指在安全时段内经外路启动'),(13,'FG-02 / B'),
                      (30,'FG-02/B 反驳'),(32,'25:12 可动')):
        check(text in lines[line-1])



if __name__ == '__main__':
    for test in (scheduling, operators, construction, terrain, movement, course_tests, range_tests,
                 editing, economics, handoff,
                 revised_research, stat_tests, spawn_tests, scan_and_recheck, ferry_tests, route_tests,
                 resume_reads):
        test()

