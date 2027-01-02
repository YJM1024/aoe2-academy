"""009 r1 · 10A. Offline teaching arithmetic only. No network, no state or files written.
runpy.run_path(path)['build'](change) returns a trusted study-service exercise, never a client payload.
"""
import csv
import hashlib
import json
import re
import runpy
from copy import deepcopy
from contextvars import ContextVar
from pathlib import Path

K = Path(__file__).resolve().parent
H = K.parents[2] / 'outputs/design-pilot/kpx-01/10/0001/out'
N = K.parent / '09-ai-review'


def read(file):
    def unique(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError('INVALID')
        return fields
    return json.loads(file.read_text(encoding='utf-8'), object_pairs_hook=unique)


def raw(name, field=None, accepted=None):
    if name=='intake.csv' or name.startswith('10A-'):
        require_protocol(directory_only=name=='intake.csv')
    target = (K if name.startswith('10A-') else H) / name
    with target.open(encoding='utf-8', newline='') as file:
        rows = csv.DictReader(file)
        if name=='intake.csv':
            need(rows.fieldnames == INTAKE_FIELDS)
        if name=='signals.csv':
            need(rows.fieldnames == KEY + sum(COLUMNS.values(),[]), 'ORIGIN_SCHEMA')
        if name.startswith('10A-'):
            need(rows.fieldnames == KEY + COLUMNS[name[4:-4]], 'WRONG_PROJECTION')
        return [x for x in rows if field is None or x[field] in accepted]


def sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def need(ok, reason='CONFLICT'):
    if not ok:
        raise ValueError(reason)


# Fixed contract of this method, independent of the supplied N19 even at initial load.
V1_PROTOCOL_SHA256 = '6e8bd77252965bddd0418d72a53cfac368c8fdafd8e0f1ddb36335005f79191c'
V1_DIRECTORY = dict(study='R-FERRY',rev='V1',id='N19/R-FERRY/V1',source='ladder',map='渡口',
                    view='p1',build='G1',unit='independent decision')
data = read(K / '10A-data.json')
protocol = data.get('protocol')


def protocol_ok(bundle=None, *, directory_only=False):
    """Check the live registration, the reference in use and, when present, the N20 binding."""
    if type(directory_only) is not bool or directory_only and bundle is not None:
        return False
    try:
        live=data.get('protocol')
        for record in ((live,) if live is protocol else (live,protocol)):
            if type(record) is not dict:
                return False
            if directory_only:
                if any(record.get(k)!=v for k,v in V1_DIRECTORY.items()):
                    return False
            elif type(record.get('stratum')) is not list or sha(record)!=V1_PROTOCOL_SHA256:
                return False
        if bundle is None:
            return True
        fields=dict(study='R-FERRY',rev='V1',purpose='discovery',watermark=1,protocol=V1_PROTOCOL_SHA256)
        return type(bundle) is dict and all(type(bundle.get(k)) is type(v) and bundle[k]==v for k,v in fields.items())
    except (TypeError,ValueError):
        return False


class RegistrationConflict(ValueError):
    """A conflicting study is not a replacement edition of one of its observations."""


def require_protocol(bundle=None, *, directory_only=False):
    if not protocol_ok(bundle,directory_only=directory_only):
        raise RegistrationConflict('PREFIX_DRIFT')


wire = {k:v for k,v in read(N / 'outbound.json').items() if k in ('sessions','request','response')}
transfer = runpy.run_path(str(N / 'transfer.py'))['transfer']
KEY = ['match', 'actor', 'slot', 'source', 'window']
INTAKE_FIELDS = 'item source_key bytes_tag context view build goal ready_offset_s travel_s'.split()
MIRROR = {'base', 'whatif'}
CHANGES = set(data['variants']) | {'base', 'withdraw', 'gap', 'unscanned', 'extra', 'omit5', 'recover'}
EPOCH = {'withdraw': 5, 'recover': 7, 'omit5': 8, 'extra': 9}
GOAL_CASES = {'goal'+x+y for x in 'YNU' for y in 'YNU'} | {'fGap'}
COLUMNS = {'prefix':['receipt','free','deadline','travel','path'],
           'action':['orders','order_covered','route','start'], 'result':['arrival']}
phase = ContextVar('ferry_read_phase',default=None)
qualification_receipt = ContextVar('ferry_qualification_receipt',default=None)


def variant(change,source):
    if change == 'fGap' and source == 'f':
        return {'order_covered':'gap'}
    return data['variants'].get(change, {}).get(source, {})


def signals(stage,expected):
    """Only the appropriate provider projection can be opened. No direct original table access."""
    need(phase.get() == stage and stage in COLUMNS,'BLIND_ORDER')
    require_protocol()
    keys = {tuple(x) for x in expected if x[0] != 'FG-01'}
    if not keys:
        return {}
    selected = {}
    for item in raw('10A-'+stage+'.csv', 'source', {x[3] for x in keys}):
        need(set(item) == set(KEY+COLUMNS[stage]) and None not in item.values(),'WRONG_PROJECTION')
        key = (item['match'], item['actor'], int(item['slot']), item['source'], int(item['window']))
        need(key in keys and key not in selected and str(key[2])==item['slot'] and str(key[4])==item['window'])
        selected[key] = {k:item[k] for k in COLUMNS[stage]}
    need(set(selected) == keys)
    return selected


def goal_input(key, item, change):
    """Keep the source identity before an unknown/late binding can hide any of its values."""
    source = key[3]
    table = data.get('window_goals')
    need(table is None or type(table) is dict, 'GOAL_BINDING')
    absent = 'omitted' if 'window_goals' not in data else 'null' if table is None else None
    table = {} if table is None else table
    ref = table.get(source)
    need(ref is None or type(ref) is dict, 'GOAL_BINDING')
    names = ['key','item','formed_ms','deadline_ms'] + (['goal'] if source=='c' else [])
    # An absent source, a null entry, a missing field and a present null field are distinct.
    # Never include another window or another view, even as input to a hash.
    raw = {} if source not in table else {source: None if ref is None else
                                          {k:deepcopy(ref[k]) for k in names if k in ref}}
    anchor = {} if source=='c' else {k:item[k] for k in ('item','goal') if k in item}
    version = sha([key,raw if absent is None else absent,anchor])
    if not raw.get(source):
        veto = source!='c' and item.get('goal')=='no'
        return dict(key=key,goal='no' if veto else 'unknown',formed_ms=None,item=None,deadline_ms=None,
                    goal_revision=version)
    ref = raw[source]
    expected = 'V02-c' if source == 'c' else item['item']
    need(sha(key)==sha(ref.get('key')) and ref.get('item') == expected,'GOAL_BINDING')
    name = (ref if source == 'c' else item).get('goal')
    if change in GOAL_CASES and change.startswith('goal') and source in ('b','c'):
        name = {'Y':'yes','N':'no','U':'unknown'}[change[4 if source == 'b' else 5]]
    if name in (None, ''):
        name='unknown'
    need(name in ('yes','no','unknown'), 'INVALID')
    formed = ref.get('formed_ms')
    need(formed is None or type(formed) is int and formed>=0, 'INVALID')
    if name != 'yes':
        formed = None
    if formed is None and name == 'yes':
        name='unknown'
    return dict(ref,goal=name,formed_ms=formed,deadline_ms=ref.get('deadline_ms'),goal_revision=version)


def authority(change):
    """The local issuer's record is independent of the original provider template."""
    issued = data.get('issued_grants')
    if type(issued) is not dict or type(change) is not str or change not in CHANGES | GOAL_CASES:
        return None
    return deepcopy(issued.get(change if change in EPOCH else 'base'))


OBSERVED = {'observed-prefix','observed-action','observed-result'}


def valid_grant(grant, epoch, required):
    if (type(grant) is not dict or set(grant) != {'tenant','subject','purpose','epoch','scope'}
            or (grant['tenant'],grant['subject'],grant['purpose']) != ('demo','research-service','study')
            or type(grant['epoch']) is not int or grant['epoch'] != epoch):
        return False
    rights = grant['scope']
    allowed = OBSERVED if epoch == 5 else OBSERVED | {'observed-global'}
    return (type(rights) is list and all(type(v) is str for v in rights)
            and len(set(rights)) == len(rights) and required <= set(rights) <= allowed)


def permitted(change,required):
    if type(change) is not str or change not in CHANGES | GOAL_CASES:
        return False
    source = wire.get('sessions') if type(wire) is dict else None
    template, epoch = ('s5',5) if change=='withdraw' else ('s1',1)
    return (type(source) is dict and valid_grant(source.get(template),epoch,required)
            and valid_grant(authority(change),EPOCH.get(change,1),required))


def ticket_ok(change):
    """Only inspect the required issuer envelope. No proof contents or query are read here."""
    if change in ('late','lateReceipt'):
        return True  # The q2 point suffices. There is no timely-outer scan to make.
    if change=='withdraw':
        ticket = data.get('withdrawn_point')
        head = dict(issuer='fixture-provider',tenant='demo',subject='research-service',purpose='study',
                    epoch=5,request='q2',part='action',edition='FG-01/F1-withdraw',study='R-FERRY',rev='V1')
        names = set(head) | {'proof'}
    else:
        ticket = data.get('c5_grant')
        head = dict(tenant='demo',subject='research-service',purpose='study',study='R-FERRY',rev='V1',
                    fact='F1',build='G1',question='FG-01/A/1/S',view='A',index='w1',watermark=1,epoch=1)
        names = set(head)
    return (type(ticket) is dict and set(ticket)==names and
            all(type(ticket[k]) is type(v) and ticket[k]==v for k,v in head.items()))


def upstream_ok(change='base', domain='full'):
    """Registry-only test. Never fetch action or outcome while checking permission."""
    if domain not in ('search','prefix','full'):
        return False
    return (permitted(change,OBSERVED) and ticket_ok(change) if domain=='full'
            else permitted(change,{'observed-prefix'}))


def observation_rights(change,only):
    # A standalone row outside FG-01 never uses that game's additional scan/point grant.
    return upstream_ok(change) if only in (None,'a') else permitted(change,OBSERVED)


def ask(auth, fact, part, seen):
    need(type(auth) is dict and type(auth.get('epoch')) is int and part in COLUMNS, 'DENIED')
    change = {1:'base',5:'withdraw',7:'recover',8:'omit5',9:'extra'}.get(auth['epoch'])
    required = {'observed-'+part}
    need(permitted(change,required) and valid_grant(auth,EPOCH.get(change,1),required)
         and (fact == 'F1-withdraw') == (change == 'withdraw'),'DENIED')
    if part == 'result':
        need(phase.get() == part, 'BLIND_ORDER')
    if phase.get() is not None:
        need(phase.get() == part, 'BLIND_ORDER')
    require_protocol()
    name = {'prefix': 'q1', 'action': 'q2', 'result': 'q8'}[part]
    request = dict(wire['request'], key=name, fact=fact, part=part)
    # Provider reads source. Only this part's projection exits its boundary.
    try:
        answer = transfer(dict(auth,scope=sorted(required)), request, read(N / 'bridge.json'), fact, seen)
    except PermissionError as denied:
        raise ValueError('DENIED') from denied
    need(permitted(change,required) and type(answer) is dict and type(answer.get('code')) is str,'DENIED')
    need(answer['code'] in ('OK', 'PARTIAL'), answer['code'])
    need(type(answer.get('epoch')) is int and answer['epoch']==auth['epoch'],'DENIED')
    require_protocol()
    row = answer['row']
    binding = data['route_binding']
    need((answer['edition'], answer['part'], answer['epoch'], answer['key']) ==
         ('FG-01/' + fact, part, auth['epoch'], name))
    need((row['task_root'], row['question'], row['subject'], row['clock'], row['members']) ==
         (binding['task_root'], 'FG-01/A/1/S', 'A', 'game-ms', binding['members']))
    group = 'prior' if part == 'prefix' else 'after'
    need(set(row) == {'task_root', 'question', 'subject', 'clock', 'members', group})
    return row[group]


def check_binding(auth, point, start, fact):
    """Independent, authorized route-start point, even if timely selection is inapplicable."""
    b = data['route_binding']
    need(type(auth) is dict and (auth.get('tenant'), auth.get('subject'), auth.get('purpose')) ==
         ('demo', 'research-service', 'study') and type(auth.get('scope')) is list
         and 'observed-action' in auth['scope'] and type(auth.get('epoch')) is int
         and auth['epoch'] in ((5,) if fact == 'F1-withdraw' else (1,7,8,9)), 'DENIED')
    # F1-withdraw: supplied by the exercise issuer after a fresh q2 check.
    need(fact in ('F1', 'F1-withdraw') and 'E08.start' in start.get('evidence', []))
    need(type(start.get('started_ms')) is int and start['started_ms'] >= 0, 'INVALID')
    need(sha(point) == sha(dict(fact=fact, locator=b['start'], kind='effective_start', at_ms=start['started_ms'],
                       side='A', units=b['members'], route=b['route'], target=b['target'],
                       task_root=b['task_root'], whole_start=True)))
    return b['order'], 'outer'


def empty_receipt(auth, grant, match, start, query):
    """Issuer checks the privileges and C5 bindings. Only the scoped receipt goes to the study."""
    need(type(auth) is dict and type(auth.get('scope')) is list and
         all(type(k) is str for k in auth['scope']) and
         {'observed-prefix', 'observed-action'} <= set(auth['scope']), 'DENIED')
    need(type(grant) is dict and all(auth.get(k) == grant.get(k) for k in
         ('tenant', 'subject', 'purpose', 'epoch')) and type(auth.get('epoch')) is int
         and auth['epoch'] in (1, 7, 8, 9), 'DENIED')
    need(ticket_ok('base') and sha(grant) == sha(dict(data['c5_grant'], epoch=auth['epoch'])), 'DENIED')
    require_protocol()
    binding = data['route_binding']
    expected_key = [binding['match'], protocol['observer'], 1, binding['source'], 1]
    need(sha([match.get(k) for k in KEY]) == sha(expected_key) and match.get('eligible') is True)
    need(match.get('build') == grant['build'] and match.get('fact') == query.get('fact') == grant['fact']
         and query.get('id') == 'C5')
    need(sha(query.get('closed_ms')) == sha([match.get('ready_ms'), match.get('latest_ms')]))
    need(query.get('closed_ms') == [1512000, 1518000])
    check_binding(auth, query['proofs']['E08/start'], start, match['fact'])
    result = runpy.run_path(str(N / '09C-replay.py'))['scan'](query)
    need(not result['hits'] and query['proofs']['E08/start']['at_ms'] == start['started_ms'])
    span = start.get('coverage_closed_ms')
    need(span is None or (type(span) is list and len(span) == 2 and
         all(type(t) is int for t in span) and 0 <= span[0] <= span[1] <= query['cut_ms']), 'INVALID')
    if (result['reason'] != 'UNSCANNED' and
        (span is None or span[0] > match['ready_ms'] or span[1] < match['latest_ms'])):
        result.update(cell='UNKNOWN', reason='GAP')
    status = ('full' if (result['cell'], result['reason']) == ('KNOWN', 'EMPTY_COMPLETE') else
              'unscanned' if result['reason'] == 'UNSCANNED' else 'gap')
    locator = {k: query[k] for k in ('id', 'view', 'domain', 'predicate', 'indexRev',
                                      'closed_ms', 'coverage_closed_ms', 'shards', 'scanned',
                                      'complete', 'unresolved')}
    return status, dict(locator, **result, grant=grant, action_closed_ms=span)


def catalog(items, schedule):
    """Map visible items to the independently supplied schedule. Never choose between conflicting keys."""
    by_game, missing, conflicts = {}, [], []
    known, identifiers = {}, {}
    for item in items:
        key = item['source_key']
        if key not in schedule:
            continue  # outside the independent, authorized teaching schedule
        need(set(item)==set(INTAKE_FIELDS))
        need(all(type(item[k]) is str and item[k] and item[k].strip()==item[k]
                 for k in ('item','bytes_tag','context','view','build')))
        known.setdefault(item['bytes_tag'], set()).add(key)
        identifiers.setdefault(item['item'], []).append(key)
    for key, (game, context) in sorted(schedule.items()):
        records = [i for i in items if i['source_key'] == key]
        if not records:
            missing.append(key)
        elif (any(i['context'] != context or len(known[i['bytes_tag']]) > 1 or
                  len(identifiers[i['item']]) != 1 for i in records)
              or len(set(i['build'] for i in records)) != 1 or not compatible(records)):
            conflicts.append(key)
        else:
            by_game[game] = sorted(records, key=lambda i: i['item'])
    return by_game, missing, conflicts


def same_seat(records):
    return [r for r in records if r['view']==protocol['view']]


def basis(game):
    directory = data.get('intake_basis')
    entry = directory.get(game) if type(directory) is dict else None
    need(type(entry) is dict and set(entry)=={'item','digest'} and entry['item']=='V'+game.removeprefix('FG-'))
    digest = entry['digest']
    need(type(digest) is str and len(digest)==64 and all(c in '0123456789abcdef' for c in digest))
    return entry


def primary(game,records):
    locator = basis(game)['item']
    matched = [i for i in same_seat(records) if i['item']==locator]
    need(len(matched)==1)
    return matched[0]


def compatible(records):
    """Compare every stated first-window claim. Missing facts do not nominate a different item."""
    goals, offsets, durations = set(), set(), set()
    for entry in same_seat(records):
        name = entry['goal']
        need(name in ('yes','no','unknown',None,''),'INVALID')
        if name in ('yes','no'):
            goals.add(name)
        offset = optional_time(entry['ready_offset_s'],signed=True)
        travel = positive_time(entry['travel_s'])
        if offset is not None:
            offsets.add(offset)
        if travel is not None:
            durations.add(travel)
    return all(len(x)<=1 for x in (goals,offsets,durations))


def screen(records, listed=False):
    if not records[0]['build']:
        return 'BUILD_UNKNOWN'
    if records[0]['build'] != protocol['build']:
        return 'BUILD'
    view = same_seat(records)
    if not view:
        return 'VIEW_UNKNOWN'
    if not compatible(records):
        return 'CONFLICT'
    game = data['schedule'][view[0]['source_key']][0]
    anchor = primary(game,records)
    if listed:
        return 'CHECK_WINDOWS'  # a first-window summary cannot rule out a second opportunity
    goal, offset, duration = (anchor[k] for k in ('goal','ready_offset_s','travel_s'))
    if goal == 'no':
        return 'NO_GOAL'
    if offset and duration and -int(offset) < int(duration):
        return 'NO_TIME_SUMMARY'
    if goal != 'yes':
        return 'GOAL_UNKNOWN'
    return 'CHECK_WINDOWS'


def judge(receipt, free, deadline, travel, goal, path, inclusive=True):
    """Point-clock subset. A known impossible prerequisite beats unrelated missing evidence."""
    need(all(t is None or type(t) is int and t >= 0 for t in (receipt,free)), 'INVALID')
    need(all(t is None or type(t) is int and t > 0 for t in (deadline,travel)), 'INVALID')
    ready = max(receipt, free) if None not in (receipt, free) else None
    latest = deadline - travel if None not in (deadline, travel) else None
    slack = latest - ready if None not in (latest, ready) else None
    known = [v for v in (receipt, free) if v is not None]
    if goal is False or path == 'blocked':
        yes, why = False, 'BLOCKED'
    elif (latest is not None and (latest<0 or latest==0 and inclusive is False
                                 or any(t>latest or t==latest and inclusive is False for t in known))
          or deadline is not None and travel is None and any(t>=deadline for t in known)):
        yes, why = False, 'TOO_LATE'
    elif goal is not True or path != 'open' or slack is None or (slack == 0 and inclusive is None):
        yes, why = None, 'PREFIX_GAP'
    else:
        yes, why = True, 'ELIGIBLE'
    return dict(receipt_ms=receipt, free_ms=free, ready_ms=ready, deadline_ms=deadline,
                travel_ms=travel, latest_ms=latest, slack_ms=slack, eligible=yes, reason=why)


def interval(deadline, ready, travel, inclusive):
    low = deadline[0] - ready[1] - travel[1]
    high = deadline[1] - ready[0] - travel[0]
    return (True if low > 0 or low == 0 and inclusive is True else
            False if high < 0 or high == 0 and inclusive is False else None)


def adoption_rule(eligible, ready, latest, start, route, coverage):
    if eligible is not True:
        return None
    if start is not None and ready <= start <= latest:
        if route=='outer':
            return True
        if route=='unknown':
            return None   # A complete start ledger cannot identify an unobserved route.
    return False if coverage == 'full' else None


def observation(eligible, ready, latest, start, route, coverage):
    """One new decision. Reuse verifies its value without adding another observation."""
    return adoption_rule(eligible, ready, latest, start, route, coverage)


def millis(value):
    return int(value) * 1000 if value else None


def optional_time(value, signed=False):
    """Empty teaching CSV cell means missing. Other values must be integer seconds."""
    if value is None or value=='':
        return None
    need(type(value) is str, 'INVALID')
    digits = value.removeprefix('-') if signed else value
    need(digits.isascii() and digits.isdecimal(), 'INVALID')
    return millis(value)


def positive_time(value):
    """Only this exercise's nonzero journey and its handover limit are strictly positive."""
    t = optional_time(value)
    need(t is None or t>0,'INVALID')
    return t


def prefix_times(signal):
    return (optional_time(signal['receipt']),optional_time(signal['free']),
            positive_time(signal['deadline']),positive_time(signal['travel']))


def signal_revision(key, values):
    """Canonical field names and original cell strings, including empty cells and leading zeros."""
    return sha({**dict(zip(KEY,map(str,key))), **values})


def projection_revisions(stage,expected,reused=None,*,change='base'):
    """Provider-side version lookup. No action/result index before its own seal."""
    need(stage in COLUMNS and (stage=='prefix' or phase.get()==stage or phase.get()=='result'),
         'BLIND_ORDER')
    require_protocol()
    keys = {k[3]:k for k in expected if k[3]!='a'}
    if not keys:
        return {}
    revisions = {}
    for record in raw('10A-'+stage+'.csv','source',set(keys)):
        source=record['source']
        need(source in keys and source not in revisions and set(record)==set(KEY+COLUMNS[stage])
             and [record[k] for k in KEY]==[str(x) for x in keys[source]],'WRONG_PROJECTION')
        if stage=='action':
            signal={k:record[k] for k in COLUMNS[stage]}
            revisions[source]=action_entry(keys[source],signal,change)
        else:
            revisions[source]=sha(record)
        if stage=='prefix' and reused is not None and source in reused:
            saved=reused[source]
            signed=[saved[k+'_ms'] for k in ('receipt','free','deadline','travel')]
            need(sha(signed)==sha(prefix_times(record)) and saved['path']==record['path'],'PREFIX_DRIFT')
    need(set(revisions)==set(keys),'WRONG_PROJECTION')
    return revisions


def prefix_revisions(expected,reused=None):
    return projection_revisions('prefix',expected,reused)


def registered_prior(fact):
    """The sole two registered q1 projections. No q2, q8 or C5 read."""
    expected = deepcopy(wire['response']['row']['prior'])
    if fact=='F1-withdraw':
        expected['evidence'].remove('E06.d')
        expected['delivered_ms'] = None
    return expected


def prior_revisions(key, fact, prior):
    binding = data['prior_binding']
    names = ('match','side','question','build','route','known_from_ms','guarantee_through_ms',
             'includes_start','unlocked','funded','legal','prior_task')
    return (sha([key,fact,'q1',prior]),
            sha([key,fact,'E06.a',prior['goal_ms'],{k:binding[k] for k in names}]))


def prefix_index(change, by_game, expected, reused=None):
    require_protocol()
    versions = prefix_revisions(expected,reused)
    goals, keys = {}, []
    for key in expected:
        source=key[3]
        if source=='a':
            fact='F1-withdraw' if change=='withdraw' else 'F1'
            pair=prior_revisions(key,fact,registered_prior(fact))
        else:
            record=goal_input(key,primary(key[0],by_game[key[0]]),change)
            goals[source]=dict(record,prefix_revision=versions[source])
            pair=versions[source],record['goal_revision']
        keys.append([key,*pair])
    return goals,sha(keys)


def sealed_sources(rows):
    return sha([[[r[k] for k in KEY],r['refs'].get('prefix_revision'),r['refs'].get('goal_revision')]
                for r in rows])


def verify_summary(item, receipt, free, deadline, travel):
    """Cross-check only. Neither a missing detail nor a missing summary is imputed."""
    offset = optional_time(item.get('ready_offset_s'),signed=True)
    duration = positive_time(item.get('travel_s'))
    if travel is not None and duration is not None:
        need(duration == travel)
    if offset is not None and deadline is not None:
        stated = deadline + offset
        known = [t for t in (receipt,free) if t is not None]
        need(stated >= 0 and all(t <= stated for t in known))
        if len(known) == 2:
            need(max(known) == stated)


def bound_goal(identity,item,change,receipt,deadline,record=None):
    if record is None:
        record = goal_input(identity,item,change)
    limit = record['deadline_ms']
    need(limit is None or type(limit) is int and limit>0,'INVALID')
    need(limit is None or deadline is None or limit==deadline,'GOAL_BINDING')
    goal = {'yes':True,'no':False,'unknown':None}[record['goal']]
    formed = record['formed_ms']
    if formed is not None:
        need(type(formed) is int and formed>=0,'INVALID')
        if None in (receipt,limit,deadline) or formed>min(receipt,deadline):
            return None,None
    return goal,formed


def check_first(identity,records,times):
    if identity[4]!=1:
        return
    for item in same_seat(records):
        if identity[3]=='a':
            need(item['goal'] in ('yes','unknown',None,''))  # Independent, positive q1 task.
        verify_summary(item,*times)


def prefix_labels(identity,item,change,prior=None):
    game,_,_,source,_=identity
    refs=dict(item=item['item'],context=item['context'])
    if source=='a':
        refs['goal']=['q1','E06.a']
        refs['prefix']=['q1',*prior['evidence']]
    else:
        refs['goal']=(['10A-data.json','window_goals',source,'goal'] if source=='c'
                      else ['intake.csv',item['item'],'goal'])
        refs['prefix']=['signals.csv',game,source,'receipt/free/deadline/travel/path']
    diff=variant(change,source)
    tested={k:diff[k] for k in ('receipt_ms','free_ms') if k in diff}
    if tested:
        refs['prefix_override']=tested
        refs['superseded']=['E06.c' if k=='free_ms' else 'E06.d' for k in tested]
    return refs


def check_reuse(identity,records,change,row):
    """A trusted cached prefix must still agree with the current intake, including every copy."""
    item = primary(identity[0],records)
    prior=registered_prior(row['fact']) if identity[3]=='a' else None
    expected_refs=prefix_labels(identity,item,change,prior)
    labels={k:v for k,v in row['refs'].items() if k not in ('prefix_revision','goal_revision')}
    need(sha(labels)==sha(expected_refs) and row['build']==item['build'] and row['option']=='outer'
         and row['survey'] is variant(change,identity[3]).get('survey',True),'PREFIX_DRIFT')
    times = tuple(row[k] for k in ('receipt_ms','free_ms','deadline_ms','travel_ms'))
    timing = judge(*times,row['goal'],row['path'])
    need(sha({k:row[k] for k in timing})==sha(timing),'PREFIX_DRIFT')
    if identity[3]=='a':
        need(row['path']==('open' if prior['guaranteed'] is True else 'unknown'),'PREFIX_DRIFT')
        receipt = prior['delivered_ms']
        raw_times = receipt,prior['release_ms'],prior['deadline_ms'],prior['travel_ms']
        test = variant(change,'a')
        need(sha(times)==sha([test.get('receipt_ms',receipt),test.get('free_ms',raw_times[1]),*raw_times[2:]]))
        times = raw_times
        expected = True,prior['goal_ms']
    else:
        record = goal_input(identity,item,change)
        expected = bound_goal(identity,item,change,times[0],times[2],record)
    need(sha([row['goal'],row['goal_ms']])==sha(expected))
    if identity[3]!='a':
        need(row['refs'].get('goal_revision')==record['goal_revision'],'PREFIX_DRIFT')
    check_first(identity,records,times)


def prefix(identity, records, signal, auth, change, seen):
    require_protocol()
    row = dict(zip(KEY, identity))
    game, source = row['match'], row['source']
    diff = variant(change, source)
    one = source == 'a'
    fact = ('F1-withdraw' if change == 'withdraw' else 'F1') if one else 'fv1'
    item = primary(game,records)
    if one:
        prior = ask(auth, fact, 'prefix', seen)
        # Teaching v1 has only two registered projections. Never silently reinterpret
        # a new message or goal using the old route's validity.
        bound = data['prior_binding']
        need((bound['match'],bound['side'],bound['question'],bound['build']) ==
             (game,'A','FG-01/A/1/S',item['build']))
        need(prior['inclusive'] is True and prior['route'] == bound['route'] == 'S')
        need(all(bound[k] is True for k in ('includes_start','unlocked','funded','legal','prior_task')))
        need(type(prior['goal_ms']) is int and prior['goal_ms'] <= bound['known_from_ms']
             and bound['guarantee_through_ms'] >= prior['deadline_ms'])
        if prior['delivered_ms'] is not None:
            need(prior['goal_ms'] <= prior['delivered_ms'] and bound['known_from_ms'] <= prior['delivered_ms'])
        need(sha(prior) == sha(registered_prior(fact)))
        refs = prefix_labels(identity,item,change,prior)
        refs['prefix_revision'],refs['goal_revision'] = prior_revisions(identity,fact,prior)
        args = prior['delivered_ms'], prior['release_ms'], prior['deadline_ms'], prior['travel_ms']
        path = 'open' if prior['guaranteed'] is True else 'unknown'
        goal = bound['prior_task']
        formed = prior['goal_ms']
    else:
        args = prefix_times(signal)
        path = signal['path']
        record = goal_input(identity,item,change)
        goal,formed = bound_goal(identity,item,change,args[0],args[2],record)
        refs = prefix_labels(identity,item,change)
        refs['prefix_revision'] = signal_revision(identity,signal)
        refs['goal_revision'] = record['goal_revision']
    receipt, free, deadline, travel = args
    check_first(identity,records,args)
    tested = refs.get('prefix_override',{})
    result = judge(tested.get('receipt_ms', receipt), tested.get('free_ms', free),
                   deadline, travel, goal, path)
    return dict(row, **result, build=item['build'], fact=fact, refs=refs, option='outer',
                survey=diff.get('survey', True), group=game, path=path, goal=goal, goal_ms=formed)


def command_chain(orders):
    """A bare teaching ID has no implicit parent. Inspect only reachable links."""
    def check_id(name):
        need(type(name) is str and re.fullmatch('[A-Za-z][A-Za-z0-9_-]*',name),'ORDER_BINDING')
    need(type(orders) is list,'ORDER_BINDING')
    if not orders:
        return None,{}
    parent=data.get('order_parent')
    need(type(parent) is dict,'ORDER_BINDING')
    used,roots,tokens={},set(),set()
    for token in orders:
        check_id(token)
        need(token not in tokens,'ORDER_BINDING')
        tokens.add(token)
        path=set()
        while True:
            need(token not in path,'ORDER_BINDING')
            path.add(token)
            if token=='m2r':
                need(parent.get(token)=='m2','ORDER_BINDING')
            if token not in parent:
                roots.add(token)
                break
            need(token!='m2','ORDER_BINDING')
            next_id=parent[token]
            check_id(next_id)
            used[token]=next_id
            token=next_id
    need(len(roots)==1,'ORDER_BINDING')
    return next(iter(roots)),used


def command_entry(order,raw_revision):
    need(type(order) is str,'ORDER_BINDING')
    commands=order.split('+') if order else []
    root,links=command_chain(commands)
    # The named edition already fixes m2r -> m2. Bind any additional paths actually used.
    version=(sha([raw_revision,'order_parent',links]) if set(links)-{'m2r'} else raw_revision)
    return commands,root,version


def action_entry(key,signal,change):
    """Authorized comparison inside the action provider, never a pre-qualification directory."""
    need(phase.get() in ('action','result'),'BLIND_ORDER')
    diff=variant(change,key[3])
    override={k:diff[k] for k in COLUMNS['action'] if k in diff}
    effective=dict(signal,**override)
    orders,root,version=command_entry(effective['orders'],signal_revision(key,signal))
    route,coverage=effective['route'],effective['order_covered']
    need(route in ('outer','short','unknown') and coverage in ('full','unscanned','gap'),'CHOICE_DRIFT')
    return dict(orders=orders,root=root,revision=version,override=override,route=route,
                start_ms=optional_time(effective['start']),coverage=coverage)


def claim(owners,key,root):
    if root is not None:
        attempt=(*key[:3],root)
        need(owners.setdefault(attempt,tuple(key))==tuple(key),'ROOT_COLLISION')


# V1's independent action registration. Never inspect an arrival or a result-side task record here.
ACTION_WINDOWS = {
    'a':(1488000,None), 'b':(1499000,1749000), 'c':(1749000,None),
    'd':(1499000,None), 'e':(1489000,None), 'f':(1508000,None), 'g':(1509000,None)
}
REGISTERED_ACTION_WINDOWS=ACTION_WINDOWS.copy()


def outside_task(source,start):
    if start is None:
        return False
    need(type(start) is int and start>=0 and source in ACTION_WINDOWS and
         ACTION_WINDOWS[source]==REGISTERED_ACTION_WINDOWS.get(source),'CHOICE_DRIFT')
    opened,until=ACTION_WINDOWS[source]
    return start<opened or (until is not None and start>=until)


def check_owners(rows):
    """One order root belongs to exactly one decision, even for excluded or pending rows."""
    owners={}
    for row in rows:
        if outside_task(row['source'],row['start_ms']):
            need(row.get('start_conflict')=='OUTSIDE_TASK','CHOICE_DRIFT')
        else:
            need('start_conflict' not in row,'CHOICE_DRIFT')
        root,_=command_chain(row['orders'])
        need(row['root']==root,'ORDER_BINDING')
        claim(owners,[row[k] for k in KEY],root)
    return owners


def registered_scope(change,only=None):
    """Authorized fixture identities, independent of the mutable candidate list and task clocks."""
    edition={s:[f'FG-{game:02d}','U',1,s,2 if s=='c' else 1]
             for s,game in zip('abcdefg',(1,2,2,3,4,5,6))}
    if change=='omit5':
        edition.pop('f')
    if only is not None and only not in edition:
        return None
    focus=edition[only][0] if only is not None else None
    fixture={f'ladder/{i:02d}':[f'FG-{i:02d}',f'g{i:02d}'] for i in range(1,10)
             if not (change=='omit5' and i==5)}
    directory=data.get('schedule')
    need(type(directory) is dict)
    schedule={k:v for k,v in fixture.items() if focus is None or v[0]==focus}
    need(all(directory.get(k)==v for k,v in schedule.items()))
    if only is None:
        need(set(directory)-({'ladder/05'} if change=='omit5' else set())==set(schedule))
    expected={s:k for s,k in edition.items() if focus is None or k[0]==focus}
    registered=data.get('decisions')
    need(type(registered) is list)
    observed={}
    for row in registered:
        need(type(row) is list and len(row)==5 and type(row[3]) is str)
        src=row[3]
        if change=='omit5' and src=='f':
            continue
        if focus is not None and src not in expected and row[0]!=focus:
            continue
        need(src in expected and src not in observed and sha(row)==sha(expected[src]))
        observed[src]=row
    need(observed.keys()==expected.keys())
    return set(fixture),schedule,list(expected.values())


def same_domain(change,key,root):
    """A point request gets only a yes/no ownership check from the authorized command index."""
    need(phase.get() in ('action','result'),'BLIND_ORDER')
    need(observation_rights(change,key[3]),'DENIED')
    domain=registered_scope(change,key[3])
    need(domain is not None and key in domain[2])
    peers={k[3]:k for k in domain[2] if k[:3]==key[:3] and k!=key}
    if not peers or root is None:
        return
    owners={}
    claim(owners,key,root)
    # The local provider constructs this tiny index by scanning its action fixture.
    # Only the peer's identity and effective command string are used, never its outcome or path.
    for item in raw('10A-action.csv','source',set(peers)):
        other=peers.pop(item['source'],None)
        need(other is not None and [item[k] for k in KEY]==[str(v) for v in other],'ORDER_BINDING')
        order=variant(change,other[3]).get('orders',item['orders'])
        _,peer_root,_=command_entry(order,None)
        claim(owners,other,peer_root)
    need(not peers,'ORDER_BINDING')


def action_proof(row, auth, change, seen):
    need(phase.get()=='action','BLIND_ORDER')
    expected=command_chain(['m1'])
    refs = row['refs']
    action = ask(auth, row['fact'], 'action', seen)
    need(upstream_ok(change),'DENIED')
    require_protocol()
    need(row['eligible'] is not True or change not in ('late','lateReceipt','withdraw'),'DENIED')
    need({'ordered_ms','accepted_ms','started_ms','evidence'} <= set(action) <=
         {'ordered_ms','accepted_ms','started_ms','evidence','coverage_closed_ms'},'CHOICE_DRIFT')
    ordered, accepted, start = [action[k] for k in ('ordered_ms', 'accepted_ms', 'started_ms')]
    # No access to withdrawn C5. Request the independent current-edition point.
    if row['fact'] == 'F1-withdraw':
        now = data['withdrawn_point']
        point = now['proof']
    elif row['eligible'] is not True:
        point = read(N / '09C-vectors.json')['search']['proofs']['E08/start']
    else:
        query = read(N / '09C-vectors.json')['search']
        query.pop('expected', None)
        point = query['proofs']['E08/start']
    order, route = check_binding(auth, point, action, row['fact'])
    need(order=='m1','ORDER_BINDING')
    refs['action'] = ['q2', *action['evidence'], point['locator']]
    if row['eligible'] is True:
        grant = dict(data['c5_grant'], epoch=auth['epoch'])
        if change == 'gap':
            query['complete'] = False
        if change == 'unscanned':
            query['scanned'] = []
        status, refs['scan'] = empty_receipt(auth, grant, row, action, query)
    else:
        status, refs['scan'] = 'na', None
    original = sha([row['fact'],'q2',action,point,refs['scan']])
    orders,root,refs['action_revision']=command_entry(order,original)
    need(expected==command_chain(orders),'CHOICE_DRIFT')
    return orders,root,route,start,status,ordered,accepted


def action_labels(row,entry,status):
    base=['signals.csv',row['match'],row['source']]
    refs=dict(action=base+['orders/route/start'],scan=base+['order_covered',status],
              action_revision=entry['revision'])
    if entry['override']:
        refs['action_override']=entry['override']
    return refs


def attach(frozen, signal, auth, change, seen):
    need(phase.get()=='action','BLIND_ORDER')
    require_protocol()
    row = deepcopy(frozen)
    source, refs = row['source'], row['refs']
    ordered, accepted = None, None
    if source == 'a':
        orders,root,route,start,status,ordered,accepted = action_proof(row,auth,change,seen)
    else:
        part = action_entry([row[k] for k in KEY],signal,change)
        orders,root,route,start = (part[k] for k in ('orders','root','route','start_ms'))
        status = part['coverage'] if row['eligible'] is True else 'na'
        refs.update(action_labels(row,part,status))
    if outside_task(source,start):
        row['start_conflict']='OUTSIDE_TASK'
    usable = None if 'start_conflict' in row else start
    adopted = observation(row['eligible'], row['ready_ms'], row['latest_ms'], usable, route, status)
    return dict(row, orders=orders, root=root, route=route, scan=status,
                ordered_ms=ordered, accepted_ms=accepted, start_ms=start, adopt=adopted)


# Independent teaching registrar for the task clock, separate from goal eligibility.
# The b/c handover is fixed for this edition. No lookahead to c or its observations.
TASK_EDITION = {
    'a': ('FG-01',1,1488000,None), 'b': ('FG-02',1,1499000,1749000),
    'c': ('FG-02',2,1749000,None), 'd': ('FG-03',1,1499000,None),
    'e': ('FG-04',1,1489000,None), 'f': ('FG-05',1,1508000,None),
    'g': ('FG-06',1,1509000,None)
}


def task_change(source):
    """The normal source already names the fixed teaching edition. Bind only deviations.
    Unknown keys may not import any values from the other window.
    """
    need(phase.get()=='result','BLIND_ORDER')
    game, number, opened, until = TASK_EDITION[source]
    expected = dict(key=[game,'U',1,source,number],open_ms=opened,next_ms=until)
    if 'task_windows' not in data:
        return 'absent table'
    windows=data['task_windows']
    if type(windows) is not dict:
        return 'null table' if windows is None else 'invalid table'
    if source not in windows:
        return 'absent entry'
    entry=windows[source]
    if type(entry) is not dict:
        return 'null entry' if entry is None else 'invalid entry'
    if 'key' in entry and sha(entry['key'])!=sha(expected['key']):
        return 'null key' if entry['key'] is None else 'wrong key'
    local={k:entry[k] for k in expected if k in entry}
    if len(entry)!=len(local):
        return ['unexpected fields',local]
    return None if sha(local)==sha(expected) else local


def result_version(source, original, point):
    change = task_change(source) if point else None
    return original if change is None else sha([original,source,'task_windows',change])


def result_conflict(row, arrival):
    need(phase.get()=='result','BLIND_ORDER')
    if arrival is None:
        return None
    need(type(arrival) is int and arrival >= 0,'INVALID')
    source = row['source']
    game, number, opened, until = TASK_EDITION[source]
    key = [game,'U',1,source,number]
    if task_change(source) is not None or sha([row[k] for k in KEY]) != sha(key):
        return 'WINDOW_UNKNOWN'
    known = [row[k] for k in ('goal_ms','receipt_ms','free_ms') if row[k] is not None]
    earliest = max([opened, *known])
    start = row['start_ms']
    if arrival < earliest:
        return 'BEFORE_WINDOW'
    if until is not None and arrival >= until:
        return 'AFTER_WINDOW'
    if start is not None:
        if start < earliest or (until is not None and start >= until):
            return 'START_OUTSIDE'
        if arrival < start:
            return 'BEFORE_START'
    return None


def on_time(arrival,deadline):
    return None if arrival is None or deadline is None else arrival<=deadline


def outcome(choice, signal, auth, change, seen):
    need(phase.get()=='result','BLIND_ORDER')
    require_protocol()
    row = deepcopy(choice)
    source, refs = row['source'], row['refs']
    if source=='a':
        end = ask(auth, row['fact'], 'result', seen)
        need(set(end)=={'arrived_ms','evidence'} and end['evidence']==['E08.arrive'],'RESULT_BINDING')
        arrival = end['arrived_ms']
        refs['result'] = ['q8', *end['evidence']]
        refs['result_revision'] = sha([row['fact'],'q8',end])
    else:
        refs['result_revision'] = signal_revision([row[k] for k in KEY],signal)
        diff = variant(change,source)
        arrival = optional_time(diff.get('arrival',signal['arrival']))
        if 'arrival' in diff:
            refs['result_override'] = {'arrival_ms':arrival}
        refs['result'] = ['signals.csv', row['match'], source, 'arrival']
    refs['result_revision']=result_version(source,refs['result_revision'],arrival is not None)
    conflict = result_conflict(row,arrival)
    if conflict:
        refs['result_conflict'] = dict(reason=conflict,raw_ms=arrival)
        arrival = None
    reached = on_time(arrival,row['deadline_ms'])
    return dict(row, arrival_ms=arrival, on_time=reached)


def reuse_result(saved):
    """Recheck the time binding after sealing. A changed source still needs a fresh read."""
    require_protocol()
    row = deepcopy(saved)
    refs, arrival = row['refs'], row['arrival_ms']
    if 'result_conflict' in refs:
        note = refs['result_conflict']
        need(type(note) is dict and set(note)=={'raw_ms','reason'} and type(note['reason']) is str
             and arrival is None and result_conflict(row,note['raw_ms'])==note['reason'], 'RESULT_DRIFT')
    else:
        need(result_conflict(row,arrival) is None,'RESULT_DRIFT')
    need(row['on_time'] is on_time(arrival,row['deadline_ms']), 'RESULT_DRIFT')
    return row


def visible(change, only=None):
    need(change in CHANGES | GOAL_CASES, 'INVALID')
    require_protocol(directory_only=True)
    domain=registered_scope(change,only)
    if domain is None:
        return None
    allowed,schedule,choices=domain
    decisions = [k for k in choices if only is None or k[3] == only]
    directory = [x for x in raw('intake.csv', 'source_key', allowed)
                 if not (change == 'extra' and x.get('source_key')=='ladder/01' and x.get('item')=='V01b')]
    items = [x for x in directory if x.get('source_key') in schedule]
    if only is not None:
        # Point queries also consult the visible identity index, not other matches' summaries.
        others = [r for r in directory if r.get('source_key') not in schedule]
        need(not any(i.get(k)==r.get(k) for i in items for r in others for k in ('item','bytes_tag')))
    by_game, missing, conflicts = catalog(items, schedule)
    need(not (missing or conflicts))
    expected = sorted(key for key in decisions if key[0] in by_game)
    intake = []
    for game, records in by_game.items():
        anchor = primary(game,records)
        status = screen(records, any(x[0] == game for x in expected))
        need(status!='CONFLICT')
        item = dict(match=game, source_key=anchor['source_key'], build=anchor['build'],
                    items=[x['item'] for x in records], status=status)
        # The fixed teaching registry supplies the default revision. Bind every replacement
        # and additional same-seat record without using any other perspective's private cells.
        evidence = sha(same_seat(records))
        if evidence != basis(game)['digest']:
            item['evidence_digest'] = evidence
        intake.append(item)
    need({i['match'] for i in intake if i['status'] == 'CHECK_WINDOWS'} == {k[0] for k in expected})
    return by_game, expected, intake


def roster(change='base', *, directory_only=False):
    need(upstream_ok(change,'search'),'DENIED')
    try:
        require_protocol(directory_only=directory_only)
        result=dict(intake=visible(change)[2]) if directory_only else _roster(change)
        require_protocol(directory_only=directory_only)
        return result
    finally:
        need(upstream_ok(change,'search'),'DENIED')


def _roster(change):
    by_game, expected, intake = visible(change)
    auth = authority(change)
    goals,revision = prefix_index(change,by_game,expected)
    return dict(epoch=auth['epoch'], tenant=auth['tenant'], subject=auth['subject'], use=auth['purpose'],
                intake=intake, expected=deepcopy(expected),goal_inputs=goals,source_revision=revision)


def source_digest(intake):
    """Same intake revision before and after N20 status assignment."""
    return sha([{k:v for k,v in record.items() if k not in ('status','unselected')} for record in intake])


PRIOR_FIELDS = KEY + ['receipt_ms','free_ms','ready_ms','deadline_ms','travel_ms','latest_ms',
                      'slack_ms','eligible','reason','build','fact','option','survey','group','path','goal','goal_ms']
CHOICE_FIELDS = PRIOR_FIELDS + ['orders','root','route','scan','ordered_ms','accepted_ms','start_ms','adopt']
PRIOR_REFS = ['item','context','prefix','goal','prefix_override','superseded','prefix_revision','goal_revision']
CHOICE_REFS = PRIOR_REFS + ['action','action_override','scan','action_revision']


def project(row, stage):
    fields, labels = ((PRIOR_FIELDS, PRIOR_REFS) if stage=='prefix' else (CHOICE_FIELDS, CHOICE_REFS))
    need(isinstance(row,dict) and isinstance(row.get('refs'),dict) and all(k in row for k in fields),
         'PREFIX_DRIFT' if stage=='prefix' else 'CHOICE_DRIFT')
    projected = {k:deepcopy(row[k]) for k in fields}
    if stage=='action' and 'start_conflict' in row:
        projected['start_conflict']=deepcopy(row['start_conflict'])
    projected['refs'] = {k:deepcopy(row['refs'][k]) for k in labels if k in row['refs']}
    return projected


def seal_choices(bundle, rows):
    # The seal includes the ordered nonmembers whose adoption must remain null.
    require_protocol(bundle)
    need(sha(rows)==sha([project(r,'action') for r in rows]),'CHOICE_FIELDS')
    need(sha([project(r,'prefix') for r in rows])==bundle['prefix_digest'],'PREFIX_DRIFT')
    check_owners(rows)
    return sha(dict(freeze=bundle['freeze'],rows=rows))


def match_versions(stage, rows, versions):
    label=stage+'_revision'
    if stage=='action':
        check_owners(rows)
    for row in rows:
        value=row['refs'].get(label)
        if type(value) is not str or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):
            return False
        if stage=='action':
            usable=None if 'start_conflict' in row else row['start_ms']
            actual=adoption_rule(row['eligible'],row['ready_ms'],row['latest_ms'],usable,row['route'],row['scan'])
            if row['adopt'] is not actual:
                return False
        if row['source']=='a':
            continue
        original=versions.get(row['source'])
        if stage=='action':
            if original is None:
                return False
            fields=('orders','root','route','start_ms')
            status=original['coverage'] if row['eligible'] is True else 'na'
            labels={k:row['refs'][k] for k in CHOICE_REFS if k not in PRIOR_REFS and k in row['refs']}
            if (sha([row[k] for k in fields])!=sha([original[k] for k in fields]) or row['scan']!=status
                    or row['ordered_ms'] is not None or row['accepted_ms'] is not None
                    or sha(labels)!=sha(action_labels(row,original,status))):
                return False
            original=original['revision']
        if stage=='result':
            point=row['arrival_ms'] is not None or 'result_conflict' in row['refs']
            original=result_version(row['source'],original,point)
        if original!=value:
            return False
    return True


