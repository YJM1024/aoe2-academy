"""009 r1 · authorized synthetic index, query and freeze examples. In-memory, fixed teaching grammar."""
from pathlib import Path
from copy import deepcopy
import json
import runpy

K = Path(__file__).resolve().parent
A = runpy.run_path(str(K / '10A.py'))
data, sha, read = (A[k] for k in ('data', 'sha', 'read'))
scope = dict(source='ladder', map='渡口', view='p1', unit='match')
first = dict(wire='study/1', key='aq1', op='search', study='R-FERRY', rev='V1', snapshot=None,
             body=dict(scope, take=4, cursor=None))
_revision = object()  # Private handoff on a pending copy. Never an accepted key.


def issue(change='base'):
    role = A['authority'](change)
    snap = 'Ferry-1' if change in A['MIRROR'] else 'Ferry-1-' + change
    return dict(change=change, role=role, snapshot=snap, watermark=1, active=True, send=True)


def read_role(ctx):
    """The only permission used to read this index or qualify its members."""
    if type(ctx) is not dict or type(ctx.get('change')) is not str:
        return None
    role = ctx.get('role')
    if not A['valid_grant'](role,A['EPOCH'].get(ctx['change'],1),{'observed-prefix'}):
        return None
    return dict(role,scope=['observed-prefix'])


def receipt_revision(meta,operation):
    index = A['source_digest'](meta['intake'])
    return sha([index,meta['source_revision']]) if operation=='freeze' else index


def lookup(change, operation):
    if operation=='search':
        return A['roster'](change,directory_only=True)
    return A['roster'](change)


# A supplies the fixed V1 method and directory registration independently of the active record.
# A notice identifies a current projection. It never grants access to that projection.
conditions = deepcopy(scope)
prior_editions = {
    'F1':'1cf0c81ad27e14e32ae86f175513b5412ed42364de812289617ca2eceae3fda7',
    'F1-withdraw':'14eb8763de355cc8601f64c57c1d266e11989862aa3c49ad0ed5dacd0d1ebbf8',
}
_attempt = object()


def token(x):
    return type(x) is str and bool(x.strip())


def locate(msg,ctx):
    """Resolve even a null/null first page to the issuer's actual, authorized object."""
    if (type(ctx) is not dict or set(ctx)!={'change','role','snapshot','watermark','active','send'}
            or not token(ctx['change']) or ctx['change'] not in A['CHANGES']
            or not token(ctx['snapshot']) or ctx['send'] is not True or type(ctx['active']) is not bool
            or type(ctx['watermark']) is not int or ctx['watermark']<1):
        return None
    op,body=msg.get('op'),msg.get('body')
    first_page=(op=='search' and 'snapshot' in msg and msg['snapshot'] is None
                and type(body) is dict and 'cursor' in body and body['cursor'] is None)
    if (op not in ('search','freeze') or msg.get('study')!='R-FERRY' or not token(msg.get('rev'))
            or not first_page and msg.get('snapshot')!=ctx['snapshot']):
        return None
    domain='search' if op=='search' else 'prefix'
    change=ctx['change']
    expected=issue(change)
    role=read_role(ctx)
    if (role is None or role!=read_role(expected) or ctx['snapshot']!=expected['snapshot']
            or not A['upstream_ok'](change,domain)):
        return None
    # V1 is tied to watermark 1. A later watermark is a business conflict, not loss of object rights.
    selection_scope=[role,'R-FERRY','V1',ctx['snapshot'],1,deepcopy(conditions)]
    return change,selection_scope


def open_attempt(msg,ctx,log):
    pinned=locate(msg,ctx)
    if pinned is None or type(log) is not dict:
        raise ValueError('DENIED')
    _,selection_scope=pinned
    role,_,_,snapshot,_,_=selection_scope
    key=msg.get('key')
    stamp=(role['tenant'],role['subject'],role['purpose'],msg['op'],key) if token(key) else None
    binding=(role['epoch'],snapshot,sha(selection_scope))
    # Keep the live ledger and one immutable expectation. Never restore a copy of the whole ledger.
    prior=log.get(stamp) if stamp is not None else None
    return dict(msg=msg,target=pinned,stamp=stamp,binding=binding,log=log,prior=prior)


