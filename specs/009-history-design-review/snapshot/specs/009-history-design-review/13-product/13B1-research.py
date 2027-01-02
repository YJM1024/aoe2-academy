"""M07 teaching checks. Read only the frozen tables, no upstream scripts."""
import csv
import hashlib
import itertools
import json
from copy import deepcopy
from fractions import Fraction as F
from pathlib import Path

D = Path(__file__).resolve().parents[1]
TEN = D / '10-cross-match'
SRC = D.parents[1] / 'outputs/design-pilot/kpx-01/10/0001/out'
U = 2**63 - 1


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def table(file):
    with (SRC / file).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def check_packet(data):
    clean = dict(data)
    digest = clean.pop('content')
    raw = json.dumps(clean, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    assert hashlib.sha256(raw.encode()).hexdigest() == digest


def address(row):
    return tuple(row[k] for k in ('match', 'actor', 'slot', 'source', 'window'))


def candidates():
    """Independent reconstruction from signal seconds and the second goal record."""
    goals = load(TEN / '10A-data.json')['window_goals']
    rows = {}
    for v in table('signals.csv'):
        k = v['source']
        t = dict(v)
        t.update(slot=int(v['slot']), window=int(v['window']))
        for a in ('receipt', 'free', 'travel', 'deadline', 'start', 'arrival'):
            t[a] = int(v[a]) * 1000 if v[a] else None
        assert t['path'] == 'open'
        t['formed'] = 1488000
        if k != 'a':
            g = goals[k]
            assert tuple(g['key']) == address(t) and g['deadline_ms'] == t['deadline']
            t['formed'] = g['formed_ms']
        rows[k] = t
    assert ''.join(rows) == 'abcdefg' and goals['c']['item'] == 'V02-c'
    return rows


def observe(t, extra=0):
    if type(extra) is not int or not 0 <= extra <= U:
        raise ValueError('duration')
    total = None if t['travel'] is None else t['travel'] + extra
    limit = None if total is None or total > U else t['deadline'] - total
    first = None if t['receipt'] is None else max(t['receipt'], t['free'], t['formed'])
    eligible = None if first is None or limit is None else first <= limit
    start = t['start']
    use = 'na'
    if eligible:
        use = 'unknown'
        in_window = start is not None and first <= start <= limit
        if in_window and t['route'] == 'outer':
            use = 'yes'
        # A known late start cannot qualify by changing route. A masked
        # start (c) still has no independent proof that the window was empty.
        elif (start is not None and t['order_covered'] == 'full'
              and (not in_window or t['route'] == 'short')):
            use = 'no'
    at = t['arrival']
    return eligible, use, None if at is None else at <= t['deadline']


def summary(obs):
    windows = {k: v for k, v in obs.items() if v[0] is True}
    groups = {}
    for k, item in obs.items():
        groups.setdefault(BASE[k]['match'], []).append(item)
    appears = []
    for group in groups.values():
        if any(v[1] == 'yes' for v in group):
            appears.append(True)
        elif any(v[0] for v in group) and all(v[0] is False or v[1] == 'no' for v in group):
            appears.append(False)

    def count(values):
        known = [v for v in values if v is not None]
        return [sum(known), len(known)] if known else None

    choices = [None if use == 'unknown' else use == 'yes' for _, use, _ in windows.values()]
    y, n = [count(at for _, use, at in windows.values() if use == flag) for flag in ('yes', 'no')]
    gap = F(*y) - F(*n) if y and n else None
    return dict(adoption=count(choices), appearance=count(appears),
                arrival=count(at for _, _, at in windows.values()),
                use_arrival=y, other_arrival=n,
                delta=None if gap is None else [gap.numerator, gap.denominator])


BASE = candidates()
CASES = load(TEN / 'research.json')['cases']


def scores(obs):
    s = summary(obs)
    return [s[k] for k in ('adoption', 'appearance', 'arrival')]


def ferry():
    for name in ('baseline', 'late', 'gap', 'withdraw', 'omit5', 'regrant'):
        src = deepcopy(BASE)
        if name == 'late':
            src['a']['free'] = 1522000
        if name == 'gap':
            src['a']['order_covered'] = 'gap'
        if name == 'withdraw':
            src['a']['receipt'] = None
        if name == 'omit5':
            del src['f']
        data = CASES[name]['response']['data']
        check_packet(data)
        obs = {k: observe(t) for k, t in src.items()}
        assert [address(r) for r in data['rows']] == [address(t) for t in src.values()]
        for row in data['rows']:
            k = row['source']
            assert obs[k] == (row['eligible'], row['adopt'], row['on_time'])
            for field in ('start', 'arrival', 'deadline', 'free', 'receipt', 'travel'):
                assert row[field + '_ms'] == src[k][field]
            if k != 'a':
                for ref in ('action', 'result', 'prefix'):
                    assert row['refs'][ref][1:3] == [row['match'], k]
        s = summary(obs)
        assert all(data['score'][k] == v for k, v in s.items())
        print(name, scores(obs), s['delta'])
    for code, names in [(403, ['denied', 'partial_rights', 'lost_replay']),
                        (409, ['stale']), (410, ['old']), (422, ['spoof'])]:
        for n in names:
            reply = CASES[n]['response']
            assert reply['status'] == code and reply['data'] is reply['snapshot'] is None
    data = CASES['baseline']['response']['data']
    rows = data['rows']
    assert rows[2]['refs']['goal'][1:3] == ['window_goals', 'c']
    # Explicitly reject selecting b via c's match id or through a changed locator.
    def resolves(row, key):
        return address(row) == address(BASE[key]) and row['refs']['result'][2] == key
    assert resolves(rows[2], 'c') and resolves(rows[5], 'f') and not resolves(rows[1], 'c')
    mixed = dict(rows[2], refs=rows[1]['refs'])
    assert not resolves(mixed, 'c')
    assert BASE['b']['arrival'] < BASE['c']['formed']
    obs = {k: observe(t) for k, t in BASE.items()}
    assert scores({}) == [None] * 3
    for key, coverage, choice, rates, delta in [
            ('d', 'full', 'unknown', [[3, 5], [2, 4], [3, 6]], [0, 1]),
            ('f', 'full', 'no', [[4, 6], [3, 5], [3, 6]], [1, 6]),
            ('f', 'gap', 'unknown', [[4, 5], [3, 4], [3, 6]], [2, 3])]:
        probe = dict(obs)
        probe[key] = observe(dict(BASE[key], route='unknown', order_covered=coverage))
        assert probe[key] == (True, choice, True)
        assert scores(probe) == rates and summary(probe)['delta'] == delta
    for at, choice in [(1518000, 'unknown'), (1518001, 'no')]:
        assert observe(dict(BASE['d'], route='unknown', start=at))[1] == choice
    for k, patch, expected in [
            ('d', dict(route='unknown'), [[3, 5], [2, 4], [3, 6]]),
            ('d', dict(route='short'), [[3, 6], [2, 5], [3, 6]]),
            ('f', dict(travel=None), [[4, 5], [3, 4], [2, 5]]),
            ('c', dict(start=None), [[3, 5], [3, 5], [3, 6]]),
            ('c', dict(arrival=None), [[4, 6], [3, 5], [3, 5]])]:
        altered = dict(obs)
        altered[k] = observe(dict(BASE[k], **patch))
        assert scores(altered) == expected
    for extra, state in ((U - 42000, False), (U - 41999, None)):
        a = observe(BASE['a'], extra)
        assert a[0] is state and scores(dict(obs, a=a)) == [[4, 5], [3, 4], [3, 5]]
    try:
        observe(BASE['a'], U + 1)
    except ValueError:
        pass
    else:
        raise AssertionError('accepted U+1')
    for times, high in [([1758000], F(5, 12)), ([1758000, 1758001], F(3, 4))]:
        values = []
        for c, e, g in itertools.product(times, (1560000, 1560001), (1513000, 1518001)):
            test = dict(obs, c=observe(dict(BASE['c'], start=c)),
                        e=observe(dict(BASE['e'], arrival=e)),
                        g=observe(dict(BASE['g'], route='outer', start=g, order_covered='full')))
            values.append(F(*summary(test)['delta']))
        assert (min(values), max(values)) == (F(-1, 10), high)
    for extra, kept, old, limited in [(6001, 'bdef', [3, 4], [0, 1]),
                                      (7001, 'bde', [3, 3], None)]:
        full = {k: observe(t, extra) for k, t in BASE.items() if observe(t, extra)[0]}
        assert ''.join(full) == kept and scores({k: obs[k] for k in kept})[0] == old
        small = {k: (True, 'no' if obs[k][1] == 'no' else 'unknown', None) for k in kept}
        assert scores(small)[0] == limited
        if extra == 6001:
            assert scores(full)[0] == [1, 4]
            for k in 'bd':
                assert scores(dict(small, **{k: full[k]}))[0] == [0, 2]
    # An empty query now loses its completeness. A stale entry has the
    # right match and time but the wrong dependency, and must fail parity.
    full = {k: observe(dict(t, order_covered='gap') if k == 'a' else t)
            for k, t in BASE.items()}
    stale = dict(obs)
    assert stale != full and summary(stale) != summary(full)
    stale['a'] = observe(dict(BASE['a'], order_covered='gap'))
    assert stale == full and summary(stale) == summary(full)
    print('AC047–054 OK')


def ferry_location():
    v = load(D / '09-ai-review/09C-vectors.json')
    c1, c2, c3 = (next(x for x in v['responses'] if x['id'] == k)
                  for k in ('C1', 'C2', 'C3'))
    pre, work, result = (r['cells'] for r in (c1, c2, c3))
    [ticket] = result['arrival']
    event = c3['proofs'][ticket]
    plan = pre['plan']
    assert v['source_atoms'] == {'E06.d/observation': 'E06.seen', 'E06.d/receipt': 'E06.d'}
    assert 'seen' not in v['support']['slack'] and 'msg' in v['support']['slack']
    assert plan['arrive_by_ms'] - pre['route'][0] - max(
        pre['free']['release_ms'], pre['msg'][0]['delivered_ms']) == 6000
    assert plan['target'] == 'G/inside' and work['move']['start_route'] == 'S'

    def valid(record):
        return (record['target'] == plan['target'] and record['locator'] == 'E08/arrival'
                and record['task_root'] == work['move']['task_root'] == 'FG-01/A/1'
                and record['units'] == v['common']['units'] == ['a9', 'a10', 'a11', 'a12'])

    assert valid(event) and event['at_ms'] == BASE['a']['arrival']
    for bad in ('F', 'G', 'G/outside'):
        assert not valid(dict(event, target=bad))
    assert not valid(dict(event, units=['a9', 'a10', 'a11']))
    assert [event['at_ms'] - t for t in (plan['arrive_by_ms'], result['gate'], work['start'])] == [
        22000, 12000, 42000]
    for field, other in [('arrival_delta', 'plan'), ('breach_delta', 'gate'), ('duration', 'start')]:
        assert set(v['support'][field]) == {'arrival', other}
    print('R4 FG-01 task, location, unit and independent fields OK')


def expansion(rows, plan, second):
    '''Six authorized observation rows only. Validate before any response or comparison.'''
    if [r['game'] for r in rows] != [f'EC-0{i}' for i in range(1, 7)]:
        raise ValueError('EC roster')
    decision, limit = plan['decision'], plan['latest_start']
    sequence = ('order', 'start', 'building_done', 'first_work', 'delivered')
    required = {'game', 'order', 'start', 'deposit_ms', 'slots', 'work_closed', 'delivered'}
    obs = {}
    for t in rows:
        if not required <= t.keys() or t.keys() - required - {'building_done', 'first_work', 'tech_done', 'net_delta_wood'}:
            raise ValueError('EC fields')
        if type(t['work_closed']) is not bool or type(t['slots']) is not int or t['slots'] not in (1, 2):
            raise ValueError('EC coverage or slots')
        for k in sequence + ('tech_done', 'deposit_ms'):
            x = t.get(k)
            if x is not None and (type(x) is not int or x < 0):
                raise ValueError('EC clock')
        chain = [decision] + [t[k] for k in sequence if t.get(k) is not None]
        if chain != sorted(chain):
            raise ValueError('EC reversed time')
        tech = t.get('tech_done')
        if tech is not None and (tech < decision or any(
                t[k] < tech for k in ('first_work', 'delivered') if t.get(k) is not None)):
            raise ValueError('EC parallel research')
        start = t['start']
        if t['work_closed'] and start is None and any(
                t[k] <= limit for k in sequence[2:] if t.get(k) is not None):
            raise ValueError('EC empty scan conflict')
        deposit = t['deposit_ms']
        cash = None if deposit in (None, decision) else (
            plan['wood'] - plan['held'] + (plan['deposit'] if deposit < decision else 0) - plan['price'])
        periods = plan['research_ms'][0], second
        research = max(periods) if t['slots'] == 2 else sum(periods)
        at = decision + max(plan['build_ms'], research) + plan['train_ms']
        ok = at <= plan['deadline'] and (None if cash is None else cash >= 0)
        use = 'na'
        if ok:
            if start is not None and decision <= start <= limit:
                use = 'yes'
            else:
                use = 'no' if t['work_closed'] else 'unknown'
        delivered = t['delivered']
        obs[t['game']] = (ok, use, None if delivered is None else delivered <= plan['deadline'], at, cash)
    return obs


def economy():
    d = load(D / '09-ai-review/economy.json')
    plan, rows = d['plan'], d['rows']
    packet = CASES['expansion']['response']['data']
    check_packet(packet)
    assert len(rows) == len(packet['rows']) == 6
    for case in ('lesson_result', 'one_only', 'paid_outside'):
        denial = CASES[case]['response']
        assert denial['status'] == 403 and denial['data'] is denial['snapshot'] is None
    for case in ('pay_early', 'pay_late', 'pay_tie'):
        prefix = CASES[case]['response']['data']
        assert not {'rows', 'score', 'start_ms', 'arrival_ms', 'on_time'} & prefix.keys()

    def rates(batch):
        good = [r for r in batch.values() if r[0]]
        return ([sum(v[1] == 'yes' for v in good), sum(v[1] != 'unknown' for v in good)],
                [sum(v[2] is True for v in good), sum(v[2] is not None for v in good)])

    obs = expansion(rows, plan, 30000)
    for row in packet['rows']:
        assert address(row) == (row['match'], 'X', 1, 'e', 1)
        assert obs[row['match']] == (row['eligible'], row['adopt'], row['on_time'],
                                     row['earliest_ms'], row['free_wood_less_price'])
    assert [k for k, v in obs.items() if v[0]] == ['EC-01', 'EC-05', 'EC-06']
    assert rates(obs) == (packet['score']['adoption'], packet['score']['arrival']) == ([1, 2], [2, 3])
    for ms in (35000, 35001, 36000):
        changed = expansion(rows, plan, ms)
        if ms == 35000:
            assert rates(changed) == rates(obs)
        else:
            assert all(v[0] is False for v in changed.values()) and rates(changed) == ([0, 0], [0, 0])
        if ms == 36000:
            assert {v[3] for v in changed.values()} == {146000, 166000}
            assert changed['EC-04'][4] is None

    def trial(game, expected, on_time=2, **patch):
        sample = deepcopy(rows)
        sample[game - 1].update(patch)
        for ms in (30000, 36000):
            try:
                answer = expansion(sample, plan, ms)
            except ValueError:
                assert expected is None
            else:
                assert expected is not None
                assert rates(answer) == ((expected, [on_time, 3]) if ms == 30000 else ([0, 0], [0, 0]))

    for closed in (True, False):
        trial(6, None, order=109007, start=109006, work_closed=closed)
        trial(6, None, order=110003, start=None, first_work=110002, work_closed=closed)
        trial(6, [1, 2] if closed else [1, 1], order=110003, start=None,
              first_work=110003, delivered=110003, work_closed=closed, on_time=3)
        for bad in (99998, 99999):
            trial(6, None, start=bad, work_closed=closed)
        for start in (100000, 110000):
            trial(6, [2, 2], start=start, work_closed=closed)
        trial(6, [1, 2] if closed else [1, 1], start=111000, work_closed=closed)
        for col in ('building_done', 'first_work', 'delivered'):
            trial(5, None if closed else [1, 2], work_closed=closed, **{col: 110000})
            trial(5, [1, 3] if closed else [1, 2], work_closed=closed, **{col: 110001})
    trial(5, [1, 3], work_closed=True, tech_done=110000)
    trial(1, None, building_done=100500)
    trial(5, None, tech_done=143001)
    trial(5, None, tech_done=99999)
    trial(5, None, first_work=100999)
    trial(6, None, start=True)
    assert expansion(rows, plan, 30000) == obs
    print('AC061 ER1 and ER2 OK')


def cross():
    counts = {(a, b): [] for a in ('open', 'closed') for b in 'XY'}
    seen = set()
    for t in table('cross.csv'):
        i = int(t['match'][1:])
        assert i not in seen
        seen.add(i)
        expected = ('open' if i <= 100 else 'closed', 'X' if i <= 10 or 101 <= i <= 190 else 'Y')
        assert expected == (t['terrain'], t['arm'])
        counts[expected].append(int(t['on_time']))
    assert seen == set(range(1, 201))
    assert [(sum(v), len(v)) for v in counts.values()] == [(8, 10), (63, 90), (36, 90), (3, 10)]
    for b, total, half in [('X', 44, 60), ('Y', 66, 50)]:
        s, t = (counts[a, b] for a in ('open', 'closed'))
        assert sum(s + t) == total
        assert (F(sum(s), len(s)) + F(sum(t), len(t))) * 50 == half
    print('AC055 Cross-1 OK')


def garrison():
    demo = load(SRC / 'scenarios.json')
    roster, near = demo['garrison'], demo['near']
    other = list(map(F, near['other']))

    def read(mode):
        values = []
        for i, entry in enumerate(roster):
            current, inside = set(entry['eligible']), set(entry['inside'])
            if i and mode in ('away', 'respawn', 'reenter'):
                current.remove('b1')
                if mode != 'away':
                    current.add('b2')
                if i == 1 and mode == 'reenter':
                    inside.add('b2')
            if i == 1 and mode == 'empty':
                current.clear()
            values.append(F(len(current & inside), len(current)) if current else None)
        if None in values:
            return values, None
        investment = sum(abs(x-y) for x, y in zip(values, other)) / 4
        differences = (F(1, 4), F(1, 10), F(1, 5), investment)
        return values, sum(F(w)*x for w, x in zip(near['weights'], differences))

    assert read('base') == ([F(1, 4), F(2, 4), F(2, 5), 0], F(9, 50))
    assert read('away') == ([F(1, 4), F(1, 3), F(2, 4), 0], F(29, 150))
    assert read('respawn')[1] == F(77, 400)
    assert read('reenter') == read('base')
    assert read('empty')[1] is None
    assert read('base')[1] == F(9, 50)
    print('D03 current owners and regenerated identities OK')


def named_publications():
    # Exact event anchors, independent of the Audit-1 sample tolerance.
    reference = {('A', 101), ('B', 104), ('C', 107), ('D', 112)}
    reports = [('p1', 'A', 101), ('p2', 'B', 104), ('p3', 'A', 101), ('p4', 'X', 112)]
    extra = [('p5', 'E', 115)]

    def tally(batch, status):
        events = set(reference)
        if status == 'positive':
            events.add(('E', 115))
        seen, hit = {}, set()
        duplicate = wrong = pending = 0
        for p, label, ms in batch:
            event = label, ms
            if p in seen:
                if seen[p] != event:
                    raise ValueError('publication conflict')
                continue
            seen[p] = event
            if p == 'p5' and status == 'pending':
                pending += 1
            elif event in hit:
                duplicate += 1
            elif event in events:
                hit.add(event)
            else:
                wrong += 1
        assert len(seen) == len(hit) + duplicate + wrong + pending
        return len(hit), duplicate, wrong, pending, len(seen), len(events)

    assert tally(reports, 'pending') == (2, 1, 1, 0, 4, 4)
    assert tally((reports + extra) * 2, 'pending') == (2, 1, 1, 1, 5, 4)
    assert tally(reports + extra, 'positive') == (3, 1, 1, 0, 5, 5)
    assert tally(reports + extra, 'empty') == (2, 1, 2, 0, 5, 4)
    assert tally([('p1', 'A', 102)], 'pending') == (0, 0, 1, 0, 1, 4)
    try:
        tally(reports + [('p1', 'A', 102)], 'pending')
    except ValueError:
        pass
    else:
        raise AssertionError('duplicate id with changed content')
    print('D04 named denominator, pending references and event anchors OK')


def early():
    demo = load(TEN / '10C.json')
    points = []
    for row in demo['rows']:
        x, y, w, h, direction = row['c1']['xy']
        if direction is None:
            assert row['match'] in demo['handoff']['unknown']
            continue
        u = F(x, w) if direction == 'E' else 1 - F(x, w)
        assert u == F(y, h)  # This example is on the diagonal.
        start = row['c1']['start'][0]
        points.append((F(start - 10000, 10000), u, [start <= i for i in (11000, 14000, 17000, 20000)]))
    distances = []
    for (a, x, s), (b, y, t) in itertools.combinations(points, 2):
        distances.append((abs(a-b) + abs(x-y) + F(sum(i != j for i, j in zip(s, t)), 4)) / 5)
    assert distances == [F(1, 25), F(33, 100), F(29, 100)]
    # The distance would change only if we used execution instead of cumulative starts.
    b = demo['rows'][1]
    assert (b['match'], b['c1']['start'][0], b['c2']['at']) == ('EY-02', 13000, 30000)
    for end, expected, mistaken in [(30000, '0111', F(1, 25)), (13500, '0000', F(19, 100)),
                                     (14000, '0000', F(19, 100)), (14001, '0100', F(7, 50))]:
        execution = [13000 <= t < end for t in (11000, 14000, 17000, 20000)]
        assert ''.join(str(int(x)) for x in execution) == expected
        assert distances[0] + F(sum(x != y for x, y in zip(points[0][2], execution)), 20) == mistaken
    assert demo['handoff']['status'] == 'PROPOSE_ONLY' and demo['handoff']['counter'] == 'EY-02'
    for order in itertools.permutations('ABC'):
        d = {'AB': 12, 'AC': 26, 'BC': 14}
        pairs = [''.join(sorted(p)) for p in itertools.combinations(order, 2)]
        first = min(pairs, key=d.get)
        assert first == 'AB' and max(d[p] for p in pairs if p != first) > 18
    assert [w['id'] for w in demo['audit']] == ['W1', 'W2', 'W3', 'W4', 'W5']
    tp = fn = fp = 0
    for item in demo['audit']:
        ref, pred = item['ref'], item['pred']
        if ref is None:
            continue
        def best(i, rest):
            if i == len(ref):
                return 0
            choices = [best(i+1, rest)]
            for j, p in enumerate(rest):
                if p[1] == ref[i][1] and abs(p[2]-ref[i][2]) <= 1:
                    choices.append(1 + best(i+1, rest[:j]+rest[j+1:]))
            return max(choices)
        n = best(0, pred)
        weight = 1 / F(item['pi'])
        tp += n * weight
        fn += (len(ref) - n) * weight
        fp += (len(pred) - n) * weight
    assert (tp, fn, fp) == (4, 8, 4)
    print('AC056 early and audit OK')


def series():
    selected = {'v1': True, 'v2': True, 'v3': False, 'v4': True,
                'v5': '阵容', 'v6': '位置', 'v7': '画面'}
    for remove, want in [((), (3, 4)), (('v1',), (2, 3))]:
        used = [v for k, v in selected.items() if type(v) is bool and k not in remove]
        assert (sum(used), len(used)) == want
    print('AC096 local teaching rows OK')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('run with assertions enabled')
    ferry_location()
    ferry()
    cross()
    early()
    garrison()
    named_publications()
    economy()
    series()
