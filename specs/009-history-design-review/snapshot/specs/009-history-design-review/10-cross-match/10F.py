"""009 r1 • T032–033. Offline design witnesses only. No model, service or persistent writes."""
import json
import runpy
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

K = Path(__file__).resolve().parent
H = K.parents[2] / 'outputs/design-pilot/kpx-01/10/0001/out'


def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def digest(x):
    return sha256(canon(x).encode()).hexdigest()


def nat(x):
    return type(x) is int and x >= 0


def text(x):
    return type(x) is str and bool(x.strip())


def admissible(check, binding, now_ms, limits):
    """10E checks a verified receipt against server-side expectations. No signing or activation."""
    ids = set('job study rev snapshot prior candidate scope receiptSet'.split())
    ints = set('grant watermark validUntil'.split())
    required = ids | ints | {'cost', 'latency', 'equal', 'complete', 'gaps', 'blocked'}
    if not all(type(x) is dict for x in [check, binding, limits]):
        return False
    if set(binding) != required or set(check) != required:
        return False
    if set(limits) != {'unit', 'cap', 'p95_ms', 'timeout'}:
        return False
    if check['equal'] is not True or check['complete'] is not True or check['gaps'] != [] or check['blocked'] != []:
        return False
    if not all(text(check[k]) for k in ids) or not all(nat(check[k]) for k in ints):
        return False
    if not nat(now_ms) or now_ms >= check['validUntil'] or not check['grant']:
        return False
    c, t = check['cost'], check['latency']
    if type(c) is not dict or set(c) != {'unit', 'net', 'held', 'cap'}:
        return False
    if type(t) is not dict or set(t) != {'p50_ms', 'p95_ms', 'timeout', 'total'}:
        return False
    if not all(nat(v) for obj in (limits, c, t) for k, v in obj.items() if k != 'unit'):
        return False
    try:
        if canon(binding) != canon(check):
            return False
    except (ValueError, TypeError):
        return False
    return (text(c['unit']) and c['unit'] == limits['unit'] and c['held'] == 0
            and c['net'] <= c['cap'] == limits['cap']
            and t['p50_ms'] <= t['p95_ms'] <= limits['p95_ms']
            and t['timeout'] <= limits['timeout'] and t['timeout'] < t['total'])


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def fixture():
    return read(K / '10F-vectors.json')


# Registered 32-field N19/R-FERRY/V1 method. Never infer it from today's A or D.
V1_PROTOCOL = '6e8bd77252965bddd0418d72a53cfac368c8fdafd8e0f1ddb36335005f79191c'


def v1_header(packet, *, report=False):
    expected = dict(study='R-FERRY',rev='V1',use='study',watermark=1,protocol=V1_PROTOCOL)
    if report:
        expected['method'] = 'ferry-effect/1'
    else:
        expected['purpose'] = 'discovery'
    return type(packet) is dict and all(type(packet.get(k)) is type(v) and packet[k]==v
                                        for k,v in expected.items())


def require_current(issuer, case, *packets, analysis=None):
    """Current study grant first. Only registration and header fields, never action or result rows."""
    def authorized():
        if issuer['upstream_ok'](case,'full') is not True:
            raise ValueError('DENIED')
    authorized()
    try:
        if (issuer['protocol_ok']() is not True or digest(issuer['data']['protocol'])!=V1_PROTOCOL
                or any(not v1_header(p) or not issuer['protocol_ok'](p) for p in packets)):
            raise ValueError('PREFIX_DRIFT')
        if analysis is not None:
            if analysis['METHOD']!='ferry-effect/1' or not analysis['v1'](analysis['DESIGN'].get('protocol')):
                raise ValueError('protocol_conflict')
            for packet in packets:
                analysis['require_protocol'](packet,issuer)
    finally:
        authorized()


def observation_digest(packet):
    """D uses the observed base for a what-if, never the simulation as another observation."""
    content = {k:v for k,v in packet.items() if k!='digest'}
    if packet['scenario']=='whatif':
        content.pop('simulation')
        content['scenario']='base'
    return digest(content)


def compare(local_a, local_d, full_a, full_d, *, issuer=None, analysis=None):
    """Static V1 evidence equality. Pass the active issuer for a current-batch decision."""
    try:
        if issuer is not None:
            require_current(issuer, local_a['scenario'], local_a, full_a, analysis=analysis)
        for a,d in ((local_a,local_d),(full_a,full_d)):
            if not v1_header(a) or not v1_header(d,report=True):
                return False
            if a['digest']!=digest({k:v for k,v in a.items() if k!='digest'}) or d['digest']!=observation_digest(a):
                return False
            if any(canon(a[k])!=canon(d[k]) for k in ('snapshot','branch','epoch','freeze',
                                                       'choice_digest','observed_digest','fingerprint')):
                return False
        same = canon(local_a)==canon(full_a) and canon(local_d)==canon(full_d)
        if issuer is not None:
            require_current(issuer, local_a['scenario'], local_a, full_a, analysis=analysis)
        return same
    except (KeyError, ValueError, TypeError):
        return False


def dependencies(issuer, case, roster):
    """Minimal educational 66 index. Source versions stay fixed except for these supplier events."""
    versions = {}
    subscribers = {}
    scope = {k: roster[k] for k in ('tenant','subject','use')}
    assert scope == {'tenant':'demo', 'subject':'research-service', 'use':'study'}
    events = fixture()['providerEvents'].get(case, {})
    goals = roster['goal_inputs']
    items = {r['match']: r for r in roster['intake']}
    def edge(node, version, key):
        versions[node] = digest(version)
        subscribers.setdefault(node, set()).add(key)
    for identity in roster['expected']:
        k = tuple(identity)
        game, _, _, src, _ = k
        edge(('intake',game), items[game], k)
        # Opaque evidence bindings stay available only for the currently authorized keys.
        edge(('permitted',game), [scope,game,'G1'], k)
        if src != 'a':
            goal = goals[src]
            assert canon(goal['key']) == canon(identity)
            edge(('goal',src), goal, k)
        patch = {f:v for f,v in issuer['variant'](case,src).items() if f != 'proposed_ms'}
        for port, names in [('prefix', ('receipt_ms','free_ms')), ('scan',('order_covered','survey')),
                            ('action', ('orders','route','start')), ('result', ('arrival',))]:
            edge((port,src), {f:patch[f] for f in names if f in patch}, k)
        assert set(patch) <= set('receipt_ms free_ms order_covered survey orders route start arrival'.split())
        if src == 'a':
            edge(('permission','09'), roster['epoch'], k)
            edge(('fact','09'), events.get('fact','F1'), k)
            edge(('negative','C5'), events.get('C5','full'), k)
    return versions, subscribers


