"""009 T094. Read-only F8 and S02 design vectors. No service, UI or clock access."""
from itertools import permutations, product
from dataclasses import dataclass, replace
from pathlib import Path
import runpy

if not __debug__:
    raise RuntimeError('演算需要启用断言')

# ONE opportunity per canonical game in this frozen search. Unknown is not a no.
# game, series, roster, position, first contact visible, two options, joined
VISITS = (
    ('v1', 'X', True, True, True, True, True),
    ('v2', 'X', True, True, True, True, True),
    ('v3', 'Y', True, True, True, True, False),
    ('v4', 'Y', True, True, True, True, True),
    ('v5', 'Z', False, True, True, True, True),
    ('v6', 'Z', True, False, True, True, True),
    ('v7', 'Z', True, True, False, None, None),
)


def observe(rows):
    # New grants and member selection precede this exercise.
    unique = {}
    for row in rows:
        if unique.setdefault(row[0], row) != row:
            return 'CONFLICT'
    yes, no, excluded, pending = [], [], {}, []
    for match, series, roster, position, contact, choice, joined in unique.values():
        if not roster or not position:
            excluded[match] = 'roster' if not roster else 'position'
        elif not contact or choice is None:
            excluded[match] = 'eligibility?'
        elif not choice:
            excluded[match] = 'forced'
        elif joined is None:
            pending.append(match)
        else:
            (yes if joined else no).append(match)
    in_scope = yes + no + pending
    return dict(rate=(len(yes), len(yes)+len(no)) if yes or no else None,
                series=sorted({unique[m][1] for m in in_scope}),
                yes=yes, no=no, pending=pending, excluded=excluded)


def routes(pool, stages):
    """Exhaustive tiny example, one player. Each stage lists legal, trained."""
    return [(seq, sum(c not in t for c, (_, t) in zip(seq, stages)))
            for seq in permutations(pool, len(stages))
            if all(c in legal for c, (legal, _) in zip(seq, stages))]


A, H, V = '阿拉伯', '竞技场', '四湖'
CIVS = {A: ('不列颠', '法兰克', '玛雅'), H: ('埃塞俄比亚', '条顿', '葡萄牙'),
        V: ('意大利', '立陶宛', '日本')}


@dataclass(frozen=True)
class Decision:
    slot: int
    decision: str
    arena: str
    result: str  # W, L, redo, pending, admin+
    actual: tuple
    replaces: str = ''
    players: tuple = ('甲', '乙', '丙')  # actual is in this same player order


def replay(events, full=False):
    """Given signed source order and eligibility. One series + format per call."""
    current, seen, restart = {}, {}, {}
    for e in events:
        if (type(e.slot) is not int or not 1 <= e.slot <= 3 or
                not all(type(x) is str and x for x in (e.decision, e.result, e.arena))
                or type(e.replaces) is not str or type(e.actual) is not tuple
                or type(e.players) is not tuple
                or not all(type(x) is str and x for x in e.actual + e.players)):
            return 'INVALID'
        key = e.slot, e.decision
        if key in seen:
            if e != seen[key]:
                return 'CONFLICT'
            continue
        old = current.get(e.slot)
        if (old.decision if old else '') != e.replaces:
            return 'CONFLICT'
        if e.result == 'redo':
            # A pending verdict cannot erase a binding restart instruction.
            restart.setdefault(e.slot, (e.arena, e.players, e.actual))
        seen[key] = current[e.slot] = e
    wins = losses = 0
    pool = {c for team in CIVS.values() for c in team}
    arena = A
    for i in range(1, 4):
        e = current.get(i)
        state = (wins, losses, len(pool))
        if e is None:
            return state + (('GAP' if any(j > i for j in current) else arena),)
        if e.arena != arena:
            return state + ('RECHECK',)
        if e.result == 'pending':
            return state + ('PENDING',)
        if e.result not in ('W', 'L', 'admin+', 'redo'):
            return 'INVALID'
        if e.result == 'admin+':  # separate rule variant: award point only
            if e.actual:
                return 'INVALID'
        else:
            if (e.players != ('甲', '乙', '丙') or len(e.actual) != 3
                    or len(set(e.actual)) != 3 or not set(e.actual) <= pool):
                return state + ('RECHECK',)
            if i in restart and restart[i] != (e.arena, e.players, e.actual):
                return state + ('RECHECK',)
            if e.result == 'redo':
                return state + ('REDO',)
            pool.difference_update(e.actual)
        if e.result == 'L':
            losses += 1
        else:
            wins += 1
        if (not full and max(wins, losses) == 2) or i == 3:
            return wins, losses, len(pool), 'END'
        if i == 1:
            arena = H if losses else V
        else:
            arena = V if arena == H else H