def recheck_a(stage,row,change):
    """Only reopen the corresponding authorized 09 projection, without re-counting a decision."""
    need(row['source']=='a' and phase.get()==stage and stage in ('action','result'),'BLIND_ORDER')
    auth=authority(change)
    need(upstream_ok(change),'DENIED')
    if stage=='action':
        current=project(row,'prefix')
        proof=action_proof(current,auth,change,{})
        names=('orders','root','route','start_ms','scan','ordered_ms','accepted_ms')
        return (sha(proof)==sha([row[k] for k in names]) and
                sha(current['refs'])==sha(project(row,'action')['refs']))
    current=outcome(project(row,'action'),{},auth,change,{})
    return sha(current)==sha(row)


# A receipt for an earlier read is not authorization to open the next projection.
# Read only the already disclosed fields. In particular never hash a result row here.
FROZEN_FIELDS = ('tenant','subject','use','epoch','study','rev','purpose','watermark','snapshot',
                 'branch','protocol','intake','matches','opportunities','fingerprint','prefix_digest',
                 'source_revision')


def verify_prefix(change,only,bundle,rows,freeze_only=False):
    def authorized():
        return upstream_ok(change,'prefix') if freeze_only else observation_rights(change,only)
    need(authorized(),'DENIED')
    token=phase.set('prefix')
    try:
        need(sha({k:bundle[k] for k in FROZEN_FIELDS})==bundle['freeze'],'PREFIX_DRIFT')
        require_protocol(bundle)
        current=visible(change,only)
        need(current is not None,'PREFIX_DRIFT')
        by_game,expected,intake=current
        need(source_digest(intake)==source_digest(bundle['intake']),'PREFIX_DRIFT')
        need(authorized(),'DENIED')
        priors=[project(row,'prefix') for row in rows]
        need(sha([[r[k] for k in KEY] for r in priors])==sha(expected)
             and sha(priors)==bundle['prefix_digest'],'PREFIX_DRIFT')
        current_rows={r['source']:r for r in priors}
        _,stamp=prefix_index(change,by_game,expected,current_rows)
        need(stamp==sealed_sources(priors)==bundle['source_revision'],'PREFIX_DRIFT')
        for key,row in zip(expected,priors):
            check_reuse(key,by_game[key[0]],change,row)
        need(authorized(),'DENIED')
        if 'a' in current_rows:
            first=current_rows['a']
            fact='F1-withdraw' if change=='withdraw' else 'F1'
            need(first['fact']==fact,'PREFIX_DRIFT')
            prior=ask(authority(change),fact,'prefix',{})
            need(sha(prior)==sha(registered_prior(fact)) and prior['route']==data['prior_binding']['route']
                 and prior['route']==data['route_binding']['route'],'PREFIX_DRIFT')
            version=prior_revisions([first[k] for k in KEY],fact,prior)
            need(version==(first['refs']['prefix_revision'],first['refs']['goal_revision']),'PREFIX_DRIFT')
            # Optional local handoff to the index. Bind what actually qualified, even if a
            # temporary amendment is restored before qualify() returns to the caller.
            receipts=qualification_receipt.get() if freeze_only else None
            if receipts is not None:
                used=[[key,dict(row['refs'].get('prefix_override',{}),survey=row['survey'])]
                      for key,row in zip(expected,priors)]
                route=data['route_binding']
                notice=sha([fact,sha(prior),[route[k] for k in ('task_root','members','route')],used])
                receipts.append(sha([bundle['freeze'],notice]))
        require_protocol(bundle)
        return expected
    finally:
        phase.reset(token)
        need(authorized(),'DENIED')