def incremental(issuer, analysis, case, previous):
    # Resolve grants and identifiers, never compute a full A or D here.
    parents = () if previous is None else (previous.get('a'),)
    require_current(issuer, case, *parents, analysis=analysis)
    if case=='whatif' and (not parents or parents[0].get('scenario')!='base'):
        raise ValueError('PREFIX_DRIFT')
    roster = issuer['roster'](case)
    require_current(issuer, case, *parents, analysis=analysis)
    versions, edges = dependencies(issuer, case, roster)
    ids = [tuple(k) for k in roster['expected']]
    assert len(ids) == len(set(ids))
    old_v, old_e = previous['index'] if previous else ({},{})
    old = previous['points'] if previous else {}
    if previous:
        assert old.keys()==previous['point_digests'].keys()
    changed_inputs = {n for n in versions.keys() | old_v.keys() if versions.get(n) != old_v.get(n)}
    affected = set(ids) - old.keys()
    for node in changed_inputs:
        affected |= edges.get(node,set()) | old_e.get(node,set())
    removed = sorted(k[3] for k in old.keys() - set(ids))
    carried, changed = {}, []
    for k in ids:
        if k in affected:
            changed.append(k[3])
        else:
            assert all(old_v[n] == versions[n] for n in edges if k in edges[n])
            # Only the authorized projected fields are unsealed at each of the three stages.
            carried[k[3]] = old[k]
    local = issuer['get_rows'](changed, case, carried)
    require_current(issuer, case, local, *parents, analysis=analysis)
    rows, reused = local['rows'], list(carried)
    points = {tuple(row[f] for f in issuer['KEY']):row for row in rows}
    assert list(points) == ids and len(rows) == len(ids)
    for k in ids:
        if k not in affected:
            assert canon(points[k]) == canon(carried[k[3]])
            assert digest(points[k]) == previous['point_digests'][k], ('stale point', k)
    # D's cohort statistics depend on the full current partition. Only the point work is local.
    observed = previous['a'] if case == 'whatif' else local
    if (observed['observed_digest']!=local['observed_digest'] or
            observed['digest']!=observation_digest(local)):
        raise ValueError('PREFIX_DRIFT')
    d = {k:observed[k] for k in ('study','rev','snapshot','fingerprint','digest','epoch','watermark','branch','protocol','freeze','observed_digest','choice_digest')}
    # Recheck ownership for every choice before accepting any results, using the same issuer.
    require_current(issuer, case, local, observed, analysis=analysis)
    report = analysis['tabulate'](rows, observed['freeze'], observed['choice_digest'],
                                  order_at=analysis['order_reader'](issuer, case),
                                  task_at=analysis['task_reader'](issuer, case))
    d.update(method=analysis['METHOD'], scope='synthetic-only', use='study', inference='descriptive_only',
             interval=None, recommendation=None, **report)
    result = dict(a=local, d=d, rows=rows, changed=changed, removed=removed, reused=reused,
                  points=points, point_digests={k:digest(r) for k,r in points.items()}, index=(versions,edges))
    require_current(issuer, case, local, observed, analysis=analysis)
    if not v1_header(d, report=True):
        raise ValueError('PREFIX_DRIFT')
    return result


def exercise():
    issuer = runpy.run_path(str(K / '10A.py'))
    analysis = runpy.run_path(str(K / '10D.py'))
    sets = fixture()['changeSets']
    out = {}
    def visit(case, path=()):
        if case in out:
            return out[case]
        assert case not in path
        parent = sets[case][0]
        previous = None if parent is None else visit(parent, path + (case,))
        out[case] = incremental(issuer, analysis, case, previous)
        return out[case]
    for key in sorted(sets):
        visit(key)
    # All deltas already frozen. Only now compare against the expected scopes and full replay.
    for case, local in out.items():
        del local['points'], local['point_digests'], local['index']
        assert [local['changed'], local['removed']] == [list(v) for v in sets[case][1:]], case
        full = issuer['build'](case)
        oracle = analysis['evaluate'](deepcopy(full), issuer=issuer)
        local['equal'] = compare(local['a'], local['d'], full, oracle, issuer=issuer, analysis=analysis)
        assert local['equal'], ('full replay mismatch', case)
    return out


def ferry_checks():
    x = exercise()
    for case, delta in [('base', [1,6]), ('late', [-1,3]), ('omit5', [2,3])]:
        result = x[case]['d']
        assert result['delta'] == delta
        if case != 'base':
            assert result['adoption'] == [4,5] and result['appearance'] == [3,4]
    assert x['late']['a']['fingerprint'] != x['omit5']['a']['fingerprint']
    assert x['recover']['a']['fingerprint'] == x['base']['a']['fingerprint']
    assert x['recover']['a']['digest'] != x['base']['a']['digest']
    assert x['whatif']['d']['delta'] == x['base']['d']['delta']
    assert x['gap']['rows'][0]['adopt'] is None and x['withdraw']['rows'][0]['eligible'] is None
    assert x['withdraw']['rows'][0]['on_time'] is False
    def counter(case):
        return {r['source'] for r in x[case]['rows'] if r['eligible'] is True
                and r['adopt'] is False and r['on_time'] is True}
    assert counter('late') == {'f'} and counter('omit5') == set()
    # Deliberately permute proof, type or counterexample while holding all summaries and hashes still.
    a, d = x['base']['a'], x['base']['d']
    for field, value in [('refs',{}), ('adopt',0), ('scan','gap')]:
        wrong = deepcopy(a)
        wrong['rows'][0][field] = value
        assert not compare(wrong, d, a, d)
    wrong = deepcopy(d)
    wrong['windows'] = []
    assert not compare(a, wrong, a, d)
    assert compare(dict(reversed(list(a.items()))), d, a, d)
    for case in ('base','late','omit5','withdraw','gap','recover'):
        r = x[case]
        print(case, 'refresh', ''.join(r['changed']), 'drop', ''.join(r['removed']) or '-',
              'reuse', ''.join(r['reused']) or '-', 'rates', *(r['d'][k] for k in
              ('adoption','appearance','arrival','delta')), 'equal', r['equal'])
    print('A/D comparison', len(x), 'branches. Mutated proof, type, coverage and windows rejected.')


