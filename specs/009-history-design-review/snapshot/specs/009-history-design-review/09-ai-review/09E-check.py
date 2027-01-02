"""009 r1 · 仅核对合成问答样本。无服务、鉴权、模型、网络或账务写入。"""
from copy import deepcopy
from hashlib import sha256
import json
from math import ceil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RIGHTS = dict(ask='review', simulate='review', trace='review', dispute='review',
              cancel='review', issue_status='review', apply='review revision', exercise='exercise', submit='exercise',
              reveal='exercise review', export_link='review export_link', open='review export_link')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    check(len(dict(pairs)) == len(pairs), 'duplicate key')
    return dict(pairs)


def digest(obj):
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return sha256(raw.encode()).hexdigest()


def valid_submission(q):
    choice, confidence, start = q['choice'], q['confidence'], q['start_ms']
    if choice not in ('S', 'F', 'hold', 'abstain'):
        return False
    if choice in ('S', 'F'):
        if type(start) is not int or start < 0:
            return False
    elif start is not None:
        return False
    if confidence is None:
        return choice == 'abstain'
    return type(confidence) is int and 0 <= confidence <= 100


def lineage(vectors, name):
    chain = []
    previous = vectors[name]['given']['after']
    while previous:
        check(previous not in chain and previous in vectors, 'history')
        chain.append(previous)
        previous = vectors[previous]['given']['after']
    return [vectors[k] for k in chain]


def submitted(ticket, issue, query):
    return (ticket.get('issue') == issue == query.get('issue') and ticket.get('verified') is True
            and ticket.get('side') == 'A' and ticket.get('units') == ['a9', 'a10', 'a11', 'a12']
            and ticket.get('span_closed_ms') == [1512000, 1518000]
            and ticket.get('tie') == 'before_decision' and ticket.get('known_ms') == 1512000
            and ticket['fact'] == query['ref']['fact'] and query['question'] == 'FG-01/A/1/S')