def verify_choices(change,only,bundle,rows,expected):
    need(observation_rights(change,only),'DENIED')
    token=phase.set('action')
    try:
        require_protocol(bundle)
        selected=[project(row,'action') for row in rows]
        need(sha(dict(freeze=bundle['freeze'],rows=selected))==bundle['choice_digest'],'CHOICE_DRIFT')
        versions=projection_revisions('action',expected,change=change)
        need(match_versions('action',selected,versions),'CHOICE_DRIFT')
        need(observation_rights(change,only),'DENIED')
        if only is not None:
            same_domain(change,expected[0],selected[0]['root'])
        if only in (None,'a'):
            first=next(r for r in selected if r['source']=='a')
            need(recheck_a('action',first,change),'CHOICE_DRIFT')
        require_protocol(bundle)
    finally:
        phase.reset(token)
        need(observation_rights(change,only),'DENIED')


def result_patch(row,change):
    need(phase.get()=='result','BLIND_ORDER')
    current=variant(change,row['source'])
    actual=row['refs']
    if 'arrival' not in current:
        return 'result_override' not in actual
    need(type(current['arrival']) is str,'RESULT_DRIFT')
    expected={'arrival_ms':optional_time(current['arrival'])}
    return sha(actual.get('result_override'))==sha(expected)