def registration_checks():
    """Compare both routes to the registered business rules, even when the two routes agree."""
    from unittest.mock import patch
    a,d = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    live = a['data']['protocol']
    baseline = incremental(a,d,'base',None)
    cases = {'base':baseline}
    for case in ('withdraw','late','omit5','whatif'):
        cases[case] = incremental(a,d,case,baseline)
    def conflict(op):
        try:
            op()
        except ValueError as exc:
            assert str(exc) in ('PREFIX_DRIFT','protocol_conflict'),exc
        else:
            raise AssertionError('a different registration was treated as V1')
    def current(x,y):
        return compare(x['a'],x['d'],y['a'],y['d'],issuer=a,analysis=d)
    def restore():
        for case,old in cases.items():
            prior = baseline if case=='whatif' else old
            x = incremental(a,d,case,prior)
            full = a['build'](case)
            y = dict(a=full,d=d['evaluate'](full,issuer=a))
            assert current(x,y) and current(x,old) and not x['changed']
    def forbidden(*args,**kwargs):
        raise AssertionError('opened a later stage on an unregistered protocol')
    changes = [dict(rev='V2'),dict(rev='V2',id='N19/R-FERRY/V2'),dict(inclusive=False),dict(tick_ms=2)]
    for change in changes:
        with patch.dict(live,change):
            for case,old in cases.items():
                prior = baseline if case=='whatif' else old
                conflict(lambda: incremental(dict(a,get_rows=forbidden),d,case,prior))
                if case!='whatif':
                    conflict(lambda: incremental(a,d,case,None))
                conflict(lambda: a['build'](case))
                conflict(lambda: d['evaluate'](old['a'],issuer=a))
                assert not current(old,old)
        assert current(baseline,baseline)

    # Both loaders start with the same wrong rule. Their agreement does not define the method.
    original = Path.read_text
    def changed_source(path,*args,**kwargs):
        text = original(path,*args,**kwargs)
        if path==K/'10A-data.json':
            value = json.loads(text)
            value['protocol']['inclusive'] = False
            return canon(value)
        return text
    with patch.object(Path,'read_text',changed_source):
        first,second = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    assert first['data']['protocol']==second['DESIGN']['protocol']!=live
    conflict(lambda: incremental(first,second,'base',None))
    conflict(lambda: incremental(a,second,'base',baseline))
    conflict(lambda: first['build']('base'))
    conflict(lambda: second['evaluate'](baseline['a'],issuer=a))

    # Different evidence on an old parent, including a pair of equally wrong outputs.
    wrong = deepcopy(baseline)
    wrong['a']['protocol'] = wrong['d']['protocol'] = digest(first['data']['protocol'])
    wrong['a']['digest'] = wrong['d']['digest'] = observation_digest(wrong['a'])
    assert not compare(wrong['a'],wrong['d'],wrong['a'],wrong['d'])
    for case in ('base','whatif'):
        conflict(lambda: incremental(dict(a,get_rows=forbidden),d,case,wrong))
    conflict(lambda: incremental(a,d,'whatif',cases['late']))

    # Recheck the current source after roster, assembly, calculation and full replay.
    for phase in ('roster','get_rows','tabulate','evaluate'):
        def changed(*args,**kwargs):
            result = (a if phase in a else d)[phase](*args,**kwargs)
            live['tick_ms'] = 2
            return result
        with patch.dict(live):
            if phase=='evaluate':
                packet = a['build']()
                report = changed(packet,issuer=a)
                assert not current(baseline,dict(a=packet,d=report))
            else:
                source = dict(a,roster=changed,get_rows=forbidden) if phase=='roster' else a
                if phase=='get_rows':
                    source = dict(a,get_rows=changed)
                target = dict(d,tabulate=changed if phase=='tabulate' else forbidden)
                conflict(lambda: incremental(source,target,'whatif',baseline))
            assert live['tick_ms']==2
    with patch.dict(a['data'],protocol_v2=dict(live,**changes[1])):
        restore()
    # An equivalent new copy and a different field order are still V1.
    with patch.dict(a['data'],protocol=dict(reversed(list(live.items())))):
        assert current(incremental(a,d,'base',baseline),baseline)
    assert current(incremental(a,d,'base',None),baseline)
    print('V1: four changed rules, five branches, same-source drift and binding at handoffs checked')


def target_checks():
    """These are internal regression mutations. No extra public observation grants."""
    a = runpy.run_path(str(K / '10A.py'))
    d = runpy.run_path(str(K / '10D.py'))
    def forbidden(*args, **kwargs):
        raise AssertionError('full reader used before local assembly')
    def counted(sources, case, reused):
        assert set(sources).isdisjoint(reused)
        reads[case] = sorted(sources)
        return a['get_rows'](sources, case, reused)
    reads = {}
    issuer, analysis = dict(a,build=forbidden,get_rows=counted), dict(d,evaluate=forbidden)
    baseline = incremental(issuer,analysis,'base',None)
    vectors = fixture()['targetProbes']
    locals_ = {case:incremental(issuer,analysis,case,baseline) for case in vectors}
    assert set(vectors) == set(a['GOAL_CASES'])
    for case,local in locals_.items():
        full = a['build'](case)
        assert reads[case] == list(vectors[case])
        result = local['d']
        assert compare(local['a'],result,full,d['evaluate'](full,issuer=a),issuer=a,analysis=d)
        rows = {r['source']:r for r in result['windows']}
        if case == 'fGap':
            assert rows['f']['adopt'] is None and rows['f']['on_time'] is True
            assert (result['adoption'],result['appearance'],result['arrival'],result['delta']) == (
                [4,5],[3,4],[3,6],[2,3])
            assert result['counterexamples']['other_but_met'] == []
            assert result['counterexamples']['timely_but_failed'] == [rows['c']['key']]
            continue
        goals = dict(zip('bc',case[-2:]))
        for k,state in goals.items():
            expect = {'Y':True,'N':False,'U':None}[state]
            assert rows[k]['goal'] is expect and rows[k]['eligible'] is expect
            assert rows[k]['adopt'] is (True if expect else None)
            assert (rows[k]['key'] in result['unknown']['eligibility']) == (expect is None)
            assert rows[k]['on_time'] is (k=='b')
        count = case[-2:].count('Y')
        assert result['adoption'] == [2+count,4+count]
        assert result['appearance'] == ([3,5] if count else [2,4])
        assert result['arrival'] == [2+int(goals['b']=='Y'),4+count]
        order = (goals['b']=='Y',goals['c']=='Y')
        assert result['delta']=={(1,1):[1,6],(1,0):[1,2],(0,1):[0,1],(0,0):[1,2]}[order]
    # Presence and rates identical, eligibility evidence differs. Reject a stale cache hit.
    y, n = locals_['goalYU'], locals_['goalYN']
    assert y['d']['delta']==n['d']['delta'] and y['d']['unknown']!=n['d']['unknown']
    assert not compare(y['a'],y['d'],n['a'],n['d'])
    print('Local goal cases + fGap',len(vectors),'changed points',sum(len(reads[k]) for k in vectors))