def research_state(attempt,ctx):
    """The same comparison at entry, after tabulation and directly before a conditional receipt."""
    msg=attempt['msg']
    if locate(msg,ctx)!=attempt['target']:
        return 'DENIED'
    log,stamp,prior=attempt['log'],attempt['stamp'],attempt['prior']
    current=None
    if stamp is not None and stamp in log:
        current=log[stamp]
        if (type(current) is not tuple or len(current)!=6 or type(current[0]) is not int
                or current[:3]!=attempt['binding'] or not all(token(x) for x in current[3:])
                or current[5]!=sha([stamp,*current[:5]])):
            return 'DENIED'
    elif prior is not None:
        return 'DENIED'
    if ctx['active'] is not True:
        return 'RETIRED'
    if msg['rev']!='V1' or ctx['watermark']!=1 or current!=prior or scope!=conditions:
        return 'CONFLICT'
    # Directory readers only use the registered selection conditions. Do not fetch q1 here.
    if not A['protocol_ok'](directory_only=msg['op']=='search'):
        return 'CONFLICT'
    return None


def require_current(attempt,ctx):
    failure=research_state(attempt,ctx)
    if failure:
        raise ValueError(failure)


def prefix_notice(change,keys):
    """Issuer's conditional confirmation. Only used by freeze, never a third transfer of q1."""
    parameters=[]
    for key in keys:
        source=key[3]
        variant=A['variant'](change,source)
        given={k:variant[k] for k in ('receipt_ms','free_ms','survey') if k in variant}
        for k,value in given.items():
            if not (type(value) is bool if k=='survey' else type(value) is int and value>=0):
                raise ValueError('CONFLICT')
        parameters.append([key,dict(given,survey=given.get('survey',True))])
    fact='F1-withdraw' if change=='withdraw' else 'F1'
    edition=prior_editions.get(fact) if type(prior_editions) is dict else None
    if type(edition) is not str or len(edition)!=64 or any(c not in '0123456789abcdef' for c in edition):
        raise ValueError('UNAVAILABLE')
    if edition!=sha(A['registered_prior'](fact)):
        raise ValueError('RETIRED')
    binding=data['route_binding']
    return sha([fact,edition,[binding[k] for k in ('task_root','members','route')],parameters])


def qualify_once(change,notice):
    """Collect only the commitment produced by the actual authorized qualification."""
    receipts=[]
    channel=A['qualification_receipt']
    token=channel.set(receipts)
    try:
        book=A['qualify'](change)
    finally:
        channel.reset(token)
    if not receipts:
        raise ValueError('UNAVAILABLE')
    if receipts!=[sha([book['freeze'],notice])]:
        raise ValueError('RETIRED')
    return book


def response(req,ctx,log):
    """Stage a single pure read, then confirm the original study and only its own receipt."""
    msg=deepcopy(req) if type(req) is dict else {}
    key=msg.get('key')
    def reject(code):
        return dict(wire='study/1',key=key if token(key) else None,
                    status={'DENIED':403,'INVALID':422,'CONFLICT':409,'RETIRED':410,'UNAVAILABLE':503}[code],
                    code=code,snapshot=None,data=None)
    try:
        attempt=open_attempt(msg,ctx,log)
    except ValueError:
        return reject('DENIED')
    change,_=attempt['target']
    pending={_attempt:attempt}
    op=msg['op']
    try:
        require_current(attempt,ctx)
        answer=_response(msg,ctx,pending)
        require_current(attempt,ctx)
        if answer['status']==200:
            revision,keys,notice=pending[_revision]
            current=receipt_revision(lookup(change,op),op)
            require_current(attempt,ctx)
            if current!=revision:
                # A replacement needs its own qualification. A contradiction is not a valid replacement.
                if op=='freeze':
                    A['qualify'](change)
                answer=reject('RETIRED')
            elif op=='freeze' and prefix_notice(change,keys)!=notice:
                answer=reject('RETIRED')
    except ValueError as error:
        # Source format failures are not caller format errors.
        code=str(error)
        answer=reject(code if code in ('DENIED','RETIRED','UNAVAILABLE') else 'CONFLICT')
    except (KeyError,TypeError):
        answer=reject('CONFLICT')
    # Also check rejected responses. A concurrent withdrawal takes precedence over diagnostics.
    failure=research_state(attempt,ctx)
    if answer['status']==403 or failure=='DENIED':
        return reject('DENIED')
    if failure:
        return reject(failure)
    if answer['status']==200 and attempt['prior'] is None:
        stamp=attempt['stamp']
        log[stamp]=pending[stamp]
    return answer