def verify_results(change,only,rows,expected):
    need(observation_rights(change,only),'DENIED')
    token=phase.set('result')
    try:
        require_protocol()
        versions=projection_revisions('result',expected)
        need(match_versions('result',rows,versions) and all(result_patch(r,change) for r in rows),'RESULT_DRIFT')
        need(observation_rights(change,only),'DENIED')
        if only in (None,'a'):
            first=next(r for r in rows if r['source']=='a')
            need(recheck_a('result',first,change),'RESULT_DRIFT')
        require_protocol()
    finally:
        phase.reset(token)
        need(observation_rights(change,only),'DENIED')


def confirm_prior_stages(change,only,bundle,rows):
    expected=verify_prefix(change,only,bundle,rows)
    verify_choices(change,only,bundle,rows,expected)
    return expected


def verify_simulation(change,bundle):
    require_protocol(bundle)
    if change!='whatif':
        need('simulation' not in bundle,'SIMULATION_DRIFT')
        return
    proposed=variant(change,'a').get('proposed_ms')
    row=bundle['rows'][0]
    need(type(proposed) is int and proposed>=row['ready_ms'],'SIMULATION_DRIFT')
    need(sha(bundle.get('simulation'))==sha(dict(parent=bundle['snapshot'],branch='simulation',source='a',
         proposed_ms=proposed,slack_ms=row['latest_ms']-proposed,
         expected_arrival_ms=proposed+row['travel_ms'])),'SIMULATION_DRIFT')