def result_registry_checks():
    """Change only A's in-memory registrar. D retains its original independent bounds."""
    a,d = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    def local(case, previous):
        reads = []
        def reader(issuer, scenario):
            assert issuer is a and scenario == case
            task_at = d['task_reader'](issuer,scenario)
            def lookup(source):
                reads.append(source)
                return task_at(source)
            return lookup
        result = incremental(a,dict(d,task_reader=reader),case,previous)
        assert sorted(reads) == list('abdfg' if case=='outcomeGap' else 'abcdfg')
        return result
    def verify(case, result):
        full = a['build'](case)
        assert compare(result['a'],result['d'],full,d['evaluate'](full,issuer=a),issuer=a,analysis=d)
    def reject(old):
        for code, operation in [('RESULT_DRIFT',lambda: local('base',old)),
                                ('source_replaced',lambda: d['evaluate'](old['a'],issuer=a))]:
            try:
                operation()
            except ValueError as err:
                assert str(err)==code
            else:
                raise AssertionError(('stale result accepted',code))
    base = local('base',None)
    verify('base',base)
    registry = a['data']['task_windows']
    entry = registry.pop('c')
    try:
        reject(base)
        rebuilt = local('base',None)
        changed = local('once',base)
        missing = local('outcomeGap',base)
        for case, result in [('base',rebuilt), ('once',changed), ('outcomeGap',missing)]:
            verify(case,result)
            assert result['changed'] == (list('abcdefg') if case=='base' else ['c'])
            c = next(r for r in result['d']['windows'] if r['source']=='c')
            assert c['arrival_ms'] is c['on_time'] is None
            assert c['key'] in result['d']['unknown']['arrival']
            assert (result['d']['arrival'],result['d']['delta']) == ([3,5],[1,2])
            if case=='outcomeGap':
                assert 'result_conflict' not in c['refs']
            else:
                assert c['refs']['result_conflict']==dict(reason='WINDOW_UNKNOWN',raw_ms=1803000)
        assert rebuilt['d']['adoption']==[4,6] and not rebuilt['d']['counterexamples']['timely_but_failed']
        assert all(base['a'][k]==rebuilt['a'][k] for k in ('fingerprint','freeze','choice_digest'))
        assert base['a']['observed_digest']!=rebuilt['a']['observed_digest']
        assert [k[3] for k in base['points'] if base['point_digests'][k]!=rebuilt['point_digests'][k]]==['c']
    finally:
        registry['c'] = entry
    reject(rebuilt)
    restored = local('base',None)
    verify('base',restored)
    assert compare(restored['a'],restored['d'],base['a'],base['d'])
    print('A-only task registration removed and restored: stale results rejected, full and local agree')


def order_checks():
    """Exercise private A projections. Never mutate the shared CSV reader or any files."""
    a,d = [runpy.run_path(str(K/file)) for file in ('10A.py','10D.py')]
    ns = a['get_rows'].__globals__
    parents = a['data']['order_parent']
    edit, closed = {}, False
    def raw(name, field=None, accepted=None):
        if closed:
            assert name not in ('signals.csv','10A-result.csv'), name
        rows = a['raw'](name,field,accepted)
        if name in ('signals.csv','10A-action.csv'):
            for row in rows:
                row.update(edit.get(row['source'],{}))
        return rows
    def ask(auth,fact,part,seen):
        assert not closed or part!='result', 'q8'
        return a['ask'](auth,fact,part,seen)
    def task_change(source):
        assert not closed, 'task_windows'
        return a['task_change'](source)
    def forbidden(*args):
        raise AssertionError('D opened a task window')
    def reject(reason,case,previous):
        nonlocal closed
        closed = True
        try:
            incremental(a,dict(d,task_reader=lambda *_: forbidden),case,previous)
        except ValueError as err:
            assert str(err)==reason, (case,reason,err)
        else:
            raise AssertionError(('accepted stale or ambiguous orders',case))
        finally:
            closed = False
    def checked(case='base',previous=None):
        result = incremental(a,d,case,previous)
        full = a['build'](case)
        assert compare(result['a'],result['d'],full,d['evaluate'](full,issuer=a),issuer=a,analysis=d)
        return result
    def row(result,src):
        return next(r for r in result['d']['windows'] if r['source']==src)
    ns.update(raw=raw,ask=ask,task_change=task_change)
    base = checked()
    pending = checked('goalYU',base)
    for order in ('m2','m2r'):
        for route in ('outer','short','unknown'):
            edit['c'] = dict(orders=order,route=route)
            for case,previous in [('base',None),('base',pending),('goalYU',base),('goalYN',base)]:
                reject('ROOT_COLLISION',case,previous)
    edit['c'] = dict(route='unknown')
    uncertain = checked('base',pending)
    assert uncertain['changed']==['c'] and row(uncertain,'c')['adopt'] is None
    assert row(uncertain,'c')['on_time'] is False
    assert (uncertain['d']['adoption'],uncertain['d']['delta'])==([3,5],[1,2])
    edit.clear()
    edit['d'] = dict(orders='m2',route='unknown')  # identical order name, different game
    other = checked()
    assert row(other,'d')['adopt'] is None and row(other,'d')['on_time'] is True
    assert [other['d'][k] for k in ('adoption','appearance','arrival','delta')]==[[3,5],[2,4],[3,6],[0,1]]
    edit.clear()
    edit['c'] = dict(orders='child')
    parents.update(child='m3',unused='unused')
    direct = checked()
    parents.update(child='via',via='m3')
    reject('CHOICE_DRIFT','base',direct)
    linked = checked()
    assert row(direct,'c')['root']==row(linked,'c')['root']=='m3'
    assert row(direct,'c')['refs']['action_revision']!=row(linked,'c')['refs']['action_revision']
    assert direct['a']['freeze']==linked['a']['freeze'] and direct['a']['choice_digest']!=linked['a']['choice_digest']
    assert direct['d']['delta']==linked['d']['delta']==[1,6]
    assert not compare(direct['a'],direct['d'],linked['a'],linked['d'])
    parents['m6']='m6'  # f's inaccessible chain cannot block a study excluding f.
    omitted = checked('omit5',linked)
    assert omitted['removed']==['f'] and omitted['d']['delta']==[2,3]
    print('24 duplicate roots stopped before results, uncertain routes preserved, same-root reissue checked')