def envelope_status(name, vector, history, f):
    """对照样例中的因果顺序。这里只比较合成状态，无实际鉴权或写入。"""
    g, q, r = (vector[k] for k in ('given','request','response'))
    op = q['op']
    rights = f['grants'][g['grant']].get(g['as'], [])
    if not set(RIGHTS[op].split()) <= set(rights):
        return 403, 'DENIED'
    success = [x for x in history if x['response']['status'] < 400]
    owner = [x for x in success if all(x['given'][k] == g[k] for k in ('as','grant'))]
    def has(kind, field, value):
        return any(x['request']['op'] == kind and x['response']['data'].get(field) == value
                   for x in owner)
    if op == 'open' and not has('export_link','handle',q['handle']):
        return 403, 'DENIED'
    if op == 'exercise' and q['target'] != f['blind']['target']:
        return 403, 'DENIED'
    if op in ('submit','reveal') and not has('exercise','challenge',q['challenge']):
        return 403, 'DENIED'
    if op == 'issue_status' or (op == 'apply' and 'issue' in q):
        source = owner if op == 'issue_status' else success
        if not any(x['request']['op'] == 'dispute' and x['response']['data']['issue'] == q['issue']
                   for x in source):
            return 403, 'DENIED'
    if op == 'ask':
        b_question = q['question']==f['opponent']['question']
        if (q.get('side')=='B') != b_question or (q['anchor'] in ('F419','F422')) != b_question:
            return 403, 'DENIED'
        if q['anchor']=='F422' and q['phase']!='process':
            return 403, 'DENIED'
    writes = [x for x in success if x['request']['op'] == 'apply']
    marks = [x['response']['data']['watermark'] for x in writes]
    current = max([1] + marks)
    retired = [x['request']['ref'] for x in writes if x['response']['ref'] != x['request']['ref']]
    # 同键已提交读当前仍有效的结果，不能按新写再次校验锁和旧水位。
    prior = next((x for x in owner if x['request']['request_key'] == q['request_key']), None)
    if prior:
        if any(x['request']['op']=='cancel' and x['request']['target_key']==q['request_key']
               for x in owner):
            return 410, 'CANCELLED'
        if prior['response']['ref'] in retired:
            return 410, 'SOURCE_RETIRED'
        if digest(prior['request']) != digest(q):
            return 409, 'KEY_CONFLICT'
        check(digest(prior['response']) == digest(r), 'replay:' + name)
        return r['status'], r['code']
    if op != 'apply' and q.get('ref') in retired:
        return 410, 'SOURCE_RETIRED'
    if op == 'submit':
        if not valid_submission(q):
            return 422, 'BAD_REQUEST'
        if any(x['request']['op']=='submit' and x['request']['challenge']==q['challenge'] for x in owner):
            return 409, 'ANSWER_LOCKED'
    if op == 'reveal' and not any(x['request']['op']=='submit'
                                 and x['request']['challenge']==q['challenge']
                                 and x['response']['data']['record']==q['record'] for x in owner):
        return 409, 'ANSWER_REQUIRED'
    if op == 'cancel':
        job = next((x for x in owner if x['request']['op']=='ask' and
                    x['request']['request_key']==q['target_key']), None)
        if job is None:
            return 403, 'DENIED'
        if job['response']['code'] != 'RUNNING':
            return 409, 'ALREADY_COMMITTED'
        check(r['data'] == dict(state='cancelled',target_key=q['target_key'],
                                publication='blocked',accounting='reconcile'), 'cancel')
    if op == 'ask':
        if q['ref']['tactic'] == 'incompatible':
            return 409, 'VERSION_CONFLICT'
        if q['intent']=='metric' and q['anchor']!='F503':
            return 422, 'BAD_REQUEST'
        if q['intent']=='explain':
            check(r['ref'] is None and r['data']=={'state':'in_flight'}, 'running')
            return 202, 'RUNNING'
        if g.get('seed'):
            return 200, 'PARTIAL'
    if op == 'simulate':
        df = q['diff']
        if q['parent'] != q['ref']['game']+'/'+q['ref']['fact']:
            return 409, 'VERSION_CONFLICT'
        if q['parent'] == 'FG-01/F1-no-plan':
            if set(df) != {'deadline_ms','inclusive'} or type(df['inclusive']) is not bool:
                return 422, 'BAD_REQUEST'
        elif set(df) not in ({'proposed_ms'},{'release_ms'},{'delivered_ms'}):
            return 422, 'BAD_REQUEST'
        if any(type(t) is not int or t<0 for k,t in df.items() if k!='inclusive'):
            return 422, 'BAD_REQUEST'
        if 'delivered_ms' in df:
            check(q['cut_ms'] == df['delivered_ms'], 'prefix cutoff')
            if q['cut_ms'] < f['base']['route_known_ms']:
                return 422, 'PREFIX_UNAVAILABLE'
    if op == 'dispute':
        return 202, 'PENDING'
    decisions = [x for x in writes if 'issue' in q and x['request'].get('issue') == q['issue']]
    if op == 'issue_status':
        if not decisions:
            return 202, 'PENDING'
        check(r['ref'] == decisions[0]['response']['ref'] and
              r['data'] == decisions[0]['response']['data'], 'issue view')
        return 200, decisions[0]['response']['code']
    if op == 'apply':
        t = f['tickets'][q['ticket']]
        if decisions:
            return 409, 'ISSUE_CLOSED'
        if ('issue' in t or 'issue' in q) and not submitted(t, q.get('issue'), q):
            return 409, 'TICKET_MISMATCH'
        if q['expected_watermark'] != current:
            return 409, 'WATERMARK_CHANGED'
        keep = t['mode'] == 'confirm'
        check(q['ref']['fact']==t['fact'] and r['data']['watermark']==current+int(not keep),
              'watermark')
        check((r['ref']==q['ref']) == keep, 'new fact')
        if 'issue' in t:
            d = r['data']
            check(d['issue']==t['issue'] and d['issue_rev']==2 and d['basis']==t['locator']
                  and d['state']==('upheld' if keep else 'revised'), 'decision')
        return 200, 'OK' if keep else 'PARTIAL'
    return 200, 'OK'