def window(t, start=None, actor='乙', phase='interval', verified=True, earlier=None):
    # Trusted elapsed wall ms from fixture 19:00+08. None start = not started.
    deadlines = [180000] + [v for v in (start, earlier) if v is not None]
    return (type(t) is int and all(type(d) is int for d in deadlines)
            and verified is True and phase == 'interval'
            and actor in ('甲', '乙', '丙') and 0 <= t < min(deadlines))


def freeze(acks, t=158000, start=None, safe=True):
    """Test approved plan version 2 with all mandatory independent holds rechecked."""
    if not window(t, start):
        return 'UNAVAILABLE'
    if any(type(v) is not int or v < 1 for v in acks.values()):
        return 'INVALID'
    if safe is not True:  # A confirmed independent fallback is mandatory in P@2.
        return 'none'
    if set(acks) == set('甲乙丙') and all(v == 2 for v in acks.values()):
        return 'P@2'
    return 'home'


DECIDE = 712000


def flank(instruction_ms=710000, sent_ms=711000, *, side='L'):
    """Local observations only. No input about delivery to the captain."""
    if side not in ('L', 'R'):
        raise ValueError('side')
    if instruction_ms is None:
        return 'HOLD_' + side, 'NO_CALL'
    if type(instruction_ms) is not int or instruction_ms < 0:
        raise ValueError('instruction_ms')
    if instruction_ms >= DECIDE:
        return 'HOLD_' + side, 'NO_CALL'
    if sent_ms is not None and (type(sent_ms) is not int or sent_ms <= instruction_ms):
        raise ValueError('unverified order of call and reply')
    return 'HOLD_' + side, ('SENT' if sent_ms is not None and sent_ms < DECIDE else 'NO_REPLY')


def check_order(sent_ms, received_ms, *, sent_first=None):
    """Pair of independently bound event times, PRIOR to any receipt test."""
    if sent_ms is None or received_ms is None:
        return 'UNKNOWN'
    if any(type(t) is not int or t < 0 for t in (sent_ms, received_ms)):
        raise ValueError('message time')
    if sent_ms == received_ms:
        if type(sent_first) is not bool:
            return 'UNKNOWN'
        return 'OK' if sent_first else 'CONFLICT'
    return 'OK' if sent_ms < received_ms else 'CONFLICT'


def receipt(received_ms, *, before=None, complete=True, same=True):
    """Trusted audit of FIRST valid receipt. Only True licenses use at decision.

    Precondition on any supplied event: verified identity, order and provenance.
    complete=False means this check lacks necessary proof, e.g. after withdrawal.
    same=False means the only receipt was for a different signal, with full log.
    """
    if complete is not True or type(same) is not bool:
        return None
    if received_ms is None or same is False:
        return False
    if type(received_ms) is not int or received_ms < 0:
        raise ValueError('received_ms')
    if received_ms == DECIDE:
        return before if type(before) is bool else None
    return received_ms < DECIDE


def captain(timely, *, safe=True, side='L'):
    """Only the captain's own in-time receipt and local feasibility evidence."""
    if side not in ('L', 'R'):
        raise ValueError('side')
    return 'COVER_' + side if timely is True and safe is True else 'HOME'


def review_signal(sent, timely):
    """Independent authorized proofs in an exercise where the call arrived."""
    if sent is False:
        return 'CONFLICT' if timely is True else 'NO_REPLY'
    if sent is not True or timely is None:
        return 'UNKNOWN'
    return 'DELIVERED' if timely is True else 'SENT_NOT_TIMELY'