def blind_order():
    """Watch the actual 09 projections and both revision checks, using a private issuer."""
    from unittest.mock import patch
    issuer = runpy.run_path(str(K/'10A.py'))
    analysis = runpy.run_path(str(K/'10D.py'))
    ns = issuer['get_rows'].__globals__
    events = []
    def freeze(change, before, intake, auth):
        assert all('adopt' not in r and 'on_time' not in r and 'result' not in r['refs'] for r in before)
        stamp = issuer['freeze'](change,before,intake,auth)
        events.append('freeze')
        return stamp
    def seal(bundle, choices):
        assert all('adopt' in r and 'arrival_ms' not in r and 'result' not in r['refs'] for r in choices)
        stamp = issuer['seal_choices'](bundle,choices)
        events.append('seal')
        return stamp
    def signals(stage, expected):
        events.append(stage)
        return issuer['signals'](stage,expected)
    def versions(stage,*args,**kwargs):
        if stage!='prefix':
            events.append(stage+'-index')
        return issuer['projection_revisions'](stage,*args,**kwargs)
    def transfer(auth,request,*args,**kwargs):
        part = request['part']
        assert issuer['phase'].get()==part and auth['scope']==['observed-'+part]
        assert request['key']=={'prefix':'q1','action':'q2','result':'q8'}[part]
        events.append(request['key'])
        return issuer['transfer'](auth,request,*args,**kwargs)
    def read_source(path):
        if path.name=='09C-vectors.json':
            events.append('point')
        return issuer['read'](path)
    def scan(*args,**kwargs):
        events.append('C5')
        return issuer['empty_receipt'](*args,**kwargs)
    def exact(expected):
        assert events==expected, (events,expected)
        events.clear()
    with patch.dict(ns,freeze=freeze,seal_choices=seal,signals=signals,transfer=transfer,
                    read=read_source,empty_receipt=scan,projection_revisions=versions):
        with patch.dict(issuer['data'],c5_grant=None):
            with patch.dict(issuer['wire']['sessions']['s1'],scope=['observed-prefix']):
                issuer['qualify']()
                exact(['prefix','q1','freeze','q1'])
            assert issuer['get_row']('c')['source']=='c'
            exact(['prefix','freeze','action-index','action','seal','action-index','result-index',
                   'result','action-index','result-index'])
        baseline = None
        cases = sorted(issuer['CHANGES'] | issuer['GOAL_CASES'])
        for case in ['base']+cases:
            local = incremental(issuer,analysis,case,baseline)
            # Reused a skips only the first q1. q2 and the point/scan follow its current rights.
            first = ['q1'] if 'a' in local['changed'] else []
            action = ['q2']
            if case!='withdraw':
                action.append('point')
                if case not in ('late','lateReceipt'):
                    action.append('C5')
            prior = ['q1','action-index']+action
            tail = prior+['result-index','q8']
            exact(['prefix']+first+['freeze','q1','action-index','action']+action+
                  ['seal']+prior+['result-index','result','q8']+tail)
            assert issuer['revisions_equal'](local['a']) is True
            exact(prior+tail+tail)
            if baseline is None:
                baseline = local
        stale = deepcopy(baseline)
        target = next(r for r in stale['points'].values() if r['source']=='c')
        target['refs']['result'][-1] = 'swapped'
        try:
            incremental(issuer,analysis,'gap',stale)
        except AssertionError as err:
            assert err.args[0][0]=='stale point'
        else:
            raise AssertionError('stale reference accepted')

    # A failed recheck stops the batch even if every row could have been reused.
    def drift(edge,field,code,previous):
        fired = []
        def change(*args,**kwargs):
            stamp = issuer[edge](*args,**kwargs)
            fired.append(edge)
            if field=='goal':
                goal['goal']='no'
            if field=='revoke':
                grant['scope']=['observed-prefix','observed-action']
            return stamp
        def source(path):
            x = issuer['read'](path)
            if fired and path.name=='bridge.json':
                if field=='q1':
                    x['prior']['delivered_ms']-=1
                if field=='q2':
                    x['after']['coverage_closed_ms'][0]+=1
            if fired and field=='C5' and path.name=='09C-vectors.json':
                x['search']['complete']=False
            return x
        def guard(name):
            def call(*args,**kwargs):
                if name=='projection_revisions':
                    assert args[0]!='result' and not (fired and edge=='freeze' and args[0]=='action')
                elif name=='raw':
                    assert args[0] not in ('10A-result.csv','signals.csv')
                elif name=='ask':
                    assert args[2]!='result'
                else:
                    raise AssertionError(('outcome read after drift',name))
                return issuer[name](*args,**kwargs)
            return call
        goal = issuer['data']['window_goals']['c']
        grant = issuer['wire']['sessions']['s1']
        hooks = {name:guard(name) for name in ('projection_revisions','raw','ask','outcome','reuse_result')}
        with patch.dict(goal), patch.dict(grant), patch.dict(ns,read=source,**{edge:change},**hooks):
            try:
                incremental(issuer,analysis,'base',previous)
            except ValueError as err:
                assert fired==[edge] and str(err)==code, (edge,field,err)
            else:
                raise AssertionError(('changed source accepted',edge,field))
    for previous in (None,baseline):
        drift('freeze','goal','PREFIX_DRIFT',previous)
        for field,code in [('goal','PREFIX_DRIFT'),('q1','VERSION_CONFLICT'),('q2','VERSION_CONFLICT'),
                           ('C5','CHOICE_DRIFT'),('revoke','DENIED')]:
            drift('seal_choices',field,code,previous)
    restored = incremental(issuer,analysis,'base',baseline)
    assert compare(restored['a'],restored['d'],baseline['a'],baseline['d'])
    def premature(source):
        raise AssertionError(('task lookup before choice seal',source))
    try:
        analysis['tabulate'](baseline['rows'],baseline['a']['freeze'],'wrong',task_at=premature,
                             order_at=analysis['order_reader'](issuer,'base'))
    except ValueError as err:
        assert str(err)=='choice_seal'
    else:
        raise AssertionError('wrong seal accepted')
    print('N20 and c stay in scope,',len(cases)+1,'ordered builds and receipt checks, 12 early stops')


def preview():
    p = fixture()['preview']
    # Re-evaluate the selection domain, including members with no previous matching window.
    pool = runpy.run_path(str(K/'10A.py'))['qualify']()['intake']
    reasons = {r['match']:r['status'] for r in pool if r['build'] == 'G1'}
    ceiling = len(reasons)*p['perMatch'] + p['reviewBound']*p['perReview']
    return dict(plan='p46', affected=reasons, changes=p['changes'], layers=['L2','L3','study','uses'],
                reuse=['M:G1:unchanged'], unit=p['unit'], ceiling=ceiling, blocked=[],
                rollback='prior-if-authorized-and-compatible')