def inspect_envelope(vectors, fixture):
    accepted, rejected = set(), set()
    for name, vector in vectors.items():
        q, r = vector['request'], vector['response']
        history = lineage(vectors, name)
        check(q['wire'] == r['wire'] == '09E-v1' and q['request_key'] == r['request_key'], 'pair')
        check(set(r) == {'wire', 'request_key', 'status', 'code', 'ref', 'data'}, 'envelope')
        status, code = envelope_status(name, vector, history, fixture)
        check((r['status'], r['code']) == (status, code), 'status:' + name)
        if status >= 400:
            rejected.add(q['op'])
            check(r['ref'] is None and r['data'] is None, 'leak')
            continue
        accepted.add(q['op'])
        if q['op'] == 'open':
            check(r['data'] == dict(anchor='F411',source='E08.arrive',arrived_ms=1582000,
                                    block=1,last=True,mode='online_only'), 'export')
        if q['op'] in ('ask','trace','simulate','export_link') and status == 200:
            check(r['ref'] == q['ref'], 'edition')
    check(accepted == rejected == set(RIGHTS), 'operation coverage')
    # 专项 OLD_READ 确实先查过同键，不能只靠来源屏障模拟缓存命中。
    check(any(x['request'] == vectors['OLD_READ']['request'] and x['response']['status']==200
              for x in lineage(vectors,'OLD_READ')), 'cold replay')


def observed_response(start, ready, latest, full_empty):
    inside = ready <= start <= latest
    if full_empty and inside:
        return 'unknown', True
    return ('in_window' if inside else 'outside' if full_empty else 'unknown'), False


def inspect_answers(vectors, f):
    for name, v in vectors.items():
        d = v['response']['data']
        if not d or 'opportunity' not in d:
            continue
        q = v['request']
        seed = v['given'].get('seed')
        b = f['base'].copy()
        if seed in f['seeds']:
            check(f['seeds'][seed]['ref'] == q['ref'], 'seed ref')
            b.update(f['seeds'][seed]['diff'])
        ticket = q.get('ticket', seed if seed=='n' else None)
        if q['op']=='issue_status':
            ticket = next(x['request']['ticket'] for x in lineage(vectors,name)
                          if x['request']['op']=='apply')
        if ticket:
            t = f['tickets'][ticket]
            b.update(t['diff'])
            if t['mode']=='replace' and 'delivered_ms' in t['diff']:
                if not t.get('earliest_verified'):
                    b['delivered_ms'] = None
                else:
                    b['cut_ms'] = b['delivered_ms']
        sim = q['op'] == 'simulate'
        check(d['branch'] == ('simulation' if sim else 'observed') and
              d['parent'] == q.get('parent') and d['diff'] == q.get('diff', {}), 'branch')
        if sim:
            b.update(q['diff'])
            b['cut_ms'] = q['cut_ms']
            if 'deadline_ms' in q['diff']:
                check('E06.a' not in d['refs'] and d['goal_source']=='user_assumption', 'goal source')
                b['goal_ms'] = b['cut_ms']
        needed = [b['delivered_ms'],b['release_ms'],b['route_ready_ms'],b['route_known_ms']]
        if b['goal_ms'] is not None:
            needed.append(b['goal_ms'])
        hard_no = not b['unlocked']
        ready = None if hard_no or None in needed else max(needed)
        end, inc = b['deadline_ms'], b['inclusive']
        raw = None if end is None else end-b['travel_ms']
        slack = None if None in (ready, raw) else raw-ready
        latest = None if raw is None or inc is None else raw-int(not inc)
        if raw is not None and max(t for t in needed if t is not None) > raw-int(inc is False):
            hard_no = True
        opp = ('no' if hard_no else 'unknown' if slack is None or (slack == 0 and inc is None)
               or ready+b['travel_ms'] > b['guarantee_until_ms'] else 'yes')
        start = b.get('proposed_ms', ready) if sim else b['started_ms']
        response, conflict = 'na', False
        if opp=='yes':
            state = b['scan_state'],b['scan_reason']
            if not sim:
                check((d['scan_state'],d['scan_reason'])==state and
                      d['scan_closed_ms']==b['scan_closed_ms'], 'scan')
            full = (state==('KNOWN','EMPTY_COMPLETE') and b['scan_closed_ms']==[ready,latest] and
                    b['coverage_closed_ms'][0] <= ready and b['coverage_closed_ms'][1] >= latest)
            if sim:
                response = 'in_window' if ready <= start <= latest else 'outside'
            else:
                response, conflict = observed_response(start, ready, latest, full)
                if conflict:
                    check(d.get('scan_conflict') is True and d['started_ms'] is None and
                          d['candidate_start']==dict(at_ms=start,locator='E08/start'), 'scan conflict')
            if response=='unknown' and not conflict:
                check(d['outside_start_ms']==d['started_ms']==start and
                      'window_scan' in d['gaps'], 'scan gap')
            if response=='outside' and not sim:
                check('E08.scan' in d['refs'], 'empty proof')
        projected = start + b['travel_ms'] if sim else None
        expected = dict(ready_ms=ready, latest_ms=latest, slack_ms=slack, opportunity=opp,
                        response=response, cut_ms=b['cut_ms'], arrived_ms=None if sim else b['arrived_ms'],
                        breach_ms=None if sim else b['breach_ms'],
                        window_counts=None if sim else [int(response=='in_window'),int(response not in ('na','unknown'))],
                        projected_ms=projected, projected_delta_ms=projected-end if sim else None,
                        arrival_delta_ms=None if sim or end is None else b['arrived_ms']-end,
                        breach_delta_ms=None if sim else b['arrived_ms']-b['breach_ms'])
        for key, value in expected.items():
            check(type(d[key]) is type(value) and d[key] == value, 'value:' + name + '.' + key)
        if sim and 'deadline_ms' in q['diff'] and opp=='yes':
            safe = min(latest, b['guarantee_until_ms'] - b['travel_ms'])
            check(d['window_closed_ms']==[ready, safe] and
                  d['possible_window_closed_ms']==[ready, latest], 'safe window')
        check(('post_deadline_passage' in d['gaps']) == (sim and projected>b['guarantee_until_ms']), 'guarantee')
        if ticket in ('w', 'x'):
            check(not any(k.startswith('E06.d') for k in d['refs']) and
                  'earliest_delivery' in d['gaps'] and d['ready_ms'] is None, 'retired')
        if ticket == 'n':
            check('E06.a' not in d['refs'] and 'plan' in d['gaps'], 'plan')
        if sim:
            check(all(x.startswith('E06.') for x in d['refs']), 'sim refs')
        check(d['semantic'] == d['review'] == 'not_run', 'fake receipt')