def revisions_equal(bundle):
    """Internal last read after an authenticated full build. No stage can be opened with a prefix."""
    change=bundle.get('scenario') if type(bundle) is dict else None
    need(upstream_ok(change),'DENIED')
    try:
        rows=bundle.get('rows')
        # Inspect the envelope, key sets and stamp syntax only. Do not expand old action/result values.
        fields=set(FROZEN_FIELDS)|{'scenario','rows','digest','freeze','choice_digest','observed_digest'}
        if change=='whatif':
            fields.add('simulation')
        names=('protocol','fingerprint','prefix_digest','source_revision','freeze',
               'choice_digest','observed_digest','digest')
        required=set(CHOICE_FIELDS)|{'arrival_ms','on_time','refs'}
        refs={'item','context','goal','prefix','action','scan','result','prefix_revision',
              'goal_revision','action_revision','result_revision'}
        need(set(bundle)==fields and type(rows) is list and rows and
             all(type(bundle[k]) is str and re.fullmatch('[a-f0-9]{64}',bundle[k]) for k in names)
             and all(isinstance(r,dict) and required<=r.keys() and isinstance(r.get('refs'),dict)
                     and refs<=r['refs'].keys() for r in rows),'BLIND_ORDER')
        require_protocol(bundle)
        # A mismatch on first contact needs an authoritative rebuild for classification.
        # A change *during* this verification must stop this request without opening a new batch.
        try:
            expected=verify_prefix(change,None,bundle,rows)
        except ValueError as error:
            if str(error)=='DENIED' or isinstance(error,RegistrationConflict):
                raise
            return False
        try:
            verify_choices(change,None,bundle,rows,expected)
        except ValueError as error:
            if str(error)=='DENIED' or isinstance(error,RegistrationConflict):
                raise
            # Never restart on a later mismatch if the earlier accepted layer also changed.
            verify_prefix(change,None,bundle,rows)
            return False
        expected=confirm_prior_stages(change,None,bundle,rows)
        require_protocol(bundle)
        def digest(except_for):
            return sha({k:v for k,v in bundle.items() if k not in except_for})
        if (bundle['digest']!=digest({'digest'}) or
                bundle['observed_digest']!=digest({'digest','observed_digest','scenario','simulation'})):
            return False
        try:
            verify_results(change,None,rows,expected)
            verify_simulation(change,bundle)
        except ValueError as error:
            if str(error)=='DENIED' or isinstance(error,RegistrationConflict):
                raise
            confirm_prior_stages(change,None,bundle,rows)
            return False
        expected=confirm_prior_stages(change,None,bundle,rows)
        require_protocol(bundle)
        verify_results(change,None,rows,expected)
        verify_simulation(change,bundle)
        require_protocol(bundle)
        return True
    finally:
        need(upstream_ok(change),'DENIED')