def _response(req,ctx,log):
    """Stage the answer. No key is accepted until the outer conditional handoff."""
    attempt=log[_attempt]
    change,selection_scope=attempt['target']
    stamp,binding=attempt['stamp'],attempt['binding']
    msg=req
    key,op,body=msg.get('key'),msg['op'],msg.get('body')
    replay=attempt['prior'] is not None
    if replay:
        prior,saved=attempt['prior'][3:5]
    status = dict(OK=200, PARTIAL=200, DENIED=403, RETIRED=410, CONFLICT=409, INVALID=422)
    def reply(code, data=None):
        return dict(wire='study/1', key=key if token(key) else None, status=status[code], code=code,
                    snapshot=binding[1] if data is not None else None, data=data)
    if set(msg) != set(first) or any(not token(v) for k,v in msg.items() if k not in ('snapshot','body')):
        return reply('INVALID')
    if (msg['wire'] != 'study/1' or op not in ('search', 'freeze') or type(body) is not dict
            or msg['snapshot'] is not None and not token(msg['snapshot'])):
        return reply('INVALID')
    try:
        request_digest=sha(msg)
    except (TypeError,ValueError):
        return reply('INVALID')
    if replay and prior != request_digest:
        return reply('CONFLICT')
    meta = lookup(change,op)
    require_current(attempt,ctx)
    keys,notice=None,None
    revision = A['source_digest'](meta['intake'])
    games = [dict(match=x['match'], copies=len(x['items']), build=x['build']) for x in meta['intake']]
    selected = sha([selection_scope, meta['intake']])
    if op == 'search':
        if (set(body) != set(first['body']) or any(body[k] != v for k,v in scope.items())
                or type(body['take']) is not int or not 1 <= body['take'] <= 50):
            return reply('INVALID')
        cursor, take = body['cursor'], body['take']
        def after(game):
            return sha([selection_scope, selected, take, game['match']])
        offset = 0
        if cursor is not None:
            if not token(cursor) or msg['snapshot'] is None:
                return reply('INVALID')
            valid = {after(games[j-1]): j for j in range(take,len(games),take)}
            if cursor not in valid:
                return reply('RETIRED' if replay else 'CONFLICT')
            offset = valid[cursor]
        page = games[offset:offset+take]
        following = after(page[-1]) if offset + take < len(games) else None
        result = reply('OK', dict(total=len(games), matches=page, next=following, selection=selected))
    else:
        if (msg['snapshot'] is None or set(body) != {'selection','purpose'}
                or body['purpose'] != 'discovery' or not token(body['selection'])):
            return reply('INVALID')
        if body['selection'] != selected and not replay:
            return reply('CONFLICT')
        # Eligibility-only route. Even the choice and outcome sources may be unavailable.
        keys=meta['expected']
        notice=prefix_notice(change,keys)
        require_current(attempt,ctx)
        book = qualify_once(change,notice)
        require_current(attempt,ctx)
        if (not A['protocol_ok'](book) or book['snapshot']!=binding[1] or book['purpose']!=body['purpose']
                or sha({k:v for k,v in book.items() if k!='freeze'})!=book['freeze']):
            return reply('CONFLICT')
        if (A['source_digest'](book['intake']) != revision
                or book['source_revision'] != meta['source_revision']):
            return reply('RETIRED')  # The replacement passed its own complete prefix checks.
        if body['selection'] != selected:
            return reply('RETIRED')
        extra = [[i['match'], source+' / '+reason] for i in book['intake']
                 for source,reason in i.get('unselected',[])]
        result = reply('PARTIAL' if any(i['status'] in ('GOAL_UNKNOWN','PENDING') for i in book['intake'])
                       or any(v[1].endswith('PREFIX_GAP') for v in extra)
                       else 'OK', dict(n20=book['snapshot'], purpose=book['purpose'], freeze=book['freeze'],
                                       fingerprint=book['fingerprint'], matches=book['matches'],
                                       opportunities=book['opportunities'],
                                       review=[[i['match'],i['status']] for i in book['intake']
                                               if i['status'] != 'IN'] + extra))
    require_current(attempt,ctx)
    log[_revision] = receipt_revision(meta,op),keys,notice
    if replay:
        return result if sha(result) == saved else reply('RETIRED')
    receipt = (*binding,request_digest,sha(result))
    log[stamp] = (*receipt,sha([stamp,*receipt]))
    return result