def inspect_other_questions(e):
    v = e['vectors']
    f = e['fixture']
    q = v['ASK_B']['request']
    prefix = v['ASK_B']['response']['data']
    opponent = f['opponent']
    check(q['phase']=='prefix' and q['anchor']=='F419' and q['question']==opponent['question']
          and q['cut_ms']==prefix['cut_ms']==1496000 and prefix['side']==q['side']=='B', 'B seat')
    check(set(prefix)==set('kind side cut_ms task_root branch units separate_escort saw_reserve_ms '
                           'free_ms options refs gaps decision semantic review'.split())
          and prefix['refs']==['E07.scout','E07.free'] and 'opponent_deadline' in prefix['gaps']
          and not any(t in json.dumps(prefix,ensure_ascii=False)
                      for t in ('1560000','26:00','已拦截','实际到达','E06.','E09.')), 'B prefix')
    check(all(prefix[field]==opponent[field] for field in
              ('task_root','units','separate_escort','saw_reserve_ms','free_ms'))
          and len(set(prefix['units']))==3
          and not set(prefix['units']) & set(prefix['separate_escort'])
          and {row['action'] for row in prefix['options']}=={'crossing','escort'}, 'B options')
    effect = v['ASK_B_EFFECT']['response']['data']
    block, pressure = opponent['block_span_ms'], opponent['pressure_span_ms']
    check(effect['lead_ms']==pressure[0]-block[0] and effect['overlap_ms']==max(
        0,min(block[1],pressure[1])-max(block[0],pressure[0])), 'B times')
    check(effect['interception']=='unproven' and effect['observed_route']==f['base']['start_route']
          and {'E08.query','E06.c','E08.start'} <= set(effect['refs']), 'B effect')
    # 原路线保证例外仅用于反证。在假设近路持续畅通时，已过目标仍可与正面攻击重叠。
    check(f['base']['delivered_ms']+f['base']['near_ms'] < block[0] < pressure[0], 'B counter')
    metric = v['ASK_METRIC']['response']['data']
    parts = metric['parts']
    for item in parts:
        raw = f['measure_source']['E03.'+item['subject']]
        check(item['busy']==raw['busy'][1]-raw['busy'][0] and
              item['eligible']==raw['coverage'][1]-raw['coverage'][0], 'metric part')
    check(metric['numerator']==sum(row['busy'] for row in parts) and
          metric['denominator']==sum(row['eligible'] for row in parts)>0 and
          metric['numerator']*100==metric['percent']*metric['denominator'], 'metric')