def audit(first=720000, repeat=True, second=732000, arrival=751000,
          cancel=False, covered=True, safe=True):
    # Scheduled amount 20 wood per posting, amount matched separately in evidence.
    # None = removed evidence. Positive = late; cancellation tested after payment 1.
    if (any(t is not None and (type(t) is not int or t < 0)
            for t in (first, second, arrival)) or
            any(v is not None and type(v) is not bool
                for v in (repeat, safe, cancel, covered))):
        raise ValueError('INVALID')
    lag = None if second is None else second - 730000
    reached = None if arrival is None else arrival - 750000
    if repeat is False or safe is False:
        return 'CHECK_HOME', None, None
    if cancel is True:
        lag = reached = None  # cancellation at 728000 only affects later obligations
    if repeat is not True or safe is not True or first is None or covered is not True:
        return 'UNKNOWN', lag, reached
    if first > 720000:
        return 'PAY1', lag, reached
    if cancel is True:
        return 'CHECK_EXIT', None, None
    if cancel is None:
        return 'UNKNOWN', lag, reached
    if lag is None:
        return 'UNKNOWN', lag, reached
    if lag > 0:
        return 'PAY2', lag, reached
    if reached is None:
        return 'UNKNOWN', lag, reached
    return ('ARRIVE' if reached > 0 else 'NONE'), lag, reached


def personal_trials():
    """Cross-check B01's two origins with the exact 13A public exercises.

    The identifiers are synthetic, never credentials. The browser must independently
    measure every item. The exercise checks typed inputs BEFORE comparing sets.
    """
    root = Path(__file__).resolve().parent
    shared = runpy.run_path(str(root / '13A2-return.py'))
    personal, accepts = shared['personal'], shared['accepts']
    same = runpy.run_path(str(root / '13A-state.py'))['same']
    # Subject + space, origin layer and destination bound independently of page.
    plan = ('plan', 'W', 'reader', 'S02', 'B01', '重开赛前计划',
            ('73', 'P', 1), '乙', 'SER-3@1', 'SET@1')
    branch = ('branch', 'W', 'reader', 'S02', 'B01', '重开渡口分支',
              ('74', 'west', 3), 'A', 'reader', 'ferry@1', 'n0@1', 'n1@1', 'G1', None)
    paths = {
        'plan': ('S02', 'B01', 'S02'),
        'branch': ('S02', 'B01', 'B02', 'B01', 'S02')
    }
    values = {'plan': ('阿拉伯', '乙'), 'branch': (1522000, 42000, '西坡', 2)}
    positive = negative = 0
    for row, other in [(plan, branch), (branch, plan)]:
        for w, start in product((390, 1440), ('closed', 'self', 'other')):
            case = (w, row[0], start)
            opened = {'closed': [], 'self': [row], 'other': [other]}[start]
            expected = {row, other} if start == 'other' else {row}
            action, hit, shown = personal(row, opened, [other, row], True)
            assert action == 'RESTORE' and same(hit, row) and shown == expected
            assert personal(row, shown, [row, other], True) == (action, hit, shown)
            base = shared['bottom']
            sample = dict(case=case, bottom=base, target='B01', layer='S02',
                          eligible=True, details=hit, open=shown, focus=hit, hit=hit,
                          readable=True, bounds=(36, 124, 300, 184), ring_visible=True,
                          panel=(12, 80, w-12, shared['widths'][w]-80), note='', close=base,
                          path=paths[row[0]], target_fields=values[row[0]], active=True)

            def matches(d):
                # 13A2-return only accepts pretyped observations. An integral float cannot be
                # accepted as a revision, even when the Python equality test says so.
                return (all(same(d[k], row) for k in ('details', 'focus', 'hit'))
                        and len(d['open']) == len(expected)
                        and all(any(same(a, b) for b in d['open']) for a in expected)
                        and d['active'] is True and same(case, d['case'])
                        and same(d['path'], paths[row[0]])
                        and same(d['target_fields'], values[row[0]])
                        and all(type(z) is int for z in d['bounds'] + d['panel'])
                        and accepts(case, d, row, expected))

            assert matches(sample)
            positive += 1
            fake = row[:6] + (row[6][:2] + (float(row[6][2]),),) + row[7:]
            for failure in [dict(details=other), dict(focus=other), dict(hit=other),
                            dict(open=shown-{row}), dict(open={fake}), dict(details=fake),
                            dict(readable=False), dict(layer='W01'), dict(note='私注'),
                            dict(bounds=(36, 124, 300, 825)), dict(ring_visible=False),
                            dict(active=False), dict(case=(w, other[0], start)),
                            dict(path=paths[other[0]]), dict(target_fields=values[other[0]])]:
                assert not matches(dict(sample, **failure))
                negative += 1
            assert personal(row, shown, [row], True)[2] == {row}
            for alt in ([other], [row, row], [fake], [row[:5]+('新动作',)+row[6:]]):
                assert personal(row, shown, alt, True) == ('TITLE', 'list', set())
            for permission in (None, False):
                assert personal(row, shown, [row], permission) == ('UNAVAILABLE', None, set())
    print('AC101 B01 synthetic', positive, 'rejected', negative)