def propagation():
    probe = preview()
    assert sorted(probe['affected']) == [f'FG-{i:02}' for i in (1,2,3,4,5,6,8,9)]
    assert probe['ceiling'] == 46
    # D04/D07: same amount, different contributing intervals. Values below supplied in seconds.
    def clip(left, right):
        return [(max(a,c),min(b,d)) for a,b in left for c,d in right if max(a,c)<min(b,d)]
    r1, r2 = [(0,6),(8,14)], [(4,10),(13,17)]
    both = clip(r1,r2)
    parts = [clip(both,[w]) for w in [(5,11),(8,14),(10,14)]]
    total = lambda seq: sum(b-a for a,b in seq)
    assert (total(r1)+total(r2),total(both)) == (22,5)
    assert list(map(total,parts)) == [3,3,1] and digest(parts[0]) != digest(parts[1])
    scan = read(H/'scenarios.json')['scan']
    def hits(rows, left=100, right=104):
        return [i for i,t,match in rows if match and left <= t < right]
    assert not hits(scan[:2]) and hits(scan) == ['c'] and hits(scan,104,108) == ['d']
    # Index including a negative edge, then compare incremental materialization with a full rebuild.
    edges = fixture()['edges']
    def derive(data, dirty, saved):
        values = deepcopy(saved)
        for name, initial in [('negative-A', hits(data)), ('positive-B',['independent'])]:
            if name in dirty:
                values[name] = initial
        for parent,child in edges:
            if child in dirty:
                values[child] = digest([child,values[parent]])
        return values
    names = {i for pair in edges for i in pair}
    before = derive(scan[:2],names,{})
    dirty = {'negative-A'} if hits(scan) else set()
    while True:
        expanded = dirty | {b for a,b in edges if a in dirty}
        if dirty == expanded:
            break
        dirty = expanded
    after = derive(scan,dirty,before)
    assert after == derive(scan,names,{}) and dirty == {k for k in names if before[k]!=after[k]}
    assert dirty == set('negative-A candidate-A case-A claim-A report-A training-A plan-A'.split())
    assert derive(scan,dirty-{'claim-A'},before) != after
    # Move c across the right endpoint: old predicate loses a match despite no new hit.
    moved = [[key,104 if key=='c' else tick,valid] for key,tick,valid in scan]
    assert hits(moved)==[] and hits(moved,104,108)==['c','d']
    assert derive(moved,dirty,after) == derive(moved,names,{}) == before
    assert derive(moved,set(),after) != before
    assert derive(scan[:2],dirty,after) == before
    # Real 10C fixture. Search the new predicate at former non-hits; don't use c2 to form membership.
    c = runpy.run_path(str(K/'10C.py'))
    raw = read(K/'10C.json')['rows']
    flags = {r['match']:c['judge'](c['prefix'](r)) for r in raw}
    old = {k for k,f in flags.items() if f['block']=='YES'}
    added = {k for k,f in flags.items() if f['early']=='YES'} - old
    handoff = c['handoff'](raw)
    assert c['verify_package'](c['source'], c['model'])
    wrong = deepcopy(c['model'])
    wrong['prompt']['rows'][0][1] = 'gather'
    assert not c['verify_package'](c['source'],wrong)
    conflict = deepcopy(raw)
    conflict[0]['c1']['empty'] = True
    assert c['handoff'](conflict) is None
    assert not old and added == set(handoff['members']) == {'EY-01','EY-02'}
    assert handoff['counter'] == 'EY-02' and handoff['unknown'] == ['EY-04']
    print('Preview', probe['affected'], probe['ceiling'], 'D07', parts,
          'empty 0→1, affected',len(dirty), '10C old→new', sorted(old), sorted(added))