def _assemble(change, only=None, *, freeze_only=False, sources=None, reused=None):
    # Access covers all current members and projected columns, even when reusing all rows.
    def current():
        return upstream_ok(change,'prefix') if freeze_only else observation_rights(change,only)
    need(current(),'DENIED')
    try:
        require_protocol()
        result=_current(change,only,freeze_only,sources,reused)
        require_protocol(result if only is None else None)
        return result
    finally:
        need(current(),'DENIED')


def _current(change,only,freeze_only,sources,reused):
    selection = visible(change, only)
    if selection is None:
        return None
    by_game, expected, intake = selection
    def checked(value):
        expected=confirm_prior_stages(change,only,bundle,rows)
        require_protocol(bundle)
        verify_results(change,only,rows,expected)
        if only is None:
            verify_simulation(change,bundle)
        return value
    auth = authority(change)
    seen = {}
    all_ids = {key[3] for key in expected}
    need(len(all_ids) == len(expected))
    if sources is None:
        sources = all_ids
    fresh = set(sources)
    old = {} if reused is None else reused
    need(type(old) is dict and len(fresh)==len(sources) and not fresh.intersection(old)
         and fresh | set(old) == all_ids,'INCOMPLETE_SCOPE')
    wanted = [k for k in expected if k[3] in fresh]
    token = phase.set('prefix')
    try:
        goals,revision_before = prefix_index(change,by_game,expected,old)
        priors = signals('prefix', wanted)
        # Compare the actual delivered row as well as the two surrounding index reads.
        for identity,values in priors.items():
            need(signal_revision(identity,values)==goals[identity[3]]['prefix_revision'],'PREFIX_DRIFT')
        before = []
        for key in expected:
            source = key[3]
            if source in fresh:
                row = prefix(key, by_game[key[0]], priors.get(tuple(key), {}), auth, change, seen)
            else:
                # Never copy old result or action into the qualification step.
                row = project(old[source],'prefix')
                need(sha([row[k] for k in KEY])==sha(key) and row['build']=='G1' and row['group']==key[0])
                fact = ('F1-withdraw' if change=='withdraw' else 'F1') if source=='a' else 'fv1'
                need(row['fact']==fact)
                check_reuse(key,by_game[key[0]],change,row)
            before.append(row)
        need(sealed_sources(before)==revision_before,'PREFIX_DRIFT')
        bundle = freeze(change, before, intake, auth)
        need(sha({k:v for k,v in bundle.items() if k!='freeze'})==bundle['freeze'] and
             sha(before)==bundle['prefix_digest'] and bundle['source_revision']==revision_before,'PREFIX_DRIFT')
        require_protocol(bundle)
        need(verify_prefix(change,only,bundle,before,freeze_only)==expected,'PREFIX_DRIFT')
        require_protocol(bundle)
        if freeze_only:
            return bundle
        need(observation_rights(change,only),'DENIED')
        phase.set('action')
        a_path=command_chain(['m1']) if 'a' in all_ids else None
        action_versions = projection_revisions('action',expected,change=change)
        actions = signals('action',wanted)
        selected = []
        for key,r in zip(expected,before):
            source = key[3]
            if source in fresh:
                choice = attach(r,actions.get(tuple(key),{}),auth,change,seen)
            else:
                choice = project(old[source],'action')
                if choice['eligible'] is not True:
                    need(choice['scan']=='na' and choice['adopt'] is None,'CHOICE_DRIFT')
                if source=='a':
                    need(recheck_a('action',choice,change),'CHOICE_DRIFT')
            selected.append(choice)
        need(match_versions('action',selected,action_versions),'CHOICE_DRIFT')
        stamp = seal_choices(bundle,selected)
        need(stamp == sha(dict(freeze=bundle['freeze'],rows=selected)), 'CHOICE_SEAL')
        bundle['choice_digest'] = stamp

        need(observation_rights(change,only),'DENIED')
        need(confirm_prior_stages(change,only,bundle,selected)==expected,'PREFIX_DRIFT')
        if 'a' in all_ids:
            need(command_chain(['m1'])==a_path,'CHOICE_DRIFT')
        need(observation_rights(change,only),'DENIED')
        require_protocol(bundle)
        phase.set('result')
        result_versions = projection_revisions('result',expected)
        results = signals('result',wanted)
        rows = [outcome(r,results.get(tuple(key),{}),auth,change,seen)
                if key[3] in fresh else reuse_result(old[key[3]]) for key,r in zip(expected,selected)]
        need(match_versions('result',rows,result_versions),'RESULT_DRIFT')
        if 'a' in old:
            need(recheck_a('result',old['a'],change),'RESULT_DRIFT')
        need(sha(dict(freeze=bundle['freeze'], rows=[project(r,'action') for r in rows]))==stamp,
             'CHOICE_DRIFT')
        if only is not None:
            return checked(rows[0])
        return checked(finish(change,bundle,rows))
    finally:
        phase.reset(token)