def check():
    personal_trials()
    visits = observe(VISITS)
    assert visits == dict(rate=(3, 4), series=['X', 'Y'], yes=['v1', 'v2', 'v4'],
                          no=['v3'], pending=[], excluded={'v5': 'roster', 'v6': 'position',
                                                           'v7': 'eligibility?'})
    assert observe(VISITS + VISITS[:1]) == visits
    assert observe(VISITS + (VISITS[0][:-1]+(False,),)) == 'CONFLICT'
    assert observe(VISITS[1:])['rate'] == (2, 3) and observe(())['rate'] is None
    loss = (VISITS[0][:-1] + (None,),) + VISITS[1:]
    assert observe(loss)['pending'] == ['v1'] and observe(loss)['rate'] == (2, 3)
    assert routes('XY', [('XY', 'XY'), ('X', 'X')]) == [(('Y', 'X'), 0)]
    assert routes('XY', [('XY', 'XY'), ('XY', 'X')]) == [(('X', 'Y'), 1), (('Y', 'X'), 0)]
    print('AC096', visits, 'after', observe(VISITS[1:])['rate'])

    first = Decision(1, 'r1', A, 'L', CIVS[A])
    other = replace(first, decision='r2', result='W')
    correction = replace(other, replaces='r1')
    second = Decision(2, 's', H, 'W', CIVS[H])
    assert replay([replace(first, slot=True)]) == 'INVALID'
    assert replay([]) == (0, 0, 9, A)
    assert replay([first, first]) == (0, 1, 6, H)
    assert replay([first, other]) == 'CONFLICT'
    assert replay([first, replace(first, result='W')]) == 'CONFLICT'
    assert replay([first, correction]) == (1, 0, 6, V)
    assert replay([first, second, correction]) == (1, 0, 6, 'RECHECK')
    assert replay([first, second, replace(correction, result='pending')]) == (0, 0, 9, 'PENDING')
    redo = replace(first, result='redo')
    assert replay([redo]) == (0, 0, 9, 'REDO')
    restarted = replace(first, decision='r3', replaces='r1')
    assert replay([redo, restarted]) == (0, 1, 6, H)
    for illegal in (replace(restarted, actual=CIVS[H]),
                    replace(restarted, actual=CIVS[A][::-1]),
                    replace(restarted, players=('甲', '乙', '丁')),
                    replace(restarted, arena=V)):
        assert replay([redo, illegal]) == (0, 0, 9, 'RECHECK')
    midway = replace(first, decision='pending1', result='pending', replaces='r1')
    wrong = replace(restarted, actual=CIVS[V], replaces='pending1')
    assert replay([redo, midway, wrong]) == (0, 0, 9, 'RECHECK')
    print('AC097 restart', replay([redo, restarted]), replay([redo, midway, wrong]))
    assert replay([second]) == (0, 0, 9, 'GAP')
    assert replay([first, replace(second, actual=CIVS[A])]) == (0, 1, 6, 'RECHECK')
    assert replay([replace(first, result='admin+', actual=())]) == (1, 0, 9, V)
    for j, k in product('WL', repeat=2):
        next_map, last_map = (V, H) if j == 'W' else (H, V)
        games = [replace(first, result=j), Decision(2, 's', next_map, k, CIVS[next_map])]
        expected = (j+k).count('W'), (j+k).count('L'), 3, ('END' if j == k else last_map)
        assert replay(games) == expected
        assert replay(games, full=True)[3] == last_map
        for result in 'WL':
            end = replay(games + [Decision(3, 't', last_map, result, CIVS[last_map])])
            assert end == (expected if j == k else
                           (1 + (result == 'W'), 1 + (result == 'L'), 0, 'END'))
        print('AC097', j+k, expected)

    complete = dict.fromkeys('甲乙丙', 2)
    assert freeze(complete) == 'P@2'
    assert freeze(dict.fromkeys('甲乙丙', 2.0)) == 'INVALID'
    assert freeze(complete, safe=False) == freeze(complete, safe=None) == 'none'
    assert freeze({'甲':2, '乙':2}) == 'home'
    assert freeze({'甲':2, '乙':2, '丙':1}, safe=False) == 'none'
    assert freeze(complete, start=150000) == 'UNAVAILABLE'
    assert [window(t) for t in (-1, 0, 179999, 180000)] == [False, True, True, False]
    assert [window(t, 150000) for t in (149999, 150000, 151000)] == [True, False, False]
    assert not any((window(1, actor='教练'), window(1, phase='pause'), window(1, verified=None),
                    window(15000, earlier=15000), window(True)))
    print('AC098/099', freeze(complete), freeze(complete, start=150000))

    # Each line changes only the captain's receipt, keeping the left prefix fixed.
    assert check_order(711000, 710999) == 'CONFLICT'
    assert check_order(711000, 711000) == 'UNKNOWN'
    assert check_order(711000, 711000, sent_first=False) == 'CONFLICT'
    assert check_order(711000, 711000, sent_first=True) == 'OK'
    for t, flag, known, expected in (
            (711999, None, True, True), (712001, None, True, False),
            (None, None, True, False), (712000, None, True, None),
            (712000, True, True, True), (712000, False, True, False),
            (None, None, False, None)):
        if t is not None:
            assert check_order(711000, t) == 'OK'
        timely = receipt(t, before=flag, complete=known)
        assert timely is expected
        assert flank() == ('HOLD_L', 'SENT')
        assert flank(None, None, side='R') == ('HOLD_R', 'NO_CALL')
        assert captain(timely) == ('COVER_L' if expected is True else 'HOME')
        assert review_signal(True, timely) == {
            True: 'DELIVERED', False: 'SENT_NOT_TIMELY', None: 'UNKNOWN'}[expected]
        print('AC098', t, flag, known, flank(), captain(timely), review_signal(True, timely))
    assert flank(sent_ms=None) == ('HOLD_L', 'NO_REPLY')
    assert review_signal(False, False) == 'NO_REPLY'
    assert review_signal(False, True) == 'CONFLICT'
    assert review_signal(None, False) == 'UNKNOWN'
    assert captain(receipt(711999, same=False)) == 'HOME'
    assert flank(side='R') == ('HOLD_R', 'SENT')
    assert captain(True, side='R') == 'COVER_R'
    assert captain(True, safe=None) == captain(True, safe=False) == 'HOME'

    for reaction_ms, expected in [(2000, 'COVER_L'), (2001, 'HOME')]:
        can_reach = DECIDE + reaction_ms + 36000 <= 750000
        assert captain(receipt(711999), safe=can_reach) == expected

    assert audit() == ('PAY2', 2000, 1000)
    for bad in ({'first': False}, {'arrival': 751000.0}, {'repeat': 1}):
        try:
            audit(**bad)
        except ValueError as exc:
            assert str(exc) == 'INVALID'
        else:
            raise AssertionError(bad)
    assert audit(first=None) == audit(repeat=None) == audit(covered=False) == ('UNKNOWN', 2000, 1000)
    assert audit(cancel=True) == ('CHECK_EXIT', None, None)
    assert audit(second=730000) == ('ARRIVE', 0, 1000)
    assert audit(second=730000, arrival=750000) == ('NONE', 0, 0)
    assert audit(second=730001) == ('PAY2', 1, 1000)
    assert audit(first=720001) == ('PAY1', 2000, 1000)
    assert audit(first=720001, cancel=True) == ('PAY1', None, None)
    assert audit(first=720001, cancel=None) == ('PAY1', 2000, 1000)
    assert audit(first=None, cancel=True) == ('UNKNOWN', None, None)
    assert audit(first=720001, repeat=None, cancel=True) == ('UNKNOWN', None, None)
    assert audit(first=720001, repeat=receipt(712001)) == ('CHECK_HOME', None, None)
    assert audit(repeat=receipt(None, complete=False)) == ('UNKNOWN', 2000, 1000)
    assert audit(safe=None) == audit(repeat=receipt(712000)) == ('UNKNOWN', 2000, 1000)
    assert audit(safe=False) == ('CHECK_HOME', None, None)
    print('AC100 before cancellation', audit(first=720001, cancel=True))
    print('AC100', audit(), audit(first=None), audit(cancel=True))


if __name__ == '__main__':
    check()