def inspect_model(e):
    m = e['model_example']
    p, r = m['packet'], m['reply']
    card = e['vectors']['BLIND']['response']['data']['card']
    check(p['evidence'] == card['cues'] and 'seen_ms' not in p['evidence'][-1], 'visibility')
    check(not any(x in json.dumps([card, p]) for x in
                  ('seen_ms', 'E07', 'E08', 'E09', '1534000', '1536000', '1540000', '1582000')), 'future')
    check(set(card)=={'seat','cut_ms','cues','question'} and card['seat']=='玩家一'
          and card['cut_ms']==1512000 and
          card['question']=='若交接优先，走哪条路，何时应出发，何时应改判？', 'blind question')
    registry=e['fixture']['registry']
    check(registry['west_duty']=='guard' and registry['risk_party']=='B'
          and registry['near_via']=='F' and registry['outer_via']=='S'
          and '西坡四骑正在警戒' in p['evidence'][2]['text']
          and '玩家二的三骑' in p['evidence'][3]['text']
          and '近路经渡口' in p['evidence'][1]['text']
          and '南外路绕开渡口' in p['evidence'][1]['text'], 'semantic premise')
    # 核对本题已人工逐字复核的输入与示范回复。换题或换词须重新审义。
    check(digest(p)=='f5cc4a122af61659cc69c88b1dace26ad97969c816f752efcf53cd0cccf17369'
          and digest(r)=='d987c3b07d87cb3986ee91ae20ab0dc2b447e59f279d110c62791b357c5a1516',
          'approved example')
    check(p['head']['evidence_sha256'] == digest(p['evidence']) and
          m['adapter']['raw_sha256'] == digest(r), 'digest')
    check(m['adapter']['simulation'] and m['adapter']['send_key'] is None
          and m['expected']['actual_calls'] == 0 and not m['expected']['semantic_complete'], 'receipt')
    check(all(r[k] == p['head'][k] for k in ('packet','request_token')), 'packet')
    item, answer = p['items'][0], r['answers'][0]
    check(len(p['items']) == len(r['answers']) == 1 and
          all(item[k] == answer[k] for k in ('item_id', 'target')) and
          answer['question_rev'] == p['head']['question_rev'], 'item')
    check(set(answer['support'] + answer['contrary']) <= set(item['refs']) ==
          {x['id'] for x in p['evidence']} and answer['type'] in item['allow'], 'refs')


def mock_attempt(a):
    events = a['events']
    check(all(0 <= x['elapsed_ms'] <= a['deadline_elapsed_ms'] and
              1 <= x['attempt'] <= a['attempt_limit'] for x in events), 'attempt limit')
    check(len({x['token'] for x in events}) == 1, 'token')
    sent, valid, blocked = 0, set(), False
    for item in events:
        event = item['event']
        if event == 'timeout_unknown':
            blocked = True
        if event == 'confirmed_not_accepted':
            blocked = False
        if event == 'mock_dispatch':
            check(not blocked, 'unknown retry')
            sent += 1
        if event == 'mock_valid':
            valid.add(item['token'])
    return dict(mock_dispatches=sent, unique_mock_answers=len(valid), accepted_real_answers=0, real_cost=None)


def inspect_account(a):
    free = a['cap'] - a['settled_net'] - a['held']
    check(a['deny'] > free >= a['reserve'], 'cap')
    estimated = sum(x*y for x, y in zip(a['usage_k'], a['rate_per_k'])) + a['extras']
    after = free - a['actual']
    entries = dict([('r1', a['reversal'])] * 2)
    check(a['expected'] == dict(initial=free, after_reserve=free-a['reserve'], estimate=estimated,
                                after_settle=after, after_reversal=after+a['reversal'],
                                after_duplicate=after+sum(entries.values())), 'ledger')
    samples = sorted(a['latency_fixture_ms'])
    for p in (50, 95):
        check(samples[ceil(p*len(samples)/100)-1] == a[f'expected_p{p}_ms'], 'quantile')


def verify(e):
    inspect_envelope(e['vectors'], e['fixture'])
    inspect_answers(e['vectors'], e['fixture'])
    inspect_other_questions(e)
    inspect_model(e)
    a = e['attempt_example']
    check(mock_attempt(a) == a['expected'], 'mock')
    inspect_account(e['account_example'])