def seat_exercise():
    roster = read(A['H'] / 'scenarios.json')['roster']
    def parse(utterance, language, active, aliases, civs=('B',)):
        name = utterance.removeprefix('蓝队的').removesuffix('在高分段用B')
        if utterance != '蓝队的' + name + '在高分段用B' or tuple(civs) != ('B',):
            return 'CONFLICT'
        candidates = {(id_, team) for word, lang, id_, team in aliases
                      if (word, lang, active) == (name, language, data['alias_scope'])}
        if not candidates:
            return 'UNKNOWN'
        if len(candidates) > 1:
            return sorted(candidates)
        return ('E','R','blue',next(iter(candidates))[0],'B','high')
    def query(rows, expr):
        return [r[3] for r in rows if tuple(r[:3] + r[4:7]) == expr]
    aliases = data['aliases']
    scope_ = data['alias_scope']
    direct = ('E','R','blue','U','B','high')
    for word, lang, _, _ in aliases:
        typed = parse('蓝队的' + word + '在高分段用B', lang, scope_, aliases)
        assert typed == direct and query(roster, typed) == [2,3]
    text = '蓝队的羽在高分段用B'
    assert parse(text,'zh',scope_,aliases + [['羽','zh','U2','team02']]) == [('U','team01'),('U2','team02')]
    assert parse(text,'zh',scope_,aliases,('A','B')) == 'CONFLICT'
    for ctx in (['E','2024','G1','player'], ['E','2025','G2','player']):
        assert parse(text,'zh',ctx,aliases) == 'UNKNOWN'
    assert parse(text,'en',scope_,aliases) == 'UNKNOWN'
    assert query(roster,('E','R','blue','U','A','mid')) == []
    unknown = deepcopy(roster)
    unknown[2][6] = None
    assert query(unknown, direct) == [3]
    other = deepcopy(roster)
    other[1][2] = 'red'
    assert query(other, direct) == [2,3]
    assert query([['ladder','R',*roster[2][2:]],['custom','R',*roster[2][2:]]], direct) == []
    print('A1 names=3 same seat=R2,R3 unknown rank=R3 ambiguity=U,U2 wrong source=0')


def groups(pool, links, target, exposed, salt, previous=None):
    # Components are merged transitively before selecting controls or allocating holdout.
    components = [{i} for i in pool]
    for left,right in links:
        united = set().union(*(x for x in components if {left,right} & x))
        components = [x for x in components if not united & x] + [united]
    result = {}
    for component in components:
        old = {previous[k] for k in component} if previous else set()
        if target in component:
            label = 'target'
        elif len(old) > 1 or component.intersection(exposed):
            label = 'quarantine'
        elif old:
            label = next(iter(old))
        else:
            index = int(sha([salt, sorted(component)])[0:8],16) % 4
            label = ['discovery','calibration','validation','holdout'][index]
        result.update({k:label for k in component})
    return result


def group_exercise():
    x = data['group_test']
    args = (x['target'], x['exposure'], x['salt'])
    links = x['series'] + x['reused']
    before = groups(x['pool'], links, *args)
    assert before == groups(x['pool'][::-1],links[::-1],*args)
    assert {k for k,v in before.items() if v == 'target'} == {'1','2','3'}
    assert {k for k,v in before.items() if v == 'quarantine'} == {'7','8'}
    a, b = (next(k for k,v in before.items() if v == label) for label in ('discovery','holdout'))
    after = groups(x['pool'], links+[[a,b]], *args, before)
    assert {k for k in before if before[k] != after[k]} == {a,b}
    assert after[a] == after[b] == 'quarantine'
    print('A2',sorted(before.items()), 'later cross-purpose merge quarantined', a,b)