def latency(values):
    done = sorted(x for x in values if x is not None)
    assert all(nat(x) for x in done)
    rank = lambda p: done[(p*len(done)+99)//100-1] if done else None
    return dict(p50_ms=rank(50), p95_ms=rank(95), timeout=len(values)-len(done), total=len(values))


def messages():
    """Deterministic contract examples. No transport or stored request state."""
    v = fixture()
    result = []
    for (key, op, body), (status,code,data) in zip(v['calls'], [
        (200,'OK',preview()),
        (202,'PENDING',{'job':'j46'}),
        (200,'PARTIAL',{'job':'j46','done':7,'failed':1,'cursor':'c1','reason':'LOCAL_RETRY'}),
        (202,'PENDING',{'job':'j46'}),
        (200,'PARTIAL',{'job':'j46','check':v['receipt']})]):
        req = dict(wire='study/1',key=key,op=op,study='R-FERRY',rev='V1',snapshot='Ferry-1',body=body)
        res = dict(wire='study/1',key=key,status=status,code=code,snapshot='Ferry-1',data=data)
        result.append([req,res])
    return result


def refusal(req, allowed=True, retired=False, same=True, valid=True, available=True):
    # Fixed failure vectors, in public response precedence. No permission oracle in the request.
    if not allowed:
        status, code = 403,'DENIED'
    elif retired:
        status, code = 410,'RETIRED'
    elif not valid:
        status, code = 422,'INVALID'
    elif not same:
        status, code = 409,'CONFLICT'
    elif not available:
        status, code = 503,'UNAVAILABLE'
    else:
        return None
    return dict(wire='study/1',key=req.get('key'),status=status,code=code,snapshot=None,data=None)


def wire_walk(examples):
    """Walk the fixed transcript. Check permission before exposing any prior receipt."""
    seen = {}
    cursor = 0
    consumed = set()
    def event(req, epoch=1, authorized=True, retired=False, available=True, watermark=1, prior='M1'):
        nonlocal cursor
        if authorized is not True or not nat(epoch) or epoch != 1:
            return refusal(req,allowed=False)
        if retired:
            return refusal(req,retired=True)
        # Current head is obtained from the job store, not supplied by the caller.
        if not nat(watermark) or watermark != 1 or prior != 'M1':
            return refusal(req,same=False)
        key = (req['op'],req['key'])  # one tenant, reader, purpose
        if key in seen:
            body, response = seen[key]
            return deepcopy(response) if canon(req)==body else refusal(req,same=False)
        if req['op']=='impact.resume' and req['body'].get('cursor') in consumed:
            return refusal(req,same=False)
        if cursor >= len(examples):
            return refusal(req,same=False)
        expected, result = examples[cursor]
        fields = req['body']
        if set(fields)!=set(expected['body']) or any(
                not (nat(v) if k in ('cap','watermark') else text(v)) for k,v in fields.items()):
            return refusal(req,valid=False)
        if canon(dict(req,key=expected['key']))!=canon(expected):
            return refusal(req,same=False)
        if not available:
            return refusal(req,available=False)
        if req['op']=='impact.resume':
            consumed.add(fields['cursor'])
        seen[key] = (canon(req),dict(result,key=req['key']))
        cursor += 1
        return deepcopy(seen[key][1])
    for req, res in examples:
        if req['op']=='impact.preview':
            assert event(dict(req,body=dict(req['body'],cap=True)))['status']==422
        if req['op']=='impact.run':
            assert event(dict(req,body=dict(req['body'],watermark=2)))['status']==409
        if req['op']=='impact.resume':
            assert event(req,available=False)['status']==503
        assert canon(event(req))==canon(res)
        assert canon(event(dict(reversed(list(req.items())))))==canon(res)
        assert event(dict(req,snapshot='other'))['status']==409
        if req['op']=='impact.resume':
            assert event(dict(req,key='again'))['status']==409
    assert cursor==len(seen)==5
    for req,_ in examples:
        assert event(req,retired=True)['status']==410
        assert event(req,watermark=2)['status']==409
        assert event(req,prior='M2')['status']==409
        assert event(req,watermark=True)['status']==409
        assert event(req,epoch=True,watermark=2,retired=True)['status']==403
        for answer in [event(req,authorized=False,retired=True), event(req,epoch=2)]:
            assert answer['status']==403 and answer['data'] is answer['snapshot'] is None


def protocol_checks():
    v = fixture()
    examples = messages()
    assert len(examples) == len(v['calls']) == 5
    wire_walk(examples)
    p, r, q, s, t = examples
    assert r[0]['body']['plan'] == p[1]['data']['plan'] and q[1]['data']['cursor'] == s[0]['body']['cursor']
    assert r[1]['data']['job'] == q[0]['body']['job'] == s[0]['body']['job'] == t[0]['body']['job']
    assert q[1]['data']['done'] + q[1]['data']['failed'] == len(p[1]['data']['affected'])
    assert latency(v['checks_ms']) == v['receipt']['latency']
    assert v['receipt']['cost']['net'] == len(v['checks_ms'])*v['preview']['perMatch']
    for req,res in examples:
        assert req['key'] == res['key']
        denied = refusal(req, allowed=False, retired=True, same=False, valid=False, available=False)
        assert denied['status'] == 403 and denied['snapshot'] is denied['data'] is None
    failures = [refusal(q[0],retired=True), refusal(r[0],same=False),
                refusal(dict(p[0],body=dict(p[0]['body'],cap=True)),valid=False),
                refusal(s[0],available=False)]
    assert [f['status'] for f in failures] == [410,409,422,503]
    assert all(f['snapshot'] is f['data'] is None for f in failures)
    # Independent teaching gate, no real holdout, authorization or approval.
    check = deepcopy(v['receipt'])
    trusted = deepcopy(v['receipt'])
    expiry = check['validUntil']
    limits = dict(unit='demo',cap=46,p95_ms=80,timeout=0)
    assert not admissible(check,trusted,expiry-1,limits)
    assert not admissible(dict(check,gaps=[],complete=True),trusted,expiry-1,limits)
    trusted = dict(job="test-9",study="TEST",rev="V1",snapshot="t9",prior="old",candidate="new",
                   scope="test-domain",watermark=9,grant=2,receiptSet="test-only",validUntil=expiry,
                   equal=True,complete=True,gaps=[],blocked=[],cost=dict(unit="demo",cap=46,net=46,held=0),
                   latency=latency([10,80]))
    sample = deepcopy(trusted)
    assert admissible(sample,trusted,expiry-1,limits)
    assert not admissible(sample,trusted,expiry,limits)
    for k, bad in [('grant',True), ('candidate','M9'), ('receiptSet','other'), ('scope','x'),
                   ('equal',False), ('blocked',['OLD']), ('gaps',['O0']), ('complete',False)]:
        assert not admissible(dict(sample, **{k:bad}),trusted,expiry-1,limits)
    for k, bad in [('cost',dict(sample['cost'],net=47)),('cost',dict(sample['cost'],held=1)),
                   ('cost',dict(sample['cost'],net=None)),('latency',dict(sample['latency'],p95_ms=81)),
                   ('latency',dict(sample['latency'],timeout=1)),('latency',dict(sample['latency'],total=0))]:
        assert not admissible(dict(sample, **{k:bad}),dict(trusted,**{k:bad}),expiry-1,limits)
    for field in ('cost','latency'):
        for name in trusted[field]:
            missing = deepcopy(trusted)
            del missing[field][name]
            assert not admissible(missing,missing,expiry-1,limits)
            for value in (None,False,-1):
                missing[field][name] = value
                assert not admissible(missing,missing,expiry-1,limits)
    assert not admissible(dict(sample,watermark=8),trusted,expiry-1,limits)
    print('study/1', [r['status'] for _,r in examples], 'partial handoff rejected, exact p95 allowed, expiry rejected')


def model_checks():
    v = fixture()
    src = v['o0']
    roster = set(src['roster'])
    def coverage(rows):
        ids, seen, conflicts = set(), {}, set()
        for r in rows:
            key = r.get('id')
            if key not in roster:
                continue
            if seen.setdefault(key,canon(r)) != canon(r):
                conflicts.add(key)
            if (r.get('kind') in ('explain','insufficient')
                    and all(text(r.get(k)) for k in ('note','question','need'))
                    and type(r.get('deepen')) is bool and r.get('pro') and r.get('con')
                    and set(r['pro']+r['con']) <= set(src['refs'][key])):
                ids.add(key)
        ids -= conflicts
        return len(ids & roster),len(roster),sorted(roster-ids)
    first, last = src['first'], src['supplement']
    assert coverage(first + first) == (2,3,['26-C'])
    assert coverage(first + [last]) == (3,3,[])
    assert coverage(first + [dict(last,con=['p2'])]) == (2,3,['26-C'])
    assert coverage(first + [dict(last,kind='abstain')]) == (2,3,['26-C'])
    assert coverage(first + [last,dict(last,kind='abstain')]) == (2,3,['26-C'])
    assert coverage(first + [dict(last,id='unknown')]) == (2,3,['26-C'])
    batches = [list(range(i,i+10)) for i in range(40,100,10)]
    assert (len(batches)*1500,len(batches)*300) == (9000,1800)
    assert len(set(range(40)) | {i for part in batches[:-1] for i in part}) == 90
    data = v['semantic']
    def valid(p,r):
        ids = {row[0] for row in p['items'] if nat(row[2]) and row[2] <= p['cut_ms']}
        return (canon(p) == canon(data['packet']) and len(ids)==len(p['items'])
                and set(r)==set(data['reply']) and r['status']=='hypothesis'
                and all(r[k]==p[k] for k in ('task','manifest'))
                and all(text(r[k]) for k in ('idea','alternative','need'))
                and r['steps'] and set(r['support'])=={'r1','r2'}
                and set(r['challenge'])=={'r3','r4'} and set(r['support']+r['challenge']) <= ids)
    p, r = data['packet'],data['reply']
    assert valid(p,r) and not valid(dict(p,outcome=True),r)
    assert not valid(p,dict(r,challenge=[])) and not valid(p,dict(r,support=['other']))
    assert not valid(p,dict(r,status='verified'))
    q = v['quality']
    positive, negative, rare, due = [set(q[k]) for k in ('positive','negative','rare','due')]
    def score(name):
        yes, abstain, kept = [set(q[name][k]) for k in ('confirmed','abstain','retained')]
        assert not yes & abstain and kept <= yes & due and yes | abstain <= positive | negative
        return [Fraction(len(positive & yes),len(positive)),Fraction(len(negative & yes),len(yes)),
                Fraction(len(rare & yes),len(rare)),Fraction(len(kept),len(due)), len(positive-yes),
                len(abstain),len(yes & set(q['critical']))]
    old, new = score('old'), score('new')
    assert old == [Fraction(6,10),Fraction(1,7),1,Fraction(6,8),4,1,0]
    assert new == [Fraction(9,10),Fraction(2,11),Fraction(1,2),Fraction(6,8),1,1,1]
    assert new[0] > old[0] and new[1] > old[1] and new[2] < old[2] and new[-1] > old[-1]
    print('O0',coverage(first), '→',coverage(first+[last]),'D11 90/100',
          'recall,false,rare,delivered,miss,abstain,critical',*[list(map(str,l)) for l in (old,new)])


def release_inputs():
    """Cross-check denominators independently from 10E. E owns proof validation and activation."""
    e = read(K/'10E.json')
    def roots(group):
        groups = e['sealedSets'][group]
        rows = {f'{g}-{n}':e['inputs'][kind] for g in groups
                for n,kind in enumerate(e['frames'][g][1:],1)}
        return len(rows), {k for k,row in rows.items() if row[e['prefixFields'].index('start')] is not None}
    def catalogue(value, expected, snapshot):
        bind, items = value['binding'], value['items']
        if snapshot=='Early-3' and (bind.get('job')!='J9' or bind.get('watermark')!=3):
            return False
        return (bind['snapshot']==snapshot and len(items)==len(expected)
                and {x[0] for x in items}==expected and len({x[3] for x in items})==len(expected))
    def metrics(raw,n):
        if set(raw) != {'elapsed','each','fixed','retry'}:
            return None
        if not all(nat(raw[k]) for k in ('each','fixed','retry')):
            return None
        if type(raw['elapsed']) is not list or not all(
                type(part) is list and len(part)==2 and all(nat(x) for x in part) and 0<part[1]<=n
                for part in raw['elapsed']):
            return None
        if sum(count for _,count in raw['elapsed'])!=n:
            return None
        values = [ms for ms,count in raw['elapsed'] for _ in range(count)]
        return (raw['fixed']+n*raw['each']+raw['retry'], latency(values))
    n_v, v = roots('holdout')
    n_m, m = roots('monitor')
    assert (n_v,len(v),n_m,len(m))==(36,30,12,10) and not v & m
    assert catalogue(e['o0'],v,'Early-2') and catalogue(e['restoreO0'],m,'Early-3')
    assert not catalogue(e['o0'],m,'Early-3')
    for i in range(len(m)):
        broken = deepcopy(e['restoreO0'])
        broken['items'].pop(i)
        assert not catalogue(broken,m,'Early-3')
        broken['items'].append(e['o0']['items'][i])
        assert not catalogue(broken,m,'Early-3')
    for profile, n, net, p95 in [('shadow',n_v,240,240),('alarm',n_m,92,251),('restore',n_m,104,160)]:
        raw = e['performance'][profile]
        fee, t = metrics(raw,n)
        assert fee == net and t['p95_ms']==p95
        assert metrics(dict(raw,elapsed=raw['elapsed'][:-1]),n) is None
        assert metrics(dict(raw,retry=None),n) is None
        assert metrics(dict(raw,elapsed=[[False,n]]),n) is None
    print('O0 required roots',len(v),'of',n_v,'windows and',len(m),'of',n_m,'windows; J9 missing/crossed receipts rejected')


def accounts():
    v = fixture()['accounts']
    meter = read(H/'scenarios.json')['meter']
    def bill(route):
        return meter['local'] + sum(q*r for row in meter[route] for q,r in zip(row,meter['rates']))
    assert (bill('standard'),meter['cap'],bill('lean')) == (550,400,260)
    u, r = v['usage'], v['tariff']
    plain = u['total'] - u['cacheRead'] - u['cacheWrite']
    assert plain >= 0 and u['includedReasoning'] <= u['output']
    charge = (plain*r['input'] + u['cacheRead']*r['read'] + u['cacheWrite']*r['write']
              + u['output']*r['output'] + u['add'])
    assert charge == 332
    def per(cost, count):
        return None if cost is None or not count else Fraction(cost,count)
    stats = latency(v['latency_ms'])
    assert stats == {'p50_ms':50,'p95_ms':100,'timeout':1,'total':7}
    assert latency([None])['p95_ms'] is None and per(550,0) is None and per(None,5) is None
    assert per(550000,len(set(v['eligible']))) == Fraction(550000,7)
    assert per(550,len(set(v['qualified']))) == 110
    cap, opening, held = 100,70,25
    room = lambda: cap - opening - held
    assert room()==5 < 6
    held += 5
    assert room()==0
    def can_retry(status, attempts, current, need):
        return status=='not_accepted' and attempts < 2 and current and room()>=need
    assert not can_retry('unknown',1,True,5) and held==30
    held -= 5  # Original receipt confirms not accepted.
    assert not can_retry('unknown',1,True,5)
    assert not can_retry('not_accepted',1,False,5)
    assert can_retry('not_accepted',1,True,5)
    held += 5
    assert not can_retry('not_accepted',2,True,0)
    # Single billing domain and source. Settle attempt 2 even on late completion.
    entries = {}
    def post(entry, relation):
        nonlocal opening, held
        if entry in entries:
            return 'duplicate' if relation == entries[entry] else 'conflict'
        event, target, amount = relation
        if event=='settle' and target == 'attempt2' and held==30:
            opening, held = opening+amount, held-5
        elif event=='refund' and target in entries and entries[target][0]=='settle':
            balance = entries[target][2]-sum(x[2] for x in entries.values() if x[:2]==('refund',target))
            if amount > balance:
                return 'conflict'
            opening -= amount
        else:
            return 'conflict'
        entries[entry]=relation
        return 'posted'
    assert post('z1',('settle','attempt2',4))=='posted' and room()==1
    assert post('z1',('settle','attempt2',4))=='duplicate'
    assert post('z1',('settle','attempt2',5))=='conflict'
    assert post('z2',('refund','z1',2))=='posted' and room()==3
    assert post('z2',('refund','z1',2))=='duplicate'
    assert post('z3',('refund','z1',3))=='conflict' and room()==3
    print('Cost arithmetic 550 / 260, exclusive charge',charge, 'nearest rank',stats,
          'ledger (net,held,remaining)',opening,held,room())


def revoke():
    """Finite permission walk. Each listed sink depends on source f. B never reads it."""
    channels = 'old-link export cache index report training plan model queue write rollback'.split()
    allowed = {'a':1,'f':1}
    initial = {'a':1,'f':1}
    def gate(channel, token, visible, stale=False, scope="AF"):
        if set(token) != ({"a"} if scope=="B" else {"a","f"}):
            return "DENIED"
        if channel not in channels or not token or not visible or not token.keys() <= visible.keys():
            return 'DENIED'
        if token != {k:visible[k] for k in token}:
            return 'DENIED'
        return 'CONFLICT' if stale else 'OK'
    assert all(gate(k,initial,allowed)=='OK' for k in channels)
    del allowed['f']
    assert all(gate(k,initial,allowed,True)=='DENIED' for k in channels)
    assert gate('report',{'a':1},allowed)=='DENIED'
    assert gate('report',{'a':1},allowed,scope='B')=='OK'
    allowed['f']=2
    assert all(gate(k,initial,allowed)=='DENIED' for k in channels)
    assert gate('write',dict(allowed),allowed,True)=='CONFLICT'
    assert gate('report',dict(allowed),allowed)=='OK'
    print('Permission walk',len(channels),'old handles denied after fresh grant, independent B remains')


if __name__ == '__main__':
    ferry_checks()
    registration_checks()
    target_checks()
    blind_order()
    result_registry_checks()
    order_checks()
    propagation()
    model_checks()
    release_inputs()
    accounts()
    protocol_checks()
    revoke()