if __name__ == '__main__':
    e = json.loads((ROOT/'09E-v1.json').read_text(encoding='utf-8'), object_pairs_hook=unique)
    verify(e)
    verify(dict(e, vectors=dict(reversed(list(e['vectors'].items())))))
    check(observed_response(1518000,1512000,1518000,True)==('unknown',True), 'scan conflict')
    check(observed_response(1518000,1512000,1518000,False)==('in_window',False), 'positive hit')
    check(valid_submission(e['vectors']['ABSTAIN']['request']), 'abstain')
    later = deepcopy(e)
    example = later['vectors']['SIM_DEADLINE']
    example['request']['diff']['deadline_ms'] = 1590000
    example['response']['data']['diff']['deadline_ms'] = 1590000
    example['response']['data'].update(latest_ms=1548000, slack_ms=36000,
                                       projected_delta_ms=-36000, possible_window_closed_ms=[1512000,1548000])
    verify(later)
    print('向量倒序、空信心弃答与延后期限保证窗符合')
    print('合成报文', len(e['vectors']), '有正反例的操作', len(RIGHTS), '无实调')
    for path, value, reason in (
        ('vectors.DENY.response.data', {'count':0}, 'leak'),
        ('vectors.READ_NEW.request.handle', 'x1', 'status:READ_NEW'),
        ('vectors.SUBMIT.request.confidence', None, 'status:SUBMIT'),
        ('vectors.ABSTAIN.request.confidence', False, 'status:ABSTAIN'),
        ('vectors.SIM_START.response.data.breach_ms', 1570000, 'value:SIM_START.breach_ms'),
        ('vectors.WITHDRAW_FULL.response.data.refs', ['E06.d'], 'retired'),
        ('vectors.REPLAY_SUBMIT.response.status', 409, 'replay:REPLAY_SUBMIT'),
        ('vectors.REPLAY_WITHDRAW.response.status', 409, 'replay:REPLAY_WITHDRAW'),
        ('vectors.REPLAY_RESTORE.response.status', 409, 'replay:REPLAY_RESTORE'),
        ('vectors.WITHDRAW.given.after', None, 'cold replay'),
        ('fixture.tickets.l.earliest_verified', False, 'value:LATE_PROOF.ready_ms'),
        ('vectors.BLIND.response.data.card.question', '败局如何换防？', 'blind question'),
        ('vectors.ABSTAIN.request.challenge', 'unsigned', 'status:ABSTAIN'),
        ('fixture.registry.west_duty', 'standby', 'semantic premise'),
        ('vectors.ISSUE_VIEW.response.data.state', 'upheld', 'issue view'),
        ('vectors.ASK_B.response.data.deadline_ms', 1560000, 'B prefix'),
        ('vectors.ASK_B_EFFECT.response.data.interception', 'confirmed', 'B effect'),
        ('vectors.ASK_METRIC.response.data.denominator', 180000, 'metric'),
        ('vectors.CANCEL.response.data.publication', 'completed', 'cancel'),
        ('vectors.SCAN_AMBIGUOUS.response.data.response', 'outside', 'value:SCAN_AMBIGUOUS.response'),
        ('vectors.SIM_DEADLINE.response.data.refs', ['E06.a'], 'goal source'),
        ('vectors.LATE_GOAL.response.data.opportunity', 'yes', 'value:LATE_GOAL.opportunity'),
        ('vectors.MISSING_ENDPOINT.response.data.opportunity', 'unknown', 'value:MISSING_ENDPOINT.opportunity'),
        ('model_example.packet.head.extra', '1534000', 'future'),
        ('model_example.expected.semantic_complete', True, 'receipt'),
        ('account_example.expected.estimate', 15, 'ledger'),
        ('attempt_example.events', [row for row in e['attempt_example']['events']
                                    if row['event'] != 'confirmed_not_accepted'], 'unknown retry'),
    ):
        clone = deepcopy(e)
        target = clone
        *keys, leaf = path.split('.')
        for key in keys:
            target = target[key]
        target[leaf] = value
        try:
            verify(clone)
        except ValueError as error:
            check(str(error) == reason, str(error))
            print('拒绝', reason)
        else:
            raise ValueError('未拒绝 ' + path)
    refused = deepcopy(e['attempt_example'])
    refused['events'][-2]['event'] = 'refusal'
    check(mock_attempt(refused)['unique_mock_answers'] == 0, 'refusal')
    print('拒答留空，账例、延迟和已知接收状态重试核对完成')