def qualify(change='base'):
    """N20 only. Neither command history nor outcome is requested."""
    return _assemble(change,freeze_only=True)


def get_rows(sources,change='base',reused=None):
    """Trusted 10F delta replay after issuer and dependency checks. No independent proof of currency."""
    return _assemble(change,sources=sources,reused=reused)


def freeze(change, before, intake, auth):
    require_protocol()
    for i in intake:
        if i['status'] == 'CHECK_WINDOWS':
            selected = [r for r in before if r['match'] == i['match']]
            need(selected)
            i['status'] = ('IN' if any(r['eligible'] is True for r in selected) else
                           'PENDING' if any(r['eligible'] is None for r in selected) else 'OUT')
            if i['status']=='IN' and any(r['eligible'] is not True for r in selected):
                i['unselected'] = [[r['source'],r['reason']] for r in selected if r['eligible'] is not True]
    keys = sorted([r[k] for k in KEY] for r in before if r['eligible'] is True)
    need(len(keys) == len({tuple(k) for k in keys}))
    members = sorted({k[0] for k in keys})
    fingerprint = sha(dict(matches=members, opportunities=keys))
    snapshot = 'Ferry-1' if change in MIRROR else 'Ferry-1-' + change
    bundle = dict(tenant=auth['tenant'], subject=auth['subject'], use=auth['purpose'], epoch=auth['epoch'],
                  study='R-FERRY', rev='V1', purpose='discovery', watermark=1, snapshot=snapshot,
                  branch='test' if change in GOAL_CASES | (set(data['variants']) - {'whatif'}) else 'observed',
                  protocol=V1_PROTOCOL_SHA256, intake=intake, matches=members, opportunities=keys,
                  fingerprint=fingerprint, prefix_digest=sha(before), source_revision=sealed_sources(before))
    bundle['freeze'] = sha(bundle)
    return bundle


def finish(change, bundle, rows):
    require_protocol(bundle)
    bundle['rows'] = rows
    bundle.update(observed_digest=sha(bundle), scenario=change)
    if change == 'whatif':
        r = rows[0]
        proposed = data['variants'][change]['a']['proposed_ms']
        need(proposed >= r['ready_ms'])
        bundle['simulation'] = dict(parent=bundle['snapshot'], branch='simulation', source='a',
                                    proposed_ms=proposed, slack_ms=r['latest_ms'] - proposed,
                                    expected_arrival_ms=proposed + r['travel_ms'])
    bundle['digest'] = sha(bundle)
    return bundle


def compose(change, rows):
    """After-the-fact comparison only. For deltas use get_rows with explicit fresh source set."""
    need(upstream_ok(change),'DENIED')
    meta = roster(change)
    need(sha([[r[k] for k in KEY] for r in rows]) == sha(meta['expected']))
    return get_rows([],change,{r['source']:r for r in rows})


def build(change='base'):
    return _assemble(change)


def get_row(source, change='base'):
    """Stable registry and same-study grant required. Only the selected prefix/after are computed."""
    if type(source) is not str:
        return None
    return _assemble(change, source)