def wire_exercise():
    ledger = {}
    stream = []
    def do(q,ctx):
        result = response(q,ctx,ledger)
        if result['status'] != 200:
            assert result['snapshot'] is result['data'] is None
        return result
    def pages(c):
        ctx, lengths, unique = issue(c), [], []
        req = dict(first,key=c+'1')
        while True:
            answer = do(req,ctx)
            if c == 'base':
                stream.append([req,answer])
            entries = answer['data']
            lengths.append(len(entries['matches']))
            unique += [x['match'] for x in entries['matches']]
            if entries['next'] is None:
                break
            req = dict(req,key=c+str(len(lengths)+1),snapshot=ctx['snapshot'],
                       body=dict(req['body'],cursor=entries['next']))
        assert len(unique) == len(set(unique)) == entries['total']
        assert unique == [x['match'] for x in A['roster'](c)['intake']]
        return lengths
    assert pages('base') == [4,4,1] and pages('omit5') == [4,4]
    base, gone, latest = issue(), issue('omit5'), issue('recover')
    for missing in (None, {}, dict(base,role=None), dict(base,active=False,send=False)):
        assert do(first, missing)['code'] == 'DENIED'
    q1, answer = stream[0]
    q2 = stream[1][0]
    freeze = dict(first,key='af',op='freeze',snapshot=base['snapshot'],
                  body=dict(selection=answer['data']['selection'],purpose='discovery'))
    ack = do(freeze,base)
    stream.append([freeze,ack])
    assert ack['code'] == 'PARTIAL' and len(ack['data']['opportunities']) == 7
    for ctx in (gone,dict(gone,snapshot='Ferry-1'),dict(gone,snapshot='Ferry-1',active=False)):
        for asking in (q2,freeze):
            for rev in ('V1','V2'):
                assert do(dict(asking,rev=rev),ctx)['code']=='DENIED'
    assert do(dict(q2,rev='V2'),base)['code']=='CONFLICT'
    for req in (freeze,q2):
        for bad in (None, '', '  ', 'unknown', 0):
            for active in (True,False):
                assert do(dict(req,snapshot=bad,rev=''),dict(base,active=active))['code']=='DENIED'
        assert do(dict(req,rev=''),gone)['code']=='DENIED'
        assert do({k:v for k,v in req.items() if k!='snapshot'},base)['code']=='DENIED'
    assert do(dict(freeze,snapshot=None),dict(base,active=False))['code']=='DENIED'
    assert do(dict(freeze,snapshot=''),base)['code']=='DENIED'
    assert do(dict(q1,op='unregistered'),base)['code']=='DENIED'
    for role in (dict(base['role'],scope=base['role']['scope']+[extra])
                 for extra in ('unregistered','observed-prefix')):
        assert do(freeze,dict(base,role=role))['code']=='DENIED'
    for altered in (dict(base,active=0),dict(base,watermark=True),dict(base,change='unregistered')):
        assert do(freeze,altered)['code']=='DENIED'
    assert do(dict(freeze,rev=[]),base)['code']=='DENIED'
    length = len(ledger)
    assert do(freeze,base) == ack and len(ledger) == length
    assert do(dict(freeze, body=dict(freeze['body'],selection='drift')), base)['code'] == 'CONFLICT'
    assert do(dict(freeze,key='af2',snapshot=gone['snapshot']), gone)['code'] == 'CONFLICT'
    assert do(q2,gone)['code'] == do(q1,latest)['code'] == 'DENIED'
    assert do(q2,dict(base,send=False))['code'] == 'DENIED'
    assert do(dict(q2,rev='stale'),dict(base,role=A['wire']['sessions']['s2']))['code'] == 'DENIED'
    assert do(q1,dict(base,active=False))['code'] == 'RETIRED'
    assert do(dict(first,key='bad',body=dict(first['body'],take=True)),base)['code'] == 'INVALID'
    assert do(dict(q2,key='bad',body=dict(q2['body'],take=3)),base)['code'] == 'CONFLICT'
    assert do(dict(q1,key='fresh'),latest)['data']['total'] == 9
    assert do(dict(freeze,key='race'),dict(base,send=False))['code'] == 'DENIED'
    assert len(ledger) == length+1
    fixture = read(K / '10A-wire.json')
    assert sha(stream) == sha(fixture['base'])
    assert sha([q2,do(q2,gone)]) == sha(fixture['omit5'])
    print('A3 pages=4/4/1 → 4/4, replay, drift, revocation, invalid cursor, rejected commit, restore')
    return stream


if __name__ == '__main__':
    seat_exercise()
    group_exercise()
    for packet in wire_exercise():
        print(json.dumps(packet,ensure_ascii=False,separators=(',',':')))
