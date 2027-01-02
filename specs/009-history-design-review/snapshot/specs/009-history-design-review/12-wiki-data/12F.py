"""009 r1 12F. Finite, independent classroom requests. No writes, service or model."""
import csv
import json
import re
import runpy
from secrets import token_urlsafe
from copy import deepcopy
from functools import lru_cache
from pathlib import Path
from weakref import WeakKeyDictionary

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
W = BASE / 'outputs/design-pilot/kpx-01/12/0002/out'
OPS = ('wiki', 'diff', 'match', 'graph', 'review', 'war')
DIRECTORIES = ('both_complete_no_predecessor', 'both_complete_no_successor',
               'right_incomplete', 'lineage_unproven', 'same_lineage_rename',
               'denied_left_catalog', 'both_complete_codes_new_old_u1')
RECOVER = 'new_authorized_session_same_valid_snapshot'
REVOKE = 'revoke_object_and_change_epoch'
RESTORE = 'authorized_same_proof_restored'
FOCUS = 'decision.slack_ms'
TIMES = ('ready', 'formation', 'choice35')
MATCH = {'id': 'FG-01', 'ready_ms': 1512000}
D = '/query/deadline_ms'
ROUTE_MAX = 2**63-1


@lru_cache(None)
def lesson(letter):
    return runpy.run_path(str(HERE / f'12{letter}.py'))


def published(snapshot, key, *, epoch=7, purpose='wiki', ref19=None, event=None, use_at=None):
    """受信任课堂内部读 E 的当前快照。不能把此结构当成读者响应。"""
    item = snapshot['items'].get(key)
    if (not item or purpose != snapshot['purpose'] or purpose not in ('wiki', 'analysis')
            or not nat(snapshot.get('epoch'), 7)):
        return {'status': 'unavailable'}
    # 显式定位按点查处理。新发布的同名键不能证明旧记录仍有权。
    if (ref19 is not None and ref19 != item.get('ref19')
            or event is not None and event != item.get('event')):
        return {'status': 'unavailable'}
    try:
        checks = lesson('E')['allowed'](snapshot,key,use_at)
    except (TypeError, ValueError, KeyError):
        checks = False
    if not checks:
        return {'status': 'unavailable'}
    if type(epoch) is not int or snapshot['epoch'] != epoch:
        return {'status': 'refresh_scope'}
    return {'status': 'ok', 'item': deepcopy(item)}


def check(cond):
    if not cond:
        raise ValueError('invalid_request')


def unique(pairs):
    obj = dict(pairs)
    check(len(pairs) == len(obj))
    return obj


def load(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def stable(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False)


def ref(kind, uid, revision=1):
    return dict(kind=kind, id=uid, revision=revision)


def quantity(value, unit='ms'):
    return dict(value=value, unit=unit, step=1)


def keys(obj, fields):
    check(type(obj) is dict and set(obj) == set(fields.split()))


def name(s):
    return type(s) is str and bool(s.strip())


def nat(n, minimum=0):
    return type(n) is int and n >= minimum


@lru_cache(None)
def kinds():
    docs = BASE / 'docs/architecture/entities'
    return {kind for p in docs.glob('[01][0-9]-*.md')
            for kind in re.findall(r'^## [^\n]+ · ([A-Za-z0-9]+)\s*$', p.read_text(encoding='utf-8'), re.M)}


def reference(obj, kind=None):
    keys(obj, 'kind id revision')
    check(name(obj['id']) and nat(obj['revision'], 1) and obj['kind'] in kinds())
    if kind:
        check(obj['kind'] == kind)


def scope(i, observed=False, raw=False):
    s = dict(build=ref('GameBuild', f'G{i}'), ruleset=ref('Ruleset', f'standard{i}'),
             data=ref('Recording', f'book{i}'), event=ref('Release', f'pub{i}'),
             config_sha256=str(i)*64, source=ref('Recording', f'layout{i}'),
             source_kind='导出', source_sha256='ab'[i-1]*64, perspective='catalog',
             track='rules', reveal='public', material_class='synthetic', read_mode='current')
    if observed:
        s.update(source=ref('Recording', 'fg1'), source_sha256='c'*64, perspective='seat1',
                 track='observed', reveal='blind', match_id=MATCH['id'],
                 cutoff_ms=MATCH['ready_ms'], at_ms=MATCH['ready_ms'])
        if not raw:
            s.update(subject=ref('GameObject', 'lead'), generation=2, map=ref('MatchMap', 'map1'))
    return s


def comeback(op, anchor):
    if op in ('wiki', 'diff', 'graph'):
        return dict(module='graph' if op == 'graph' else 'wiki', ref=anchor, query='外路',
                    filters=dict(type='GameRule'), sort='code,ref', last=None,
                    field='requires' if op == 'graph' else 'duration', scroll=8)
    lead = ref('GameObject', 'lead')
    return dict(module='war' if op == 'war' else 'match', ref=anchor if op == 'war' else lead,
                at_ms=MATCH['ready_ms'], generation=2, map=ref('MatchMap','map1'),
                coord='cell', camera=[12,7,2], selection=[lead], tab='route',
                field={'match': FOCUS, 'review': 'route', 'war': 'base_slack'}[op])


COMBINATION=('build','ruleset','data','event','config_sha256')


def deep_refs(node):
    if type(node) is list:
        for child in node:
            deep_refs(child)
    elif type(node) is dict:
        if 'kind' in node or 'revision' in node:
            reference(node)
        else:
            for child in node.values():
                deep_refs(child)


def amounts(obj):
    keys(obj,'food gold')
    check(nat(obj['food']) and nat(obj['gold']))


def study_input(c,resume):
    keys(c,'scenario_mode actor at_ms state')
    check(nat(c['at_ms']))
    if c['actor'] is not None or resume:
        reference(c['actor'],'Civilization')
    t=c['state']
    keys(t,'food gold completed deadline_ms facilities'+(' running' if resume else ''))
    check(nat(t['deadline_ms']) or (not resume and t['deadline_ms'] is None))
    check(nat(t['food']) and nat(t['gold']) and type(t['completed']) is list)
    for tech in t['completed']:
        reference(tech,'Technology')
    check(len({stable(obj) for obj in t['completed']})==len(t['completed']))
    seats=t['facilities']
    check(type(seats) is list and len(seats) in (1,2))
    for f in seats:
        keys(f,'slot type free_ms')
        reference(f['type'],'BuildingType')
        check(nat(f['slot'],1) and f['slot']<=len(seats))
        if resume:
            check(stable(f['free_ms'])==stable(None if f['slot']==1 else 0))
        else:
            check(nat(f['free_ms']))
    check(len(set(f['slot'] for f in seats))==len(seats))
    if resume:
        r=t['running']
        keys(r,'task generation technology slot paid progress_ms checked_ms')
        reference(r['technology'],'Technology')
        amounts(r['paid'])
        check(name(r['task']) and nat(r['generation'],1) and nat(r['slot'],1))
        check(nat(r['checked_ms']) and r['checked_ms']==c['at_ms'])
        p=r['progress_ms']
        check(p is None or nat(p) and p <= min(c['at_ms'],11999))
        check(r['slot']==1 and not t['completed'] and r['paid']==dict(food=40,gold=0))


def evaluate_shape(q,legacy):
    keys(q,'mode field context')
    f,c=q['field'],q['context']
    check(q['mode']=='evaluate' and c['scenario_mode']=='hypothetical')
    if f in ('research.resume','research.route'):
        check(not (legacy and f=='research.resume'))
        study_input(c,f=='research.resume')
    elif f=='stats.compare':
        lesson('B')['validate_comparison'](c)
    else:
        keys(c,'scenario_mode actor target at_ms state')
        reference(c['actor'],'UnitType')
        check(nat(c['at_ms']))
        t=c['state']
        if f=='hit.hp':
            keys(t,'tech hits effective_ms')
            reference(t['tech'],'Technology')
            check(nat(t['hits']) and (t['effective_ms'] is None or nat(t['effective_ms'])))
            if c['target'] is not None:
                reference(c['target'])
                check(c['target']['kind'] in ('UnitType','BuildingType'))
        else:
            check(f=='route.travel_ms' and c['at_ms']<=ROUTE_MAX)
            keys(t,'route terrain clear party same_speed')
            reference(c['target'],'Map')
            if t['terrain'] is not None:
                reference(t['terrain'],'TerrainType')
            check(t['route'] in ('outer','short') and (t['party'] is None or nat(t['party'])))
            check(all(t[k] is None or type(t[k]) is bool for k in ('clear','same_speed')))


def return_shape(r):
    loc=r['return_to']
    if loc is None:
        return
    op=r['op']
    template=comeback(op,r['ref'])
    check(type(loc) is dict and set(loc)==set(template))
    reference(loc['ref'])
    check(loc['module']==template['module'] and name(loc['field']))
    if 'scroll' in loc:
        check(name(loc['query']) and loc['last'] is None and nat(loc['scroll']))
        keys(loc['filters'],'type')
        check(loc['filters']['type'] in kinds() or loc['filters']['type'] is None)
        check(loc['sort']=='code,ref')
    else:
        reference(loc['map'],'MatchMap')
        check(nat(loc['at_ms']) and nat(loc['generation'],1) and loc['coord']=='cell')
        check(type(loc['camera']) is list and len(loc['camera'])==3 and
              all(nat(x) for x in loc['camera']) and loc['camera'][2]>0)
        check(type(loc['selection']) is list and name(loc['tab']))
        for item in loc['selection']:
            reference(item,'GameObject')


def shape(r, legacy):
    """课堂服务声明的操作子集。结构、显式引用、版本匹配依次检查。"""
    deep_refs(r)
    keys(r, 'schema request op ref scopes purpose language reader epoch query sort page_size cursor return_to')
    check(nat(r['schema']) and r['schema'] == 1 and nat(r['epoch']))
    check(all(name(r[k]) for k in ('request','purpose','reader','language')))
    op, q = r['op'], r['query']
    check(op in OPS and type(q) is dict and r['sort'] == 'code,ref')
    check(nat(r['page_size'], 1) and r['page_size'] <= 100)
    check(r['cursor'] is None or name(r['cursor']))
    mode = q.get('mode')
    if op == 'wiki' and mode == 'search':
        check(r['ref'] is None)
    else:
        reference(r['ref'])
    check(type(r['scopes']) is list and len(r['scopes']) == (2 if op in ('war','diff') else 1))
    for side,s in enumerate(r['scopes']):
        observed = op in ('match','review','war') and side == 0
        raw = observed and mode == 'raw'
        check(type(s) is dict and s.keys() == scope(1, observed, raw).keys())
        check(s['read_mode'] in ('current','historical'))
        absent=[s[k] is None for k in COMBINATION]
        check(not any(absent) or all(absent))
        if not any(absent):
            for k,t in zip(COMBINATION,('GameBuild','Ruleset','Recording','Release')):
                reference(s[k],t)
            check(re.fullmatch('[a-f0-9]{64}',s['config_sha256']))
        reference(s['source'],'Recording')
        check(re.fullmatch('[a-f0-9]{64}',s['source_sha256']))
        check(all(name(s[k]) for k in ('source_kind','perspective','track','reveal','material_class')))
        if observed:
            check(name(s['match_id']))
            check(nat(s['cutoff_ms']) and nat(s['at_ms']) and s['at_ms'] <= s['cutoff_ms'])
            if not raw:
                reference(s['subject'],'GameObject')
                reference(s['map'],'MatchMap')
                check(nat(s['generation'],1))
    return_shape(r)
    if op == 'wiki':
        if mode=='return':
            keys(q,'mode key')
            reference(r['ref'],'GameRule')
            check(name(q['key']) and r['return_to'] is None)
        elif mode in ('search','entry'):
            field=q.get('field')
            keys(q, 'mode term type examples'+(' field' if mode=='entry' else '')
                 +(' setting' if field=='map.options' else ''))
            check(name(q['term']) and type(q['examples']) is bool)
            if mode=='search':
                check(not q['examples'] and (q['type'] is None or q['type'] in kinds()))
            else:
                check(q['type']==r['ref']['kind'] and field in ('duration','definition','map.options'))
                if field=='map.options':
                    check(q['type']=='Map' and lesson('A')['map_setting'](q['setting']))
                if field!='duration':
                    check(not q['examples'])
                else:
                    check(q['type']=='GameRule')
        else:
            evaluate_shape(q, legacy)
    elif op == 'diff':
        if mode == 'catalog':
            keys(q,'mode type focus right')
            check(q['type'] == 'UnitType')
            reference(q['right'],'Recording')
            if q['focus'] is not None:
                keys(q['focus'],'member side')
                reference(q['focus']['member'], q['type'])
                check(nat(q['focus']['side']) and q['focus']['side'] <= 1)
        else:
            keys(q,'mode right field unit')
            check(mode == 'endpoints' and q['field'] in ('outer_u','base_stats.hp') and name(q['unit']))
            reference(q['right'],'GameRule' if q['field']=='outer_u' else 'UnitType')
    elif op == 'match':
        if mode=='case':
            keys(q,'mode origin association rule')
            reference(r['ref'],'Case')
            reference(q['rule'],'GameRule')
            check(name(q['origin']) and name(q['association']))
        elif mode == 'raw':
            keys(q, 'mode field track_ref')
            check(q['field'] == 'outer_u')
            reference(q['track_ref'],'DataTrack')
        else:
            suffix = {'facts':'','options':' deadline_ms','joined':' deadline_ms tactic'}[mode]
            keys(q, 'mode fact field' + suffix)
            check(q['field'] == ('duration' if mode == 'facts' else FOCUS))
            reference(q['fact'],'FactRevision')
            if q.get('tactic') is not None:
                reference(q['tactic'], 'AssessmentRevision')
    elif op == 'graph':
        keys(q, 'axis direction relations depth')
        check(q['axis'] == 'K3' and q['direction'] in ('out','in') and nat(q['depth'],1))
        check(q['depth'] == 1 and type(q['relations']) is list and q['relations']
              and set(q['relations']) <= {'requires','counter'})
    elif op == 'review':
        keys(q, 'freeze question deadline_ms')
        check(name(q['question']))
        reference(q['freeze'], 'DecisionContext')
    else:
        keys(q, 'mode opponents branch replace deadline_ms')
        check(mode in ('fields_only', 'ruleset') and q['opponents'] == [])
        reference(q['branch'],'Scenario')
        check(type(q['replace']) is list and len(q['replace']) == 1)
        keys(q['replace'][0],'field from to')
        t = 'GameRule' if mode == 'fields_only' else 'Recording'
        for k in ('from','to'):
            reference(q['replace'][0][k], t)
        check(q['replace'][0]['field'] == ('outer_u' if mode == 'fields_only' else 'bundle'))
    if 'deadline_ms' in q:
        check(nat(q['deadline_ms']) and q['deadline_ms']<=ROUTE_MAX)


def uncertain(s):
    return all(s[k] is None for k in COMBINATION)


def denied_terms(given):
    return {'hidden_tech':[('Technology','t1',1)],
            'alias_revoked':[('Relation','outerAlias',1),('Relation','rename',1)]}.get(given,[])


def mode_of(s):
    return 'custom' if s['ruleset']==ref('Ruleset','custom1') else 'standard'


def map_scope():
    return dict(scope(1),ruleset=ref('Ruleset','custom1'),data=ref('Recording','bookC1'),
                event=ref('Release','pubC1'),config_sha256='3'*64,
                source=ref('Recording','layoutC1'),source_sha256='d'*64)


def map_scenario(given):
    if given in ('base','map_food_missing',RECOVER,RESTORE):
        return given
    if given in ('','current_changed','right_changed','history_denied','revoke_right',
                 'alias_revoked','hidden_tech','rename_G2','build_missing','raw_code_missing'
                 ) or given in lesson('A')['NAME_CASES']:
        return 'base'
    return None


def map_request(member='coast1',mode='standard',players=2,option=None):
    r=deepcopy(load(W/'requests.json')[0]['request'])
    setting=dict(mode=mode,players=players,option=option)
    return dict(r,request='map1',ref=ref('Map',member),return_to=None,
                scopes=[map_scope() if mode=='custom' else scope(1)],
                query=dict(mode='entry',field='map.options',type='Map',term='海岸',
                           setting=setting,examples=False))


def name_entry(term='斥候'):
    member=ref('UnitType','u2')
    back=dict(comeback('wiki',member),query=term,filters={'type':'UnitType'},field='definition')
    return dict(map_request(),request='word2',ref=member,scopes=[scope(2)],return_to=back,
                query=dict(mode='entry',term=term,type='UnitType',field='definition',examples=False))


def term_pair_request():
    r=deepcopy(load(W/'requests.json')[1]['request'])
    return dict(r,request='names',ref=ref('UnitType','u1'),return_to=None,
                query=dict(mode='endpoints',right=ref('UnitType','u2'),field='base_stats.hp',unit='hp'))


def valid_context(member,q):
    f,c=q['field'],q['context']
    t=c['state']
    if f=='stats.compare':
        return member==c['actor'] and lesson('B')['comparison_members'](c)
    if f=='hit.hp':
        return (member==c['actor']==ref('UnitType','archer') and
                c['target'] in (None,ref('BuildingType','target'),ref('UnitType','target')) and
                t['tech']==ref('Technology','attack'))
    if f=='route.travel_ms':
        return (member==ref('GameRule',t['route']+'1') and c['actor']==ref('UnitType','courier')
                and c['target']==ref('Map','drill') and t['terrain'] in (None,ref('TerrainType','road')))
    if (member!=ref('Technology','goal') or
            any(x['type']!=ref('BuildingType','lab') for x in t['facilities']) or
            any(x not in [ref('Technology',i) for i in 'ABCD'] for x in t['completed'])):
        return False
    if f=='research.resume':
        job=t['running']
        return (c['actor']==ref('Civilization','a') and job['task']=='drill-a'
                and job['generation']==1 and job['technology']==ref('Technology','A'))
    return c['actor'] in (None,ref('Civilization','a'),ref('Civilization','b'))



def source_side(s,op,mode,index):
    """原件 Ref 确定本侧授权登记簿，发布五项和预期摘要不决定谁在登记簿里。"""
    if op=='wiki' and mode in ('search','entry'):
        catalog=[scope(1),scope(2),map_scope()]
    elif index==1:
        catalog=[scope(2)]
    elif op in ('match','review','war'):
        catalog=[scope(1,True,mode=='raw')]
    else:
        catalog=[scope(1)]
    return next((item for item in catalog if item['source']==s['source']),None)


def name_input(a,given):
    # 只取本次冻结的有权目录。多步取证共用原件，事件按实查顺序追加。
    if a.name_book is None:
        a.name_book=lesson('A')['name_fixture'](given)
    scan=a.reads.setdefault('name_scan',dict(conditions=given,events=[]))
    return a.name_book,scan


def name_read(call,scan,consumer,*args,**kwargs):
    start=len(scan['events'])
    result=call(*args,scan=scan,**kwargs)
    scan.setdefault('uses',[]).append(dict(consumer=consumer,start=start,end=len(scan['events'])))
    return result


def fixed_read(a,given,consumer,op,*args,**kwargs):
    # 原局固定登记与面向读者的词条分开核验，共用本次取得的整册。
    if a.name_book is None:
        a.name_book=lesson('A')['name_fixture'](given)
    scan=a.reads.setdefault('layout_scan',dict(conditions=given,events=[]))
    begin=len(scan['events'])
    try:
        result=lesson('A')[op](*args,raw=a.name_book,scan=scan,**kwargs)
    except ValueError as error:
        # A 的旧数值入口遇到无可用值会抛出与本次实读一致的业务状态。
        if (op not in ('layout','route') or len(scan['events'])==begin or
                str(error) not in ('unavailable','unverified','conflict') or
                scan['events'][begin]['status']!=str(error)):
            raise
        result=None
    event=scan['events'][begin]
    check(event['op']==op)
    scan.setdefault('uses',[]).append(dict(consumer=consumer,start=begin,end=len(scan['events'])))
    return event['status'],result


def layout_issue(a):
    # 同件规则残缺时保留独立端值。布局未核时不借预设恢复原距。
    scan=a.reads['layout_scan']
    begin=scan['uses'][-1]['start']
    source=scan['events'][begin]
    if source['op']!='route' or source['decision'].get('reason')!='rules':
        return 'layout',None
    fields=source['decision']['issues']
    gap='speed' if (len(fields)==1 and fields[0]['field']=='rules.speed_u_per_s'
                    and fields[0]['status']=='unverified') else 'rules'
    detail=scan['events'][begin+1]
    check(detail['op']=='layout' and detail['status']=='ok')
    distance,=[e['value'] for k,e in detail['reads'].items() if k.startswith('/layouts/')]
    return gap,quantity(distance,detail['reads']['/unit']['value'])


def diagnoses(a,status,data):
    # 只采纳每一次真实读取的外层结论，子事件中重复出现的同一原因不再另计。
    scan=a.reads.get('layout_scan')
    if status not in ('unverified','conflict'):
        return status
    issues=[]
    clock_read=a.reads.get('readiness',{})
    clock=clock_read.get('issues',[])
    for use in scan['uses'] if scan else ():
        event=scan['events'][use['start']]
        if event['op']=='pair' and event['selector'].get('proven') is False:
            continue
        issues.extend(event['decision']['issues'])
    # 缺值、截止前未知、未获全队记录一律只说本视图未证。并有独立异常时给相同处置。
    if clock_read.get('status')=='unverified' and all(
            c['field']=='FG-01.match.ready_ms' for c in clock):
        clock=[dict(field='FG-01.match.ready_ms',source='/match/ready_ms',
                    status='unverified')] if issues else []
    if not issues and not clock:
        return status
    fields={}
    for item in issues:
        field='.'.join(item[k] for k in ('build','road','field'))
        fields.setdefault((field,item['status']),set()).add(item['source'])
    if issues:
        scan['issues']=deepcopy(issues)
    for issue in clock:
        fields[(issue['field'],issue['status'])]={issue['source']}
    data['items']=[dict(field=k,status=v,gaps=sorted(roots)) for (k,v),roots in sorted(fields.items())]
    gap=data.get('gap')
    labels=gap if type(gap) is list else [gap]
    if len(issues)>1 and all(x['field'].startswith('rules.') for x in issues):
        labels=sorted({x['field'] for x in issues})+[v for v in labels if v not in ('speed','rules')]
    if len(labels)>1:
        data['gap']=labels
    if any(x['status']=='conflict' for x in issues):
        return 'conflict'
    return status


def explicit_layout(a,given):
    r=a.r
    q=r['query']
    mode=q.get('mode')
    selected=[]
    if r['op']=='wiki' and (q.get('field') in ('duration','route.travel_ms')):
        road=q['context']['state']['route'] if mode=='evaluate' else 'outer'
        selected=[('G1',road,r['ref'])]
    elif r['op']=='diff' and q.get('field')=='outer_u':
        selected=[('G1','outer',r['ref']),('G2','outer',q['right'])]
    elif r['op']=='war' and mode=='fields_only':
        x=q['replace'][0]
        selected=[('G1','outer',x['from']),('G2','outer',x['to'])]
    for build,road,member in selected:
        status,actual=fixed_read(a,given,'explicit','member',build,road)
        if status!='ok' or member!=actual:
            return False
    return True


def readable_word(registered,term,kind,language,given,a,consumer):
    raw,scan=name_input(a,given)
    return name_read(lesson('A')['search'],scan,consumer,registered['build']['id'],term,kind,language=language,
                                 revoked=denied_terms(given),mode=mode_of(registered),
                                 raw=raw)


def access(r, given, *, answer=None):
    if answer is None:
        answer=Answer(r)
    op,q,scopes = r['op'],r['query'],r['scopes']
    m,method = q.get('mode'),q.get('field')
    if isinstance(given,str) and given.startswith('name_') and given not in lesson('A')['NAME_CASES']:
        return 'unavailable'
    if (given in (REVOKE,'denied_left_catalog','expired_rights')
            or given=='revoke_left' or given=='revoke_right' and len(scopes)==2
            or given=='history_denied' and any(s['read_mode']=='historical' for s in scopes)
            or r['reader'] not in ('session-A','session-B','session-C') or r['purpose']!=op):
        return 'unavailable'
    if ((method=='stats.compare' and given in ('stats_revoked','stats_hit_revoked'))
            or method=='map.options' and map_scenario(given) is None):
        return 'unavailable'
    registers=[source_side(s,op,m,i) for i,s in enumerate(scopes)]
    if any(item is None for item in registers):
        return 'unavailable'
    for s in scopes:
        if not uncertain(s):
            choices=[scope(1),scope(2),map_scope()]
            if any(s[k] not in [t[k] for t in choices] for k in ('build','data','ruleset')):
                return 'unavailable'
            if s['read_mode']=='historical' and s['event'] not in [t['event'] for t in choices]:
                return 'unavailable'
        if 'match_id' in s and (s['match_id']!=MATCH['id'] or
                'subject' in s and (s['subject']!=ref('GameObject','lead') or s['map']!=ref('MatchMap','map1'))):
            return 'unavailable'
    if op=='wiki':
        target=r['ref']
        if m=='return':
            if (target!=ref('GameRule','outer1') or given not in EXAMPLE_ENV or
                    q['key'] not in example_tokens()):
                return 'unavailable'
        if m=='evaluate' and not valid_context(target,q):
            return 'unavailable'
        if m=='entry':
            candidates=readable_word(registers[0],q['term'],q['type'],r['language'],given,answer,'entry')
            if (target not in candidates or method=='duration' and target!=ref('GameRule','outer1')
                    or method=='map.options' and target not in (ref('Map','coast1'),ref('Map','coast2'))):
                return 'unavailable'
    elif op=='diff':
        if m=='catalog' or method=='base_stats.hp':
            raw,scan=name_input(answer,given)
            released=raw['units'].get('released')
            if (type(released) is not list or len(released)!=2 or
                    any(type(row) is not list for row in released)):
                return 'unavailable'
            scan['membership']=dict(locator='/units/released',sides=deepcopy(released))
        if m=='catalog':
            target=ref('Recording','book1')
            right=ref('Recording','book2')
            focus=q['focus']
            if focus:
                if focus['member']['revision']!=1 or focus['member']['id'] not in released[focus['side']]:
                    return 'unavailable'
        elif method=='base_stats.hp':
            target,right=ref('UnitType','u1'),ref('UnitType','u2')
            if 'u1' not in released[0] or 'u2' not in released[1]:
                return 'unavailable'
        else:
            target,right=ref('GameRule','outer1'),ref('GameRule','outer2')
        if q['right']!=right:
            return 'unavailable'
    elif op=='match':
        if m=='case':
            target=ref('Case','case1')
            if (given not in EXAMPLE_ENV or q['origin'] not in example_tokens() or
                    q['association']!='FG-01/A' or q['rule']!=ref('GameRule','outer1')):
                return 'unavailable'
        else:
            target=ref('Recording','fg1') if m=='raw' else ref('GameObject','lead')
            if (m=='raw' and q['track_ref']!=ref('DataTrack','position')
                    or m!='raw' and q['fact']!=ref('FactRevision','facts')
                    or q.get('tactic') not in (None,ref('AssessmentRevision','options'),
                                              ref('AssessmentRevision','different'))):
                return 'unavailable'
    elif op == 'graph':
        target = ref('ConditionalRule','conditional')
    elif op == 'review':
        target = ref('Report','answer')
        if q['freeze'] != ref('DecisionContext','cut'):
            return 'unavailable'
    else:
        target = ref('Preparation','plan')
        src = q['replace'][0]
        members = [ref('GameRule','outer'+i) if m == 'fields_only' else
                   ref('Recording','book'+i) for i in '12']
        if [src['from'], src['to']] != members or q['branch'] != ref('Scenario','fork'):
            return 'unavailable'
    if r['ref']!=target or not explicit_layout(answer,given):
        return 'unavailable'
    loc=r['return_to']
    if loc:
        template=comeback(op,r['ref'])
        if loc['ref']!=template['ref']:
            return 'unavailable'
        if 'camera' in loc and (loc['map']!=template['map'] or
                any(x not in template['selection'] for x in loc['selection'])):
            return 'unavailable'
        if 'query' in loc:
            found=readable_word(registers[0],loc['query'],loc['filters']['type'],r['language'],given,answer,'return_to')
            source_rule=ref('GameRule','outer1') if op=='graph' else loc['ref']
            if source_rule not in found:
                return 'unavailable'
        if 'camera' in loc and loc!=template:
            return 'refresh_scope'
    if m in ('case','return'):
        saved=example_tokens()[q['origin' if m=='case' else 'key']]
        source=Answer(saved)
        source.name_book=answer.name_book
        source.reads=answer.reads
        previous=access(saved,given,answer=source)
        answer.name_book=source.name_book
        if previous=='unavailable' or not example_anchor():
            return 'unavailable'
    auth={RECOVER:('session-B',9),RESTORE:('session-C',12),'example_restored':('session-B',9)}
    if ((r['reader'],r['epoch'])!=auth.get(given,('session-A',7)) or
            r['language']!='zh-CN' or r['cursor'] is not None and
            ((op!='graph' and m not in ('catalog','search') and method!='map.options') or not valid_page(r))):
        return 'refresh_scope'
    if m in ('case','return'):
        if (saved['reader'],saved['epoch'])!=auth.get(given,('session-A',7)):
            return 'refresh_scope'
        if any(s['read_mode']!='current' for s in scopes):
            return 'refresh_scope'
    if method=='map.options' and q['setting']['mode']!=mode_of(registers[0]):
        return 'refresh_scope'
    for i,(s,registered) in enumerate(zip(scopes,registers,strict=True)):
        if uncertain(s):
            registered.update(dict.fromkeys(COMBINATION))
        if s['read_mode']=='historical':
            registered['read_mode']='historical'
        elif given=='current_changed' or given=='right_changed' and i==1:
            return 'refresh_scope'
        if stable(s)!=stable(registered):
            return 'refresh_scope'
    return 'ok'


class Answer:
    """构建事实、字段及证据的可见投影。识别用的定位和输入均为合成。"""
    def __init__(self, r):
        self.r = r
        self.proofs, self.params = [], {}
        self.scopes = deepcopy(r['scopes'])
        self.more = None
        self.reads = {}
        self.name_book=None

    def add(self, uid, *fields):
        side = int(uid in ('layout2','speed2','unit2') or uid.startswith('directory1-'))
        loc = {'layout1':'/layouts/G1/outer_u', 'layout2':'/layouts/G2/outer_u',
               'short1':'/layouts/G1/short_u',
               'speed':'/rules', 'speed2':'/rules', 'ready':'/match/ready_ms',
               'pair':'pair/1','counter':'case/FG-02/B','clause':'item/1'}.get(uid, '/teaching/'+uid)
        loc = {'words1':'/words/G1','words2':'/words/G2',
               'unit1':'/units/stats/u1','unit2':'/units/stats/u2',
               'titleProof':'/units/titleProof'}.get(uid,loc)
        if uid.startswith('map-'):
            loc='/maps/'+uid[4:]
        track = ('observed' if uid in TIMES else 'text' if uid in ('clause','counter') else 'rules')
        proof = dict(ref=ref('Evidence',uid),side=side,locator=loc,track=track,
                     precision='exact',nature='synthetic',supports=['/data/'+f for f in fields])
        if uid in ('ready','formation'):
            instant=self.reads['readiness']
            proof.update(at_ms=instant['at_ms'],known_ms=instant['known_ms'])
        elif uid=='choice35':
            proof.update(at_ms=MATCH['ready_ms'],known_ms=MATCH['ready_ms'])
            self.reads['choice35']=dict(at_ms=proof['at_ms'],known_ms=proof['known_ms'],
                                        locator=loc,selector=deepcopy(self.r['query']['tactic']))
        self.proofs.append(proof)

    def params_for(self, fields, *sources):
        for field in fields:
            self.params['/data/'+field] = list(sources)

    def finish(self, status, data=None):
        out = {'schema':1, 'request':self.r['request'], 'status':status}
        if data is None:
            return out
        status=out['status']=diagnoses(self,status,data)
        history = any(s['read_mode'] == 'historical' for s in self.scopes)
        if history and status == 'ok':
            out['status'] = 'historical'
        back = None
        if (self.r['return_to'] and status != 'build_required'
                and 'group_ready' not in data.get('gap',[])):
            i = str(OPS.index(self.r['op']))
            back = {7:'opaque-'+i, 9:'new-'+i, 12:'restored-w9'}[self.r['epoch']]
        out.update(ref=deepcopy(self.r['ref']),scopes=self.scopes,epoch=self.r['epoch'],
                   historical=history,data=data,proof=self.proofs,return_key=back,next=self.more)
        if self.params:
            out.update(parameters=self.params)
        return out


def resume_reply(request):
    if not (type(request) is dict and request.get('op') == 'wiki'
            and type(request.get('query')) is dict
            and request['query'].get('field') == 'research.resume'):
        return malformed(request)
    return reply(request, 'C1-resume')


def research_binding(a,scan,given):
    # 取件范围和时点均来自这一调用。只接受本次内层登记与外层实际所用一侧相等。
    book=scan['book']
    req=a.r
    side=a.scopes[0]
    return (scan['conditions']==given and scan['purpose']==req['purpose']=='wiki'
            and scan['port']==req['query']['field']
            and stable(scan['selector'])==stable(req['query']['context'])
            and nat(book['revision'],1) and side['material_class']==book['class']
            and side['data']==ref('Recording',book['recording'],book['revision'])
            and side['build']==ref('GameBuild',book['build'])
            and side['ruleset']==ref('Ruleset',book['ruleset'])
            and side['source']==ref('Recording','layout1')
            and scan['reads']['tech-common']['value']['age']=='early')


def reschedule(context,*,given='',answer=None):
    try:
        scan,ticket=lesson('B')['resume_precheck'](context,given)
    except ValueError:
        return 'unavailable',None
    check(stable(scan['selector'])==stable(context) and scan['conditions']==given)
    s=context['state']
    needed=scan['due']
    funded=all(s[u]>=n for u,n in needed.items())
    if answer is not None:
        if not research_binding(answer,scan,given):
            return 'unavailable',None
        answer.reads.update(resume_scan=scan,resume_funded=funded)
    if not funded:
        due = {u:quantity(n,u) for u,n in needed.items()}
        shortage = {u:quantity(max(0,n-s[u]),u) for u,n in needed.items()}
        return 'ok',dict(hypothesis=dict(feasible=False,route='B+C',due=due,shortage=shortage))
    try:
        result=lesson('B')['resume'](context,checked=ticket,given=given)
    except ValueError:
        return 'unavailable',None
    check(result['due']=={k:quantity(n,k) for k,n in needed.items()})
    if s['running']['progress_ms'] is None:
        return 'unverified', dict(hypothesis=result, gap='progress_ms')
    return 'ok',dict(hypothesis=result)


def word_locator(a,scan,op,facts):
    # 同一调用中各次点读和来处都须指向本行。只核已选择的行，不再按 ID 扫词表。
    events=scan['events']
    reads=[e for e in events if e['op']==op]
    if len(reads)!=1:
        return None
    ptr=reads[0]['decision'].get('word')
    member=a.r['ref']
    build=a.scopes[0]['build']['id']
    if not isinstance(ptr,str) or not re.fullmatch('/words/'+build+'/[0-9]+',ptr):
        return None
    record=reads[0]['reads'].get(ptr)
    if not record or record['locator']!=ptr:
        return None
    word=record['value']
    if (type(word.get('revision')) is not int or any(word.get(k)!=v for k,v in member.items())
            or mode_of(a.scopes[0]) not in word['modes']
            or op=='definition' and any(word.get(k)!=v for k,v in facts.items())):
        return None
    for e in events:
        if e['op']=='search':
            selected=[v['word'] for v in e['decision']['selected'] if v['ref']==member]
            if selected!=[ptr]:
                return None
    return ptr


def dictionary_entry(a,given):
    r=a.r
    q=r['query']
    raw,scan=name_input(a,given)
    if q['field']=='map.options':
        scenario=map_scenario(given)
        a.reads['map_scenario']=scenario
        operation='map_query'
        status,data=name_read(lesson('A')[operation],scan,'map.options',r['ref'],q['setting'],
                              given=scenario,raw=raw,revoked=denied_terms(given))
        evidence='map-'+r['ref']['id']
        params=['/ref','/query/setting']
    else:
        b=a.scopes[0]['build']['id']
        operation='definition'
        status,data=name_read(lesson('A')[operation],scan,'definition',b,q['term'],r['ref'],
                              language=r['language'],revoked=denied_terms(given),
                              mode=mode_of(a.scopes[0]),raw=raw)
        evidence='words'+b[-1]
        params=['/ref','/query/term']
    if data and 'facts' not in data and r['cursor'] is not None:
        return a.finish('refresh_scope')
    if data and 'facts' in data:
        ptr=word_locator(a,scan,operation,data['facts'])
        if ptr is None:
            return a.finish('unavailable')
        if 'options' in data['facts']:
            visible=name_page(a,data['facts']['options'],scan)
            if visible is None:
                return a.finish('refresh_scope')
            data['facts']['options']=visible
        fields=list(leaves(data['facts'],'facts'))
        if fields:
            a.add(evidence,*fields)
            if operation=='definition':
                a.proofs[-1]['locator']=ptr
            a.params_for(fields,*params)
    return a.finish(status,data)


def stats(a,given):
    b=lesson('B')
    status,data,a.reads['sample_scan']=b['compare_with_scan'](a.r['query']['context'],given)
    for uid,fields in b['stat_supports'](data).items():
        a.add(uid,*fields)
        if uid.startswith('stats-hit'):
            if uid!='stats-hit':
                a.proofs[-1]['locator']='/variants/'+uid.removeprefix('stats-hit-')
            sample=data['facts']['sample']
            a.proofs[-1].update(track='observed',at_ms=sample['at_ms'],known_ms=sample['known_ms'])
        a.params_for(fields,'/ref','/query/context')
    return a.finish(status,data)


def renamed(a,given):
    source=lesson('A')
    material,scan=name_input(a,given)
    raw=material['units']
    if given=='mapping_missing':
        raw['edges']=[]
    if given in ('left_missing','right_missing'):
        raw['stats']['u1' if given=='left_missing' else 'u2'].pop('hp')
    status,data=name_read(source['parallel_terms'],scan,'base_stats.hp',raw)
    if data is None:
        return a.finish(status)
    if a.r['query']['unit']!='hp':
        issues=data.get('gap',[])
        gaps=sorted(set(issues if type(issues) is list else [issues])|{'unit'})
        if status!='conflict':
            status='unverified'
        data=dict(facts=data['facts'],gap=gaps if len(gaps)>1 else gaps[0])
        scan['unit_mismatch']=True
    delta=['derived/delta'] if 'derived' in data else []
    for i,side in enumerate(('left','right')):
        labels=[f'facts/names/{i}'] if 'names' in data['facts'] else []
        if side in data['facts']:
            labels.insert(0,'facts/'+side)
        if labels:
            a.add(f'unit{i+1}',*labels,*delta)
    if delta:
        a.add('titleProof','derived/mapping',*delta)
    return a.finish(status,data)


def _freeze_read(r,out,given,reads):
    """在公开应答离开前记录此次取件。未读出的样本不能补成命中。"""
    check(out['request']==r['request'] and 'data' in out and out['ref']==r['ref'])
    audit(r,out)
    data=out['data']
    hits=None
    for obj,k in [(data.get('facts',{}),'options'),(data.get('facts',{}),'changes'),
                  (data.get('facts',{}),'candidates'),(data,'cases')]:
        if k in obj:
            hits=len(obj[k])
            break
    if 'graph_scan' in reads:
        hits=len(reads['graph_scan']['visible'])
    if hits is None:
        hits=len(set(p for edge in out['proof'] for p in edge['supports']))
    components=dict(inputs=out['scopes'],selector=r['query'],hits=hits,proof=out['proof'],
                    parameters=out.get('parameters',{}),op=r['op'],anchor=r['ref'],
                    epoch=out['epoch'],purpose=r['purpose'],reader=r['reader'],
                    language=r['language'],more=out['next'] is not None)
    components.update(request=deepcopy(r),environment=given)
    components.update(reads)
    if 'sample' in data.get('facts',{}):
        sample=data['facts']['sample']
        components['sample']=dict(source=ref('Recording',sample['source']),purpose='match',
                                  **{k:sample[k] for k in ('match','seat','at_ms','known_ms','cutoff_ms','event_seq','known_seq','cutoff_seq')})
    return deepcopy(components)


def research(a,given):
    # 排程、冲突和未核都使用同一次 B 调用实际读取的文明目录和先修材料。
    context=a.r['query']['context']
    status,data,scan=lesson('B')['route_with_scan'](context,given)
    if data is None:
        return a.finish(status)
    if not research_binding(a,scan,given):
        return a.finish('unavailable')
    a.reads['route_scan']=scan
    for uid,paths in scan['supports'].items():
        check(paths and uid in scan['reads'])
        a.add(uid,*paths)
        check(all(a.proofs[-1][k]==scan['reads'][uid][k] for k in ('ref','locator')))
        a.params_for(paths,'/query/context','/ref')
    return a.finish(status,data)


def evaluation(a,given):
    q = a.r['query']
    c, f = q['context'], q['field']
    if f=='stats.compare':
        return stats(a,given)
    if f=='research.route':
        return research(a,given)
    if f=='route.travel_ms':
        course=None
        state=c['state']
        if (state['clear'] is True and state['same_speed'] is True and
                state['party']==4 and state['terrain'] is not None):
            result,course=fixed_read(a,given,'travel','route','G1',state['route'])
            if not course:
                return a.finish(result,dict(gap=layout_issue(a)[0]))
    if f == 'research.resume':
        status,data = reschedule(c,given=given,answer=a)
    else:
        status,data = lesson('B')['evaluate'](f,c,**({'course':course} if f=='route.travel_ms' else {}))
    if f=='route.travel_ms' and course is not None:
        check(status=='ok' or (status=='unverified' and data.get('gap')=='duration_out_of_range'))
        duration=data['hypothesis']['duration']['value'] if status=='ok' else None
        calculated(a,'travel',course,('duration_ms',),dict(ready_ms=c['at_ms']),dict(duration_ms=duration))
    if data and 'hypothesis' in data:
        if f == 'route.travel_ms':
            field='hypothesis/duration'
            a.add('layout1' if c['state']['route']=='outer' else 'short1',field)
            a.add('speed',field)
            a.add('road',field)
            a.params_for([field],'/ref','/query/context')
        elif f == 'hit.hp':
            fields = ['hypothesis/damage']
            for key in ('attack','armor'+c['target']['kind'][:-4],'order','tech'):
                a.add(key,*fields)
            a.params_for(fields,'/ref','/query/context')
        else:
            fields = []
            for k,v in data['hypothesis'].items():
                path = 'hypothesis/'+k
                if k in ('due','shortage') and type(v) is dict and 'unit' not in v:
                    fields.extend(path+'/'+u for u in v)
                elif k=='shortage' and type(v) is list:
                    fields.extend(path+'/'+str(i) for i in range(len(v)))
                else:
                    fields.append(path)
            for key in ('tech-','route-'):
                a.add(key+c['actor']['id'],*fields)
            a.add('slots',*(p for p in fields if p.count('/') == 1))
            a.params_for(fields,'/query/context','/ref')
    return a.finish(status, data)


def malformed(r):
    uid = r.get('request') if type(r) is dict else None
    return dict(schema=1,request=uid if name(uid) else None,status='invalid_request')


def _answer(request, given, reads):
    try:
        shape(request, given == 'legacy')
    except (KeyError, ValueError, TypeError, IndexError):
        return malformed(request)
    a = Answer(request)
    a.reads=reads
    status = access(request, given, answer=a)
    if status != 'ok':
        return a.finish(status)
    if given in ('build_missing','raw_code_missing') or any(uncertain(s) for s in a.scopes):
        for s in a.scopes:
            if given in ('build_missing','raw_code_missing') or uncertain(s):
                s.update(dict.fromkeys(COMBINATION))
        if (request['op']=='match' and given!='raw_code_missing'
                and a.scopes[0].get('subject')==ref('GameObject','lead')):
            if readiness(a,given,raw=True)[1]:
                return a.finish('build_required',dict(gap='build'))
            a.add('ready','facts/raw')
            return a.finish('build_required',dict(facts=dict(raw='lead')))
        return a.finish('build_required',dict(gap='build'))
    if request['query'].get('mode') == 'evaluate':
        return evaluation(a,given)
    return dispatch(a, given)



def _classroom():
    # 内部凭据只标识本次操作。调用人交回原标识，不能自行填入记录。
    class Receipt:
        __slots__=('__weakref__',)
    ledger=WeakKeyDictionary()

    def invoke(request,given=''):
        original=deepcopy(request)
        reads={}
        out=_answer(deepcopy(original),given,reads)
        if 'data' not in out:
            return out,None
        edges=_freeze_read(original,out,given,reads)
        receipt=Receipt()
        ledger[receipt]=(stable([original,given,out]),stable(edges))
        return out,receipt

    def read66(r,out,given='',*,receipt=None):
        check(type(receipt) is Receipt and receipt in ledger)
        bound,edges=ledger[receipt]
        check(stable([r,given,out])==bound)
        return json.loads(edges)
    return invoke,read66


invoke,read66=_classroom()


def reply(request,given=''):
    return invoke(request,given)[0]


def _name_pages():
    # 只保留本课堂实例签出的末键。查询形态与有权读取的材料均相同才可续读。
    issued={}
    reverse={}
    def valid(r):
        binding=issued.get(r['cursor'])
        return binding is not None and binding[0]==frozen(r,'class','terms')
    def take(a,rows,scan,dependencies=None):
        r=a.r
        form=frozen(r,'class','terms')
        view=stable([rows,{k:v for k,v in scan.items() if k!='conditions'},dependencies])
        keys=[stable(row) for row in rows]
        check(len(keys)==len(set(keys)))
        start=0
        if r['cursor'] is not None:
            binding=issued.get(r['cursor'])
            if not binding or binding[:2]!=(form,view):
                return None
            start=keys.index(binding[2])+1
        end=min(len(rows),start+r['page_size'])
        if end<len(rows):
            binding=(form,view,keys[end-1])
            if binding not in reverse:
                token=token_urlsafe(18)
                check(token not in issued)
                issued[token]=binding
                reverse[binding]=token
            a.more=reverse[binding]
        scan['page']=dict(start=start,end=end,total=len(rows),more=a.more is not None,
                          last=deepcopy(rows[end-1]) if end>start else None)
        return rows[start:end]
    return valid,take


valid_page,name_page=_name_pages()


# d7 三个教学依据按固定成员登记。补删无关成员不改变定位。
PAIR_KEYS={((),('new',)):0,(('old',),()):1,(('u1',),('u2',)):2}


def directory(a, given):
    q = a.r['query']
    raw,scan=name_input(a,given)
    scenario=given if given in DIRECTORIES else DIRECTORIES[-1]
    scan['directory']=scenario
    status,data=name_read(lesson('A')['catalog'],scan,'catalog',scenario,q['focus'],raw=raw)
    if data is None:
        return a.finish(status)
    n=DIRECTORIES.index(scenario)+1
    scan['pairs']=[]
    rows=name_page(a,data['facts']['changes'],scan)
    if rows is None:
        return a.finish('refresh_scope')
    data['facts']['changes'] = rows
    links = [[],[]]
    pairs = []
    for j,row in enumerate(rows):
        p = f'facts/changes/{j}/'
        for side,label in enumerate(('left','right')):
            links[side].append(p+'change')
            links[side].extend(p+label+'/'+str(i) for i in range(len(row[label])))
        if row['change'] not in ('coverage_unknown','unpaired'):
            bond=tuple(tuple(v['id'] for v in row[k]) for k in ('left','right'))
            if bond not in PAIR_KEYS:
                return a.finish('unavailable')
            src=PAIR_KEYS[bond]
            # 0002 d1、d2、d5 只命名其聚焦组，附题为其余组分配独立证明。
            suffix = '' if {1:0, 2:1, 5:2}.get(n) == src else f'-{src}'
            uid=f'pair-d{n}'+suffix
            pairs.append((uid,p+'change'))
            scan['pairs'].append(dict(ordinal=src,uid=uid,left=row['left'],right=row['right']))
    for side,fields in enumerate(links):
        if fields:
            a.add(f'directory{side}-d{n}',*fields)
    for uid,field in pairs:
        a.add(uid,field)
    return a.finish(status,data)


def lookup(a,given):
    r = a.r
    q,build = r['query'],a.scopes[0]['build']['id']
    denied = denied_terms(given)
    raw,scan=name_input(a,given)
    rows=name_read(lesson('A')['search'],scan,'search',build,q['term'],q['type'],language=r['language'],revoked=denied,
                                 mode=mode_of(a.scopes[0]),raw=raw)
    visible=name_page(a,rows,scan)
    if visible is None:
        return a.finish('refresh_scope')
    if visible:
        a.add('aliases'+build[-1], *(f'facts/candidates/{i}' for i in range(len(visible))))
    return a.finish('choose_identity' if len(rows)>1 else 'ok',dict(facts=dict(candidates=visible)))


EXAMPLE_ENV=('example_enabled','example_restored')
TERMS=('外圈','outer',' 外路 ','外路')


def example_entry(term,restored):
    reader,epoch=('session-B',9) if restored else ('session-A',7)
    anchor=ref('GameRule','outer1')
    return dict(schema=1,request='open-new' if restored else 'open-first',op='wiki',ref=anchor,scopes=[scope(1)],
                purpose='wiki',language='zh-CN',reader=reader,epoch=epoch,
                query=dict(mode='entry',term=term,type='GameRule',field='duration',examples=True),
                sort='code,ref',page_size=10,cursor=None,
                return_to=dict(comeback('wiki',anchor),query=term,filters=dict(type=None),scroll=13))


def _example_registry():
    # 八个既定来处，另准同条件换关联号。只保存冻结副本，重开时仍核许可。
    table={'example-'+str(i+len(TERMS)*int(fresh)):stable(example_entry(term,fresh))
           for fresh in (False,True) for i,term in enumerate(TERMS)}
    def lookup():
        return {key:json.loads(raw) for key,raw in table.items()}
    def bind(request):
        encoded=stable(request)
        for key,raw in table.items():
            if encoded==raw:
                return key
        if not any(dict(old,request=request['request'])==request for old in lookup().values()):
            return None
        key='example-'+str(len(table))
        table[key]=encoded
        return key
    return lookup,bind


example_tokens,_bind_example=_example_registry()


def example_anchor():
    """只读取独立的 42→原窗授权定位，不取预期应答。"""
    sample=load(W/'fixture.json').get('match')
    if (type(sample) is not dict or not nat(sample.get('ready_ms')) or
            sample.get('build')!='G1' or sample.get('id')!='FG-01'):
        return None
    link=load(HERE/'12F-window.json')['teaching']['case-rule']
    expected=dict(case=ref('Case','case1'),association='FG-01/A',build=ref('GameBuild',sample['build']),
                  rule=ref('GameRule','outer1'),book=ref('Recording','book1'),
                  source=ref('Recording','fg1'),match=sample['id'],perspective='seat1',
                  at_ms=sample['ready_ms'],cutoff_ms=sample['ready_ms'],map=ref('MatchMap','map1'),
                  subject=ref('GameObject','lead'),generation=2,track='observed',
                  rights=['wiki','match'],classroom=True)
    return link if stable(link)==stable(expected) else None


def example_material(a,course,term):
    # 同一案例只批准了一个原料组合。只用本次已获准取过的实际行对照。
    fixed=load(HERE/'12F-window.json')['teaching'].get('case-material')
    locator='/teaching/case-material'
    trace=a.reads['case_material']=dict(locator=locator,matched=False)
    if type(fixed) is not dict or stable(fixed.get('course'))!=stable(course):
        return False
    scan=a.reads['layout_scan']
    use=scan['uses'][-1]
    route,layout,member=scan['events'][use['start']:use['end']]
    trace['route_use']=use['start']
    for label,source in (('member',member),('layout',layout),('rules',route)):
        pointer=fixed.get(label)
        if type(pointer) is not str or not source['reads'].get(pointer,{}).get('present'):
            return False
    selected=[]
    for index,event in enumerate(a.reads['name_scan']['events']):
        if event['op']!='search':
            continue
        for row in event['decision'].get('selected',[]):
            if row['ref']!=course['ref']:
                continue
            if any(row[key]!=fixed.get(key) for key in ('word','vocabulary')):
                return False
            checks=[('word','entry'),('vocabulary','index')]
            if term.strip()=='外圈':
                if row['match']!='alias':
                    return False
                checks.append(('alias','alias_row'))
            for where,which in checks:
                if not name(fixed.get(where)):
                    return False
                record=event['reads'].get(fixed[where],{})
                if not record.get('present') or stable(record['value'])!=stable(fixed.get(which)):
                    return False
            selected.append(index)
    trace.update(name_events=selected,matched=bool(selected))
    return trace['matched']


def example_projection(a,given):
    q=a.r['query']
    anchor=example_anchor()
    if not anchor:
        return a.finish('unavailable')
    a.reads['original']=example_tokens()[q['key' if q['mode']=='return' else 'origin']]
    if q['mode']=='return':
        saved=a.reads['original']
        # 回位时重新解原始词、入口、读域和案例的共同可用性。
        first=Answer(saved)
        first.name_book=a.name_book
        first.reads=a.reads
        prev=dispatch(first,given)
        if prev.get('return_key')!=q['key'] or not prev.get('data',{}).get('cases'):
            return a.finish('refresh_scope')
        prev.update(request=a.r['request'],position=deepcopy(saved['return_to']))
        prev['parameters']['/data/facts/rule']=['/ref','/query/key']
        return prev
    state,course=fixed_read(a,given,'case_origin','route','G1')
    if not course or not example_material(a,course,a.reads['original']['query']['term']):
        return a.finish('refresh_scope')
    # 盲态案例仅授权原席在当时可见的窗口，不取赛后命令或到达。
    sample=load(W/'fixture.json')['match']
    s=a.scopes[0]
    if (s['match_id']!=sample['id'] or sample['build']!=s['build']['id']
            or s['at_ms']!=sample['ready_ms'] or s['cutoff_ms']<sample['ready_ms']):
        return a.finish('unavailable')
    fields=dict(window=anchor['association'],rule=q['rule'],subject=s['subject'],generation=s['generation'],
                at_ms=s['at_ms'],map=s['map'],ready_ms=sample['ready_ms'])
    a.add('case-rule',*('facts/'+k for k in ('window','rule','subject','generation','at_ms','map')))
    a.reads['readiness']=dict(locator='/match/ready_ms',status='ok',cutoff_ms=s['cutoff_ms'],
                              at_ms=sample['ready_ms'],known_ms=sample['ready_ms'],issues=[])
    a.add('ready','facts/ready_ms')
    a.add('formation','facts/ready_ms','facts/subject','facts/generation')
    a.params_for(['facts/window','facts/rule'],'/query/association','/query/rule')
    out=a.finish('ok',dict(facts=fields,limitations=['blind','no_action_inferred']))
    out['return_key']=q['origin']
    return out


def case_messages(term='外圈',*,receipts=None):
    """正向重建完整输入和输出。对照件 12F-cases.json 独立冻结，不在业务路径取答案。"""
    check(term in TERMS)
    rows=[]
    def apply(r,env):
        x,key=invoke(r,env)
        if receipts is not None:
            receipts.append(key)
        rows.append(dict(request=r,given=env,expect=x))
        return x
    old=None
    for restored,env in enumerate(EXAMPLE_ENV):
        letter=('-new' if restored else '-first')
        entry=example_entry(term,restored)
        search=dict(entry,request='find'+letter,ref=None,return_to=None,
                    query=dict(mode='search',term=term,type=None,examples=False))
        candidates=apply(search,env)['data']['facts']['candidates']
        check(entry['ref'] in candidates)
        opened=apply(dict(entry,request='open'+letter),env)
        case,=opened['data']['cases']
        token=opened['return_key']
        jump=dict(entry,request='case'+letter,op='match',purpose='match',ref=case,
                  scopes=[scope(1,True)],return_to=None,
                  query=dict(mode='case',origin=token,association='FG-01/A',rule=entry['ref']))
        visit=apply(jump,env)
        back=dict(entry,request='back'+letter,return_to=None,
                  query=dict(mode='return',key=visit['return_key']))
        apply(back,env)
        if restored:
            apply(dict(back,request='stale',query=dict(mode='return',key=old)),env)
        else:
            old=token
            apply(dict(jump,request='denied-case'),'example_revoked')
            apply(dict(back,request='denied-back'),'example_revoked')
    return rows


def calculated(a,consumer,course,required,inputs,actual):
    """保留本次所求、依赖和结果。未计算的到达点不构成阻断。"""
    blocked=[]
    issues=[]
    if actual is None:
        issues.append('speed_out_of_range')
        actual={}
        blocked=list(required)
    elif actual['duration_ms'] is None:
        issues.append('duration_out_of_range')
        blocked=[k for k in required if k!='duration_ms']
    else:
        issues.extend(k.removesuffix('_ms')+'_out_of_range' for k in required if actual[k] is None)
    record=dict(consumer=consumer,course=deepcopy(course),required=list(required),
                inputs=deepcopy(inputs),results=deepcopy(actual),issues=issues,blocked=blocked)
    a.reads['layout_scan'].setdefault('calculations',[]).append(record)
    return actual


def calculate(a,consumer,course,*more,**inputs):
    required=('duration_ms',*more)
    answer=lesson('B')['course_fg'](course,required=required,**inputs)
    check(set(answer)==set(required))
    return calculated(a,consumer,course,required,inputs,answer)


def blocked_route(a,given,ready,why,status='unverified'):
    """先前已核的独立证据不因行程中断而丢失。"""
    op,q=a.r['op'],a.r['query']
    extra=tactic_gap(q)
    if op=='war' and given in ('assume_blocked','mapping_missing','right_missing','coupled'):
        extra='fork_blocked' if given=='assume_blocked' else given
    data=dict(gap=[why,extra] if extra else why)
    if op in ('review','war') or q.get('mode')=='joined':
        data['facts']=dict(ready_ms=ready)
        for proof in ('ready','formation'):
            a.add(proof,'facts/ready_ms')
    return a.finish('conflict' if status=='conflict' else 'unverified',data)


def entry(a,given,left):
    distance = quantity(left['distance'],left['unit'])
    if given == 'speed_missing':
        a.add('layout1','facts/distance')
        return a.finish('unverified', dict(facts=dict(distance=distance),gap='speed'))
    rules=left['rules']
    value=calculate(a,'entry',left)['duration_ms']
    facts = dict(rule=left['ref'],distance=distance,
                 speed=quantity(rules['speed_u_per_s'],left['unit']+'/s'),
                 preparation=quantity(rules['preparation_ms']),round=rules['rounding'],
                 condition=rules['motion'])
    computed=[] if value is None else ['derived/duration']
    a.add('layout1','facts/distance',*computed)
    a.add('speed',*('facts/'+x for x in facts if x!='distance'),*computed)
    data = dict(facts=facts)
    if value is None:
        data['gap']='duration_out_of_range'
    else:
        data['derived']=dict(duration=quantity(value))
    hit=False
    if a.r['query']['examples']:
        data['cases'] = []
        hit=(given in EXAMPLE_ENV and a.scopes==[scope(1)] and a.r['ref']==ref('GameRule','outer1'))
        anchor=example_anchor() if hit else None
        key=_bind_example(a.r) if hit and anchor and example_material(a,left,a.r['query']['term']) else None
        hit=key is not None
        if hit:
            a.add('words1','facts/rule')
            a.params_for(['facts/rule'],'/ref','/query/term')
            data['cases']=[anchor['case']]
            a.add('case-rule','cases/0')
    result=a.finish('unverified' if value is None else 'ok',data)
    if hit:
        result['return_key']=key
    return result


def difference(a,given):
    unit=a.r['query']['unit']
    facts={}
    rows=[]
    issues={}
    for i,side in enumerate(('left','right')):
        if given==side+'_missing':
            issues[side]='unverified'
            continue
        status,layout=fixed_read(a,given,'distance','layout','G'+str(i+1))
        if layout is None:
            issues[side]=status
            continue
        rows.append(layout)
        facts[side]=quantity(layout['distance'],layout['unit'])
    if len(facts)<2:
        for side,k in enumerate(('left','right')):
            if k in facts:
                a.add(f'layout{side+1}','facts/'+k)
        missing=[k+('_conflict' if s=='conflict' else '_missing') for k,s in issues.items()]
        if unit!=lesson('A')['UNIT']:
            missing.append('unit')
        return a.finish('conflict' if 'conflict' in issues.values() else 'unverified',
                        dict(facts=facts,gap=missing if len(missing)>1 else missing[0]))
    left,right=rows
    state,delta=fixed_read(a,given,'distance','pair',left,right,proven=given!='mapping_missing')
    gaps=(['mapping_conflict' if state=='conflict' else 'mapping'] if delta is None else [])
    if unit!=left['unit'] or unit!=right['unit']:
        gaps.append('unit')
    if gaps:
        a.add('layout1','facts/left')
        a.add('layout2','facts/right')
        return a.finish('conflict' if state=='conflict' else 'unverified',
                        dict(facts=facts,gap=gaps[0] if len(gaps)==1 else gaps))
    extra = ['derived/delta','derived/reason']
    a.add('layout1','facts/left',*extra)
    a.add('layout2','facts/right',*extra)
    a.add('pair','derived/mapping',*extra)
    return a.finish('ok', dict(facts=facts,
        derived=dict(mapping='continuation',delta=quantity(delta,unit),reason='layout'),
        limitations=['no_intermediate_attribution']))


def counter_scan(given):
    # w3 仅获准读一项案例的 V1 分类和到达。没有授权不取、不给计数。
    if given in ('counter_hidden','counter_no_choice','counter_no_protocol',
                 'counter_no_arrival','counter_no_task'):
        return None
    source=lesson('E')
    try:
        protocol=source['v1']()
        with (W/'opportunities.csv').open(encoding='utf-8',newline='') as stream:
            (line,row),=[(i,r) for i,r in enumerate(csv.DictReader(stream),2)
                         if (r['study'],r['build'],r['match'],r['opportunity'])==
                            ('R-FERRY','G1','FG-02','B')]
        lo,hi=1000*int(row['ready_rel_s']),-1000*int(row['outer_s'])
        arrived=1000*int(row['arrive_rel_s'])
        check(lo<=hi and row['adopt']=='yes' and arrived>0 and row['reason']=='interrupted')
        choice=source['action_read']('FG-02/B','frozen',protocol,row['adopt'],[lo,hi],
                      ['R-FERRY','G1','FG-02/B','outer','original-safe-period',line,[]])
        return dict(selector=['FG-02/B','same-outer-start'],choice=choice,
                    source='opportunities.csv#'+str(line),locator='case/FG-02/B',
                    protocol_line='cases.md#7',case_line='cases.md#13',
                    outcome=dict(point_ms=arrived,reason=row['reason'],clock='relative-D-ms'))
    except (OSError,ValueError,KeyError):
        return None


def graph(a,given):
    q = a.r['query']
    facts = dict(current=a.r['ref'])
    if given == 'contradictory_conditions':
        if a.r['cursor'] is not None:
            return a.finish('refresh_scope')
        a.add('clause','facts/current')
        return a.finish('conflict',dict(facts=facts,gap='condition_order'))
    a.reads['counter_scan']=(counter_scan(given) if q['direction']=='out'
                             and 'counter' in q['relations'] else None)
    # 本题有权的固定子图。角色和端点均由合成登记提供。
    neighbors=[]
    gap=None
    if q['direction']=='out' and 'requires' in q['relations'] and given!='requires_hidden':
        status,left=fixed_read(a,given,'requires','layout','G1')
        if left:
            neighbors.append(('requires',left['ref'],'layout1'))
        else:
            gap='conflict' if status=='conflict' else 'unverified'
    if a.reads['counter_scan']:
        neighbors.append(('counter',ref('Case','case2'),'counter'))
    # 先重核小图中获准的有序边。续读须匹配实际读过的前提、反例与来处。
    scan=dict(selector=deepcopy(q),conditions=given,candidates=[k for k,_,_ in neighbors])
    dependencies={key:({k:v for k,v in value.items() if k!='conditions'} if value else value)
                  for key,value in a.reads.items() if key in ('name_scan','layout_scan','counter_scan')}
    visible=name_page(a,neighbors,scan,dependencies)
    if visible is None:
        return a.finish('refresh_scope')
    scan['visible']=[k for k,_,_ in visible]
    a.reads['graph_scan']=scan
    a.add('clause','facts/current',*(f'facts/{k}/0' for k,_,_ in visible))
    for k,node,eid in visible:
        facts[k] = [node]
        a.add(eid,f'facts/{k}/0')
    data=dict(facts=facts,limitations=['only_if_clear','no_generalization'])
    if gap:
        data['gap']='requires'
    return a.finish(gap or 'ok',data)


def tactic_gap(q):
    if q.get('mode')!='joined':
        return None
    tactic=q['tactic']
    if tactic is None:
        return 'tactic_missing'
    registered={'options':ref('FactRevision','facts'),'different':ref('FactRevision','facts',2)}
    if registered[tactic['id']]!=q['fact'] or q['deadline_ms']!=1560000:
        return 'tactic_incompatible'
    return None


def match_answer(a, travel, ready):
    q = a.r['query']
    m, t = q['mode'],q.get('tactic')
    derived = dict(M=dict(duration=quantity(travel['duration_ms'])))
    span = 'derived/M/duration'
    # 35 同局断言由受信任的登记提供，不能因本次计算成功就创建选择。
    if m=='joined' and t and travel.get('margin_ms') is not None:
        if tactic_gap(q) is None:
            margin = travel['margin_ms']
            derived['L'] = dict(first_slack=quantity(margin),possible=margin>=0)
            fields = ['derived/L/first_slack','derived/L/possible']
            a.add('ready','facts/ready_ms',span,*fields)
            for eid in ('layout1','speed'):
                a.add(eid,span,*fields)
            a.add('formation','facts/ready_ms',*fields,span)
            a.add('choice35',*fields)
            a.params_for(fields,D)
            return a.finish('ok',dict(facts=dict(ready_ms=ready),derived=derived,
                                       limitations=['no_action_inferred']))
    data = dict(derived=derived)
    paths = [span]
    if m == 'options' and travel['margin_ms'] is not None:
        derived['input'] = dict(first_slack=quantity(travel['margin_ms']))
        paths.append('derived/input/first_slack')
        a.params_for(paths[1:], D)
    elif m in ('joined','options'):
        data.update(gap=tactic_gap(q) or 'margin_out_of_range')
    for eid in ('layout1','speed','ready','formation'):
        a.add(eid,*paths)
    return a.finish('unverified' if 'gap' in data else 'ok',data)


def branch(a,given,left,base,ready):
    q = a.r['query']
    data = dict(facts=dict(ready_ms=ready),derived=dict(base_slack=quantity(base['margin_ms'])))
    slack = 'derived/base_slack'
    a.params_for([slack],D)
    def base_only(status,gap):
        a.add('ready','facts/ready_ms',slack)
        a.add('layout1',slack)
        a.add('speed',slack)
        a.add('formation','facts/ready_ms',slack)
        data['gap']=gap
        return a.finish(status,data)
    if given in ('assume_blocked','mapping_missing','right_missing','coupled'):
        blocked=given=='assume_blocked'
        return base_only('inapplicable' if blocked else 'unverified','fork_blocked' if blocked else given)
    swap=q['mode']=='ruleset'
    status,right=fixed_read(a,given,'replacement','route' if swap else 'layout','G2')
    if not right:
        return (base_only('conflict','right_conflict') if status=='conflict' else
                base_only('unverified','right_missing'))
    status,delta=fixed_read(a,given,'replacement','pair',left,right)
    if delta is None:
        return (base_only('conflict','mapping_conflict') if status=='conflict' else
                base_only('unverified','mapping_missing'))
    speed=(right if swap else left)['rules']['speed_u_per_s']
    if swap and given == 'double_right_speed':
        speed *= 2
    course=right if swap else left
    required=('duration_ms','margin_ms')
    inputs=dict(ready_ms=ready,deadline_ms=q['deadline_ms'])
    if speed>ROUTE_MAX:
        # 右侧原速合法，合成倍速越界。不得把它作为真实课程重新传入。
        calculated(a,'replacement',course,required,dict(inputs,factor=2),None)
        alt={}
        gap='speed_out_of_range'
    else:
        scenario=dict(course,distance=right['distance'],rules=dict(course['rules'],speed_u_per_s=speed))
        a.reads['layout_scan']['replacement']=dict(mode=q['mode'],course=deepcopy(scenario))
        alt=calculate(a,'replacement',scenario,'margin_ms',**inputs)
        gap=('duration_out_of_range' if alt['duration_ms'] is None else
             'margin_out_of_range' if alt['margin_ms'] is None else None)
    if gap:
        data['hypothesis']=dict(outer=quantity(right['distance'],right['unit']))
        paths=['hypothesis/outer']
        if alt.get('duration_ms') is not None:
            data['hypothesis']['duration']=quantity(alt['duration_ms'])
            paths.append('hypothesis/duration')
        a.add('ready','facts/ready_ms',slack)
        a.add('formation','facts/ready_ms',slack)
        a.add('layout1',slack,*paths)
        a.add('layout2',*paths)
        a.add('pair',*paths)
        a.add('speed',slack,*([] if swap else paths[1:]))
        if swap and len(paths)>1:
            a.add('speed2',*paths[1:])
        a.params_for(paths,'/query/mode','/query/replace/0')
        data['gap']=gap
        return a.finish('unverified',data)
    data.update(hypothesis=dict(outer=quantity(right['distance'],right['unit']),
        duration=quantity(alt['duration_ms']),margin=quantity(alt['margin_ms']),
        feasible=alt['margin_ms']>=0, recheck=['ready','layout','blockage'], mode=q['mode']))
    outer,duration,margin,ok,mode,x,y,z = ['hypothesis/'+k for k in
        ('outer','duration','margin','feasible','mode','recheck/0','recheck/1','recheck/2')]
    time = [margin,ok,mode,x]
    route = [outer,duration,margin,ok,mode,y,z]
    a.add('ready','facts/ready_ms',slack,*time)
    a.add('layout1',slack,*route)
    dependent = [duration,*time,z]
    a.add('speed',slack,*([] if swap else dependent))
    a.add('layout2',*route)
    if swap:
        a.add('speed2',*dependent)
    a.add('pair',*route)
    a.add('formation','facts/ready_ms',slack,*time)
    how = ['/query/mode','/query/replace/0']
    a.params_for([outer,duration,mode],*how)
    a.params_for([margin,ok,x,y,z],D,*how)
    return a.finish('ok',data)


def readiness(a,given,*,raw=False):
    cutoff=a.scopes[0]['cutoff_ms']
    squad=[('lead',2),('u2',1),('u3',1),('u4',1)]
    if not raw and given=='missing_formation':
        squad.pop()
    # 题设已知整项不在可见窗时，不取未来记录或据其内容诊断。
    if given in ('known_after_cut','missing_group_ready') or len(squad)!=4:
        a.reads['readiness']=dict(locator='/match/ready_ms',status='unverified',
                                  cutoff_ms=cutoff,issues=[],skipped=True)
        return None,True,False
    match=load(W/'fixture.json').get('match')
    row=match if type(match) is dict else {}
    ready=row.get('ready_ms')
    clock=[]
    for key,valid in (('id',row.get('id')=='FG-01'),('build',row.get('build')=='G1'),
                      ('ready_ms',nat(ready))):
        if not valid:
            bad=(match is not None and type(match) is not dict or row.get(key) is not None)
            clock.append(dict(field='FG-01.match.'+key,source='/match/'+key,
                              status='conflict' if bad else 'unverified'))
    clock_error=any(x['status']=='conflict' for x in clock)
    known=ready if nat(ready) else None
    absent=bool(clock or known is None or known>cutoff)
    a.reads['readiness']=dict(locator='/match/ready_ms',status='conflict' if clock_error else
                               'unverified' if absent else 'ok',cutoff_ms=cutoff,issues=clock)
    if not absent:
        a.reads['readiness'].update(at_ms=ready,known_ms=known)
        if not raw:
            a.reads['readiness']['members']=[list(x) for x in squad]
    return ready,absent,clock_error


def dispatch(a,given):
    r = a.r
    op,q = r['op'],r['query']
    mode = q.get('mode')
    if mode == 'catalog':
        return directory(a,given)
    if mode in ('case','return'):
        return example_projection(a,given)
    if mode=='entry' and q['field'] in ('definition','map.options'):
        return dictionary_entry(a,given)
    if op=='diff' and q['field']=='base_stats.hp':
        return renamed(a,given)
    if mode == 'search':
        return lookup(a,given)
    if op=='wiki':
        status,left=fixed_read(a,given,'entry','layout' if given=='speed_missing' else 'route','G1')
        if given=='speed_missing':
            a.reads['layout_scan']['skipped']={'/rules':'speed_evidence_unavailable'}
        if not left:
            if status=='unavailable':
                return a.finish(status)
            reason,distance=layout_issue(a)
            data=dict(gap=[reason,'speed'] if given=='speed_missing' else reason)
            if distance is not None:
                data['facts']=dict(distance=distance)
                a.add('layout1','facts/distance')
            return a.finish(status,data)
        return entry(a,given,left)
    if op=='diff':
        return difference(a,given)
    if op=='graph':
        return graph(a,given)
    if mode=='raw':
        status,left=fixed_read(a,given,'position','layout','G1')
        if not left:
            return a.finish('conflict' if status=='conflict' else 'unverified',dict(gap='layout'))
        a.add('layout1','facts/outer')
        return a.finish('ok',dict(facts=dict(outer=quantity(left['distance'],left['unit']))))
    # 独立的四人冻结条件，不靠查词来证明某局整队已经可动。
    ready,absent,clock_error=readiness(a,given)
    if absent:
        status='conflict' if clock_error else 'unverified'
        if op=='review':
            state,left=fixed_read(a,given,'review_rule','layout','G1')
            if not left:
                return a.finish('conflict' if 'conflict' in (status,state) else 'unverified',
                                dict(gap=['ready','layout']))
            a.add('layout1','facts/rule')
            return a.finish(status,dict(facts=dict(rule=left['ref']),gap='ready'))
        extra=tactic_gap(q)
        return a.finish(status,dict(gap=['group_ready',extra] if extra else 'group_ready'))
    if op=='review' and q['question']!='此刻外路回援是否来得及':
        return a.finish('unverified',dict(gap='question'))
    status,left=fixed_read(a,given,'baseline' if op=='war' else op,'route','G1')
    if not left:
        return blocked_route(a,given,ready,layout_issue(a)[0],status)
    rules=left['rules']
    if rules['party']!=4 or rules['motion']!='same_speed_clear_outer':
        return a.finish('unverified',dict(gap='group_ready'))
    # 仅求 M 或战术快照不兼容时，不求 L 的余量。
    dependent=() if mode=='facts' or tactic_gap(q) else (
        ('latest_ms','margin_ms') if op=='review' else ('margin_ms',))
    inputs={'ready_ms':ready,'deadline_ms':q['deadline_ms']} if dependent else {}
    travel=calculate(a,'baseline' if op=='war' else op,left,*dependent,**inputs)
    if travel['duration_ms'] is None:
        return blocked_route(a,given,ready,'duration_out_of_range')
    if op=='match':
        return match_answer(a,travel,ready)
    if op=='review':
        margin=travel['margin_ms']
        outputs=['derived/latest_ms']
        data=dict(facts=dict(ready_ms=ready),derived=dict(latest_ms=travel['latest_ms']),
                  limitations=['conditional_clear','blind'])
        if margin is None:
            data['gap']='margin_out_of_range'
        else:
            outputs.append('derived/margin')
            data['derived']['margin']=quantity(margin)
        a.add('ready','facts/ready_ms',*outputs[1:])
        for eid in ('layout1','speed'):
            a.add(eid,*outputs)
        a.add('formation','facts/ready_ms',*outputs[1:])
        a.params_for(outputs,D)
        return a.finish('unverified' if margin is None else 'ok',data)
    if travel['margin_ms'] is None:
        return blocked_route(a,given,ready,'margin_out_of_range')
    return branch(a,given,left,travel,ready)


def cases():
    for v in load(W/'requests.json'):
        yield 'success','',v['request'],v['success']
        for name_ in ('degrade','deny','recover'):
            z = v[name_]
            yield name_,z['given'],z.get('request',v['request']),z['expect']
    for z in load(W/'ports.json'):
        yield 'port',z['given'],z['request'],z['expect']


def deref(obj, path):
    check(path.startswith('/'))
    for step in path[1:].split('/'):
        obj = obj[int(step)] if type(obj) is list else obj[step]
    return obj


def leaves(obj, prefix):
    if type(obj) is dict:
        if set(obj)=={'value','unit','step'} or set(obj)=={'kind','revision','id'}:
            yield prefix
        else:
            for k,v in obj.items():
                yield from leaves(v,prefix+'/'+k)
    elif type(obj) is list:
        if prefix.endswith('_ms') and obj:
            check(len(obj)==2 and obj==sorted(obj))
            yield prefix
        else:
            for i,v in enumerate(obj):
                yield from leaves(v,prefix+'/'+str(i))
    else:
        yield prefix


def audit(r, out):
    """逐条回查支持关系、授权侧、观测时点和参数，拒绝悬空或无据业务字段。"""
    if 'data' not in out:
        keys(out,'schema request status')
        return (0,0,0,0)
    for item in out['data'].get('items',[]):
        keys(item,'field status gaps')
        check(name(item['field']) and item['status'] in ('conflict','unverified'))
        check(type(item['gaps']) is list and item['gaps'] and all(name(g) for g in item['gaps']))
    needed = {p for p in leaves(out['data'],'/data')
              if p.split('/')[2] not in ('limitations','gap','items')}
    paths = []
    for p in out['proof']:
        reference(p['ref'],'Evidence')
        check(p['side'] < len(out['scopes']) and p['supports'] and p['nature']=='synthetic')
        if p['track'] == 'observed':
            s = out['scopes'][p['side']]
            if p['ref']['id'].startswith('stats-hit'):
                s=out['data']['facts']['sample']
                check(lesson('B')['valid_sample'](s))
                check(p['ref']['id']==('stats-hit' if s['source']=='OBS1' else 'stats-hit-'+s['source']))
                check(p['at_ms']==s['at_ms'] and p['known_ms']==s['known_ms'])
            check(p['at_ms'] <= s['at_ms'] and p['at_ms'] <= p['known_ms'] <= s['cutoff_ms'])
        for path in p['supports']:
            deref(out,path)
            paths.append(path)
    check(needed == set(paths))
    params = 0
    for path,sources in out.get('parameters',{}).items():
        check(path in needed and sources)
        for src in sources:
            deref(r,src)
            params += 1
    return 1,len(out['proof']),len(paths),params


def replay():
    tally = [[0]*5,[0]*5]
    items = {}
    for kind, given, r, expect in cases():
        blob = stable(r)
        out,key = invoke(r,given)
        if 'data' in out:
            manifest=read66(r,out,given,receipt=key)
            check(manifest['request']==r and manifest['inputs']==out['scopes'])
        else:
            check(key is None)
        label = r['request']+'/'+kind
        if stable(out) != stable(expect):
            diff = [k for k in sorted(set(out)|set(expect)) if stable(out.get(k))!=stable(expect.get(k))]
            raise AssertionError((label,'response changed',diff))
        check(stable(r)==blob)
        renamed = reply(dict(r,request='another'),given)
        check(stable(renamed)==stable(dict(out,request='another')))
        counts = audit(r,out)
        idx = int(kind=='port')
        tally[idx] = [x+y for x,y in zip(tally[idx],(1,*counts))]
        print(label, out['status'], '65/supports/params', *counts[1:])
        if kind in ('success','port'):
            items[r['request']] = r
        if out.get('proof'):
            broken = deepcopy(out)
            broken['proof'][0]['supports'][0] = '/data/forged'
            try:
                audit(r,broken)
            except (ValueError,KeyError):
                pass
            else:
                raise AssertionError('未拦截伪造引用')
    print('完整逐项核对 请求/有数据/65/支持/参数',tally)
    check(tally == [[24,18,56,186,53],[30,28,77,144,31]])
    return items


def resume_test():
    v = load(HERE/'resume.json')
    base = v['request']
    check(stable(resume_reply(base))==stable(v['expect']))
    for slots,p,end,ok in [(1,5000,[62000]*2,False),(2,5000,[42000]*2,True),
                           (2,1999,[45001]*2,False),(2,2000,[45000]*2,True),
                           (2,0,[47000]*2,False),(2,None,[42000,47000],None),
                           (1,None,[62000,67000],False)]:
        r = deepcopy(base)
        s = r['query']['context']['state']
        s['facilities'] = s['facilities'][:slots]
        s['running']['progress_ms'] = p
        o = resume_reply(r)
        audit(r,o)
        h = o['data']['hypothesis']
        check(h['finish_ms']==end and h['feasible'] is ok)
        check(h['remaining_ms']==[x-5000 for x in end])
        check(h['margin_ms']==[45000-x for x in reversed(end)])
        check(h['due']==dict(food=quantity(50,'food'),gold=quantity(60,'gold')))
        check(o['status']==('ok' if p is not None else 'unverified'))
        if p is None:
            check(o['data']['gap']=='progress_ms')
    r = deepcopy(base)
    s = r['query']['context']['state']
    s['food'] = 49
    out = resume_reply(r)
    audit(r,out)
    x = out['data']['hypothesis']
    keys(x,'feasible route due shortage')
    check(out['status']=='ok' and x['feasible'] is False and x['route']=='B+C')
    check(x['shortage']==dict(food=quantity(1,'food'),gold=quantity(0,'gold')))
    check(reply(r,'legacy')['status']=='invalid_request')
    check(resume_reply(dict(r,epoch=6))['status']=='refresh_scope')
    for key,wrong in [('reader','other'),('purpose','match'),('ref',ref('UnitType','goal'))]:
        check(resume_reply(dict(r, **{key:wrong}))['status']=='unavailable')
    for key,wrong in [('generation',True),('slot',0),('progress_ms',5001),('progress_ms',False),
                      ('paid',dict(food=0,gold=0)),('checked_ms',5001),('extra',0)]:
        bad = deepcopy(r)
        bad['query']['context']['state']['running'][key] = wrong
        check(resume_reply(bad)['status']=='invalid_request')
    s['running']['progress_ms']=None
    s['gold']=50
    short=resume_reply(r)
    check(short['data']['hypothesis']['shortage']['gold']['value']==10 and short['status']=='ok')
    s['facilities'][0]['free_ms']=0
    check(resume_reply(r)['status']=='invalid_request')
    print('在研：足额、边界、缺证、余额与结构、许可及旧服务复验完成')


def edge_tests(items):
    def assert_stop(r,status,given=''):
        check(reply(r,given)==dict(schema=1,request=r['request'],status=status))

    for i in range(6):
        r = deepcopy(items[f'w{i}'])
        assert_stop(dict(r,epoch=8),'refresh_scope')
        assert_stop(dict(r,page_size=101),'invalid_request')
        assert_stop(dict(r,purpose='other'),'unavailable')
        assert_stop(dict(r,extra=1),'invalid_request')
        r['scopes'][-1]['read_mode']='historical'
        assert_stop(dict(r,epoch=6),'unavailable','history_denied')
        assert_stop(r,'unavailable',REVOKE)
        o=reply(r)
        check(o['status']=='historical' and o['historical'])
        if i==3:
            o=reply(r,'contradictory_conditions')
            check(o['status']=='conflict' and o['historical'])
        assert_stop(dict(r,schema=True),'invalid_request')
    r=deepcopy(items['w1'])
    r['scopes'][0]['read_mode']='historical'
    assert_stop(r,'refresh_scope','right_changed')
    assert_stop(r,'unavailable','revoke_right')
    r['query']['unit']='ms'
    check(reply(r)['data']['gap']=='unit')
    for route,time in (('outer',42000),('short',18000)):
        state=dict(route=route,terrain=ref('TerrainType','road'),clear=True,party=4,same_speed=True)
        c=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),
               scenario_mode='hypothetical',at_ms=1512000,state=state)
        r=dict(items['h1'],request='travel1',return_to=None,ref=ref('GameRule',route+'1'),
               query=dict(mode='evaluate',field='route.travel_ms',context=c))
        o=reply(r)
        audit(r,o)
        check(o['data']['hypothesis']['duration']==quantity(time))
        check(o['proof'][-1]['locator']=='/teaching/road')
        for clear,status in ((None,'unverified'),(False,'inapplicable')):
            state['clear']=clear
            check(reply(r)['status']==status)
    r=deepcopy(items['w5'])
    assert_stop(r,'unavailable','revoke_right')
    check(reply(items['w2'],'revoke_right')['data']['derived']['L']['first_slack']['value']==6000)
    for given in ('coupled','right_missing','mapping_missing'):
        o=reply(r,given)
        audit(r,o)
        check(o['status']=='unverified' and 'hypothesis' not in o['data'])
    check(reply(r,'double_right_speed')['data']['hypothesis']['margin']['value']==-2000)
    r['query'].update(mode='ruleset',replace=[{'field':'bundle','from':ref('Recording','book1'),
                                               'to':ref('Recording','book2')}])
    whole=reply(r,'double_right_speed')
    audit(r,whole)
    check(whole['data']['hypothesis']['margin']['value']==23000)
    check({p['side'] for p in whole['proof'] if p['ref']['id'].startswith('speed')}=={0,1})
    for i in ('w2','m2','m3','m4','w4','w5'):
        check(reply(items[i],'missing_formation')['status']=='unverified')
    for given in ('','missing_group_ready'):
        x,y=[reply(items[k],given) for k in ('w2','m4')]
        check(stable(dict(x,request=None,return_key=None))==stable(dict(y,request=None,return_key=None)))
    for i,k in [('m1','fact'),('m2','tactic'),('m3','tactic'),('m2','deadline_ms')]:
        r=deepcopy(items[i])
        r['query'][k]=items['m4']['query'][k]
        assert_stop(r,'invalid_request')
    r=deepcopy(items['s1'])
    r['query']['type']='N03'
    assert_stop(r,'invalid_request')
    for kind in ('Evidence','GameObject'):
        r['query']['type']=kind
        x=reply(r,'rename_G2')
        check(x['status']=='ok' and not x['data']['facts']['candidates'])
    r=deepcopy(items['s1'])
    r['query']['term']='无此对象'
    check(reply(r)['data']['facts']['candidates']==[])
    r['query']['term']='转运'
    r['scopes']=[scope(1)]
    check(reply(r)['data']['facts']['candidates']==[ref('Technology','goal'),ref('UnitType','goal')])
    x=reply(items['s1'],'hidden_tech')
    check(x['status']=='ok' and x['data']['facts']['candidates']==[ref('UnitType','u2')])
    check(reply(items['w3'],'counter_hidden')['data']['facts'].keys()=={'current','requires'})
    for j,i in enumerate(('d1','d2','d5')):
        r=deepcopy(items['d7'])
        r['query']['focus']=items[i]['query']['focus']
        out=reply(r,DIRECTORIES[-1])
        audit(r,out)
        pair=out['proof'][-1]
        check(pair['ref']['id']==f'pair-d7-{j}' and pair['supports']==['/data/facts/changes/0/change'])
        o=reply(items['d7'],DIRECTORIES[int(i[-1])-1])
        check(len({p['ref']['id'] for p in o['proof'] if p['ref']['id'].startswith('pair-')})==3)
    try:
        json.loads('{"epoch":6,"epoch":7}',object_pairs_hook=unique)
    except ValueError:
        pass
    else:
        raise AssertionError('未拒绝重复键')
    print('六端结构、八种状态、目录原序、整队依赖、两种替换和 M 独立入口复验完成')


def editions():
    e=lesson('E')
    v=e['snapshot']()
    key='G1.outer'
    check(published(v,key)['item']['value']==42000)
    check(published(v,key,purpose='analysis')=={'status':'unavailable'})
    a=e['snapshot'](purpose='analysis',evaluated=True)
    for view in (v,a):
        for instant,expected in ((29,'unavailable'),(30,'ok'),(999,'ok'),(1000,'unavailable')):
            check(published(view,key,purpose=view['purpose'],use_at=instant)['status']==expected)
        c,d=lesson('C'),lesson('D')
        raw=c['sample']()
        raw['purpose']=view['purpose']
        raw['grants']['M.R']['valid'][0]=30
        source=c['derive'](raw)
        withheld=e['publish'](source,d['propose'](source),purpose=view['purpose'],
                              evaluated=view['purpose']=='analysis')
        check(published(withheld,key,purpose=view['purpose'])=={'status':'unavailable'})
        check(published(withheld,key+'.distance',purpose=view['purpose'])['item']['value']==84)
    check(published(a,key,purpose='analysis')['item']['value']==42000)
    a['items'][key]['value']+=1
    check(published(a,key,purpose='analysis')=={'status':'unavailable'})
    denied=e['deny'](v,['M.G2.outer'],8)
    check(published(denied,'G2.outer')=={'status':'unavailable'})
    check(published(denied,key)=={'status':'refresh_scope'})
    check(published(denied,key,epoch=8)['item']['value']==42000)
    for replacement,k in [(e['snapshot'](['M'],root='I',epoch=9),key),
                          (e['snapshot'](['alpha'],epoch=9),'G1.U.duration')]:
        check(published(replacement,k,epoch=9)['item']['value']==published(v,k)['item']['value'])
        for pin in ('ref19','event'):
            check(published(replacement,k,epoch=9,**{pin:v['items'][k][pin]})=={'status':'unavailable'})
    partial=e['snapshot'](['M','I.R'],root='I',epoch=9)
    check(published(partial,key,epoch=9)=={'status':'unavailable'})
    check(published(partial,key+'.distance',epoch=9)['item']['value']==84)
    print('E 两用途分离，封锁、同值换件、部分恢复、旧定位与当代拒绝均符合预期')


def position66(r,out,given='',*,receipt):
    # 受托课堂依据。用同一视图只代表本次实读材料相同，仍须另验原请求和现行授权。
    manifest=read66(r,out,given,receipt=receipt)
    scan=manifest.get('name_scan')
    if (not scan or not scan.get('events') or
            not (r['op'] in ('diff','graph') or
                 r['op']=='wiki' and r['query'].get('mode') in ('search','entry'))):
        return None
    view=dict(scopes=manifest['inputs'],epoch=manifest['epoch'],
              material={k:v for k,v in scan.items() if k!='conditions'},
              answer=deepcopy({k:v for k,v in out.items() if k!='request'}))
    if 'graph_scan' in manifest:
        view['graph']={k:v for k,v in manifest['graph_scan'].items() if k!='conditions'}
    if 'case_material' in manifest:
        view['case_material']=manifest['case_material']
    if 'counter_scan' in manifest:
        view['counter']=manifest['counter_scan']
    if 'layout_scan' in manifest:
        view['layout']={k:v for k,v in manifest['layout_scan'].items() if k!='conditions'}
    return view


def frozen(r, space, view):
    return stable([space,view,{k:v for k,v in r.items() if k not in ('cursor','request')}])


def reopen(binding, r, space, view, given=''):
    try:
        shape(r,given=='legacy')
        original,previous,saved=json.loads(binding)
        saved=dict(saved,request='frozen',cursor=None)
        shape(saved,given=='legacy')
    except (KeyError,ValueError,TypeError,IndexError):
        return dict(status='invalid_request')
    if original!=space or access(saved,given)=='unavailable':
        return dict(status='unavailable')
    status=access(r,given)
    if status!='ok':
        return dict(status=status)
    if given in ('build_missing','raw_code_missing') or any(uncertain(scope_) for scope_ in r['scopes']):
        return dict(status='build_required')
    if previous is None or view is None or binding!=frozen(r,space,view):
        return dict(status='refresh_scope')
    return dict(status='ok',return_to=deepcopy(r['return_to']))


def page(rows, r, view, after=None, start=0, cutoff=103000):
    """列表教学，标识是唯一末键。游标内部绑定另建，非用户可编辑的末键。"""
    mark=frozen(r,'class',[view,start,cutoff])
    if after and mark!=after[0]:
        return 'refresh_scope'
    eligible=sorted({k for k,t,seen,delivered,allowed in rows
                     if allowed and start<=t<=seen<=delivered<=cutoff
                     and (not after or k>after[1])})
    limit=r['page_size']
    return eligible[:limit], ((mark,eligible[limit-1]) if len(eligible)>limit else None)


def session_tests(items):
    r=dict(items['w0'],page_size=2)
    original=[(x,100000,100000,100000,True) for x in 'ace']
    extra=[('b',100000,100000,100000,False),('d',100000,100000,104000,True)]
    first,key=page(original,r,4)
    check(first==['a','c'] and key[1]=='c')
    check((first,key)==page(original+extra,r,4))
    check(page(original+extra,r,4,key)==(['e'],None))
    check(page(original+extra,r,4,key)==page(original,r,4,key))
    check(page(original,r,5,key)=='refresh_scope')
    check(page(original,r,4,start=100001)==([],None))
    check(page(original+extra,r,4,key,cutoff=104000)=='refresh_scope')
    _,new_key=page(original+extra,r,4,cutoff=104000)
    check(page(original+extra,r,4,new_key,cutoff=104000)[0]==['d','e'])
    for i in ('w0','w2'):
        q=items[i]
        mark=frozen(q,'alpha',4)
        check(reopen(mark,q,'alpha',4)['return_to']==q['return_to'])
        check(reopen(mark,q,'beta',4)==dict(status='unavailable'))
        check(reopen(mark,q,'alpha',5)==dict(status='refresh_scope'))
        check(reopen(mark,q,'alpha',4,REVOKE)==dict(status='unavailable'))
        check(reopen(mark,dict(q,epoch=6),'alpha',4)==dict(status='refresh_scope'))
        if i=='w2':
            g=deepcopy(q)
            g['scopes'][0]['generation']+=1
            check(reopen(mark,g,'alpha',4)==dict(status='refresh_scope'))
    check(frozen(items['h1'],'alpha',4)!=frozen(items['h2'],'alpha',4))
    check(frozen(items['t1'],'alpha',4)!=frozen(items['t2'],'alpha',4))
    print('可见页 [a,c]、[e]，换版拒旧页，跨空间、撤权、代次变化均未返原定位')


def partial_test():
    """附题只改与攻击有关的适用证据。原定义证明独立。"""
    def project(effects, target, known_hit):
        payload = dict(facts=dict(base=quantity(5,'hp')))
        gaps = []
        if target is False:
            gaps.append(('effect','inapplicable'))
        elif len(set(effects))>1:
            gaps.append(('effect','conflict'))
        elif not effects or target is None:
            gaps.append(('effect','unverified'))
        else:
            payload['derived']=dict(effect=quantity(effects[0],'hp'))
        if known_hit is None:
            gaps.append(('hit','unverified'))
        else:
            payload['facts']['hit']=known_hit
        priorities = ['conflict','unverified','inapplicable','historical']
        return min([s for _,s in gaps]+['historical'],key=priorities.index),payload,gaps
    s,part,gaps=project([13,14],True,None)
    check(s=='conflict' and gaps==[('effect','conflict'),('hit','unverified')])
    check(part==dict(facts=dict(base=quantity(5,'hp'))))
    check(project([13,14],False,False)[0]=='inapplicable')
    check(project([13],True,None)[0]=='unverified')
    check(project([13],True,True)[0]=='historical')
    print('历史标记、攻击冲突与命中缺证分开，保留独立基础值')


def exposure_state(root,seen):
    # 独立的已核全清单，逐项目向上取完。曝光记录包括整局或整个系列。
    expand=lesson('C')['exposure']
    required=expand(root)
    if not required or not isinstance(seen,(set,frozenset,list,tuple)):
        return None
    unknown=False
    for x in seen:
        prior=expand(x) if name(x) else None
        if prior and not required.isdisjoint(prior):
            return False
        if not prior:
            unknown=True
    return None if unknown else True


def class_projection(users, packet, seen, locks, room):
    """单房活动的终端投影。多房须先由 shared 核完整活动，不能拆房重建。"""
    audience=packet['class']
    learners=[u for u in audience if u!='host']
    common=set.intersection(*(users.get(u,set()) for u in audience)) if audience else set()
    if (not learners or 'host' not in audience or packet['active'] is not True
            or 'q' not in common or 'q' not in packet['fragments']):
        return dict(visible=[],reveal=False,unseen=False)
    rooms=packet.get('rooms',[room])
    return dict(visible=sorted(common & set(packet['fragments'])),
                reveal=('reveal' in common and room in rooms
                        and all(locks.get(h)==packet['edition'] for h in rooms)),
                unseen=all(exposure_state(packet['root'],seen.get(u)) is True for u in learners))


def activity():
    """课堂记录，实际学员为 amy、ben；另一个账号仍是 amy。"""
    return dict(space='school',edition='paper1',root='FG-02/B',active=True,
                sealed={'a1':dict(evidence=['q'],plan='yes',confidence=8),
                        'b1':dict(evidence=['q'],plan='no',confidence=5)},
                rooms={'a':['amy','ben'],'b':['amy']},
                users={'host':{'q','reveal'},'amy':{'q','reveal','own'},'ben':{'q','reveal'}},
                seen={'amy':set(),'ben':set()},locks={'a':{'amy':'a1','ben':'b1'},'b':{'amy':'a1'}},
                answers={'amy':('a1','yes'),'ben':('b1','no')},
                accounts={'alpha':'amy','alias1':'amy','beta':'ben'})


def shared(x):
    """已核活动的完整记录。各室回执只引用共同不可变原答。示例为同一题修订。"""
    fixed=activity()
    if any(x.get(k)!=fixed[k] for k in ('space','edition','root','rooms','accounts')):
        return dict(visible=[],reveal=False,unseen=False)
    roster=list(fixed['users'])
    paper=dict(edition=x['edition'],root=x['root'],active=x.get('active'),
               fragments=['q','own'],rooms=list(x['rooms']))
    paper['class']=roster
    # 本题模拟独立保存于锁答簿的两份原答。在途、重连和提前结束不生成这些回执。
    confirmed={}
    if x.get('answers')==fixed['answers'] and stable(x.get('sealed'))==stable(fixed['sealed']):
        for room in fixed['rooms']:
            if x.get('locks',{}).get(room)==fixed['locks'][room]:
                confirmed[room]=paper['edition']
    projection=class_projection(x['users'],paper,x['seen'],confirmed,'a')
    if not projection['unseen']:
        return dict(visible=[],reveal=False,unseen=False)
    return projection


def lock_again(x,space,room,account,edition,answer):
    """尝试再次锁定。只读既有答卷，重复相同给原回执，不接受覆盖或私开房间。"""
    base=activity()
    owner=base['accounts'].get(account)
    if (space!=base['space'] or edition!=base['edition'] or owner not in base['rooms'].get(room,[])
            or not shared(x)['visible']):
        return 'unavailable'
    if (x.get('answers',{}).get(owner)!=base['answers'][owner]
            or stable(x.get('sealed'))!=stable(base['sealed'])):
        return 'unverified'
    return 'same' if base['answers'][owner][1]==answer else 'conflict'


def pick(roots,learners,seen):
    """传入另一批已核定可选、未泄题的候选，返回全班可用的第一题。"""
    for root in roots:
        if learners and all(exposure_state(root,seen.get(u)) is True for u in learners):
            return root
    return None


def rooms_test():
    x=activity()
    check(shared(x)==dict(visible=['q'],reveal=True,unseen=True))
    for room in ('a','b'):
        missing=activity()
        missing['locks'][room].pop('amy')
        check(not shared(missing)['reveal'])
        for event in ('early_exit','reconnected'):
            check(not shared(dict(missing,state=event))['reveal'])
    for field,bad in [('space','school2'),('rooms',{'a':['amy','ben']}),('edition','copy')]:
        check(shared(dict(x,**{field:bad}))==dict(visible=[],reveal=False,unseen=False))
    for who in x['users']:
        y=activity()
        y['users'][who].remove('reveal')
        check(not shared(y)['reveal'])
        y['users'][who].add('reveal')
        check(shared(y)['reveal'])
    check(lock_again(x,'school','b','alias1','paper1','yes')=='same')
    check(lock_again(x,'school','b','alias1','paper1','no')=='conflict')
    check(lock_again(x,'school','private','alpha','paper1','yes')=='unavailable')
    check(lock_again(x,'other','b','alpha','paper1','yes')=='unavailable')
    y=activity()
    y['answers']['amy']=('a1','other')
    check(not shared(y)['reveal'])
    for field in ('evidence','plan','confidence'):
        for ident in ('a1','b1'):
            y=activity()
            y['sealed'][ident].pop(field)
            check(not shared(y)['reveal'])
    for exposed in ('FG-02','series-2','FG-02/A','FG-03/A','bankB/q9','bankB/multi','unlisted'):
        y=activity()
        y['seen']['amy'].add(exposed)
        check(not shared(y)['unseen'])
    check(exposure_state('FG-02/B',{'unlisted'}) is None)
    check(exposure_state('bankB/multi',{'FG-01/A'}) is False)
    check(exposure_state('bankB/multi',{'FG-02/A'}) is False)
    check(exposure_state('bankB/multi',{'FG-04/A'}) is True)
    learners=['amy','ben']
    x['seen']['amy'].add('FG-03/A')
    check(pick(['FG-02/B','bankB/multi','FG-04/A'],learners,x['seen'])=='FG-04/A')
    check(pick(['FG-02/B','bankB/multi'],learners,x['seen']) is None)
    check(pick(['FG-04/A'],learners,{'amy':set()}) is None)
    print('跨库曝光、同系列换题、跨房唯一原答、全员锁答、重连及失权恢复均重验')


def teaching():
    users={'host':{'q','reveal'},'amy':{'q','own','reveal'},'ben':{'q'}}
    sheet=dict(root='FG-02/B',active=True,edition='paper1',fragments=['q','own'])
    sheet['class']=list(users)
    seen={'amy':{'FG-02/B'},'ben':set(),'host':set()}
    locks={'a':'paper1'}
    packet=stable(sheet)
    answer=dict(room='a',user='amy',frozen=packet,claim='yes',confidence=.8)
    remarks=[dict(owner='coach1',verdict='yes'),dict(owner='coach2',verdict='no')]
    check(class_projection(users,sheet,seen,locks,'a')==dict(visible=['q'],reveal=False,unseen=False))
    users['ben'].add('reveal')
    check(class_projection(users,sheet,seen,locks,'a')['reveal'])
    check(not class_projection(users,sheet,seen,locks,'b')['reveal'])
    blank=dict(visible=[],reveal=False,unseen=False)
    fresh={u:set() for u in ('amy','ben')}
    check(class_projection(users,sheet,fresh,locks,'a')['unseen'])
    check(not class_projection(users,sheet,{'ben':set()},locks,'a')['unseen'])
    check(class_projection(users,dict(sheet,active=False),fresh,locks,'a')==blank)
    check(class_projection({u:{'reveal'} for u in users},sheet,fresh,locks,'a')==blank)
    for u in users:
        limited=dict(users, **{u:{'reveal'}})
        check(class_projection(limited,sheet,fresh,locks,'a')==blank)
    users['host'].remove('reveal')
    check(not class_projection(users,sheet,seen,locks,'a')['reveal'])
    check(not class_projection(users,dict(sheet,edition='paper2'),seen,locks,'a')['unseen'])
    check(not class_projection(users,dict(sheet,active=False),seen,locks,'a')['unseen'])
    check(answer['frozen']==stable(sheet) and len({x['owner'] for x in remarks})==2)
    print('同源重出非未见，课堂按房间、全员与主持权限判揭晓。私评、作答与题面分离')


def dictionary_test(items):
    for build,term,count in [(1,'转运',2),(2,'斥候',2),(1,'海岸',2),(1,'弓手',1),(1,'箭楼',1)]:
        request=dict(items['s1'],scopes=[scope(build)],query=dict(mode='search',term=term,
                                                                  type=None,examples=False))
        candidates=reply(request)['data']['facts']['candidates']
        check(len(candidates)==count)
        meanings=set()
        for target in candidates:
            q=dict(request,ref=target,query=dict(mode='entry',term=term,type=target['kind'],
                                               field='definition',examples=False))
            item,key=invoke(q)
            read66(q,item,receipt=key)
            facts=item['data']['facts']
            meanings.add(facts['meaning'])
            check(item['status']=='ok' and 'standard' in facts['modes'])
            if target['kind']=='Map':
                check('custom' in facts['modes'])
        if term in ('转运','斥候'):
            check(len(meanings)==2)
    tests=[('coast1','standard',2,None,'choose_identity',[100,160]),
           ('coast1','standard',4,'wide','ok',[160]),('coast1','standard',1,None,'inapplicable',[]),
           ('coast2','standard',2,'small','ok',[120]),('coast1','custom',2,'c1','ok',[0]),
           ('coast1','custom',4,None,'ok',[240]),('coast2','custom',2,None,'ok',[140]),
           ('coast1','custom',3,None,'inapplicable',[])]
    for member,mode,n,option,status,food in tests:
        q=map_request(member,mode,n,option)
        o,key=invoke(q)
        tr=read66(q,o,receipt=key)
        check(o['status']==status and [i['food']['value'] for i in o['data']['facts']['options']]==food)
        check(tr['hits']==len(food) and tr['selector']['setting']==q['query']['setting'])
        if status=='ok':
            y=reply(q,'map_food_missing')
            check(y['status']=='unverified' and 'food' not in y['data']['facts']['options'][0])
            check(reply(q,'map_denied')['status']=='unavailable')
            check(reply(dict(q,reader='session-B',epoch=9),RECOVER)['data']==o['data'])
    m=map_request(mode='custom')
    for target_kind in (None,'GameRule','Map'):
        q=dict(m,ref=None,query=dict(mode='search',term='外圈',type=target_kind,examples=False))
        o,key=invoke(q)
        check(o['status']=='ok' and read66(q,o,receipt=key)['hits']==0)
    m['scopes']=[scope(1)]
    check(reply(m)['status']=='refresh_scope')
    q=term_pair_request()
    x,key=invoke(q)
    read66(q,x,receipt=key)
    check(x['data']['derived']['delta']==quantity(5,'hp'))
    check(x['data']['facts']['names']==['斥候','先遣'])
    check('derived' not in reply(q,'mapping_missing')['data'])
    check(reply(q,'revoke_right')['status']=='unavailable')
    for pair in (q,items['w1']):
        for existing,lost in (('left','right'),('right','left')):
            env=lost+'_missing'
            part,key=invoke(pair,env)
            trace=read66(pair,part,env,receipt=key)
            check(part['status']=='unverified' and 'derived' not in part['data'])
            check(existing in part['data']['facts'] and lost not in part['data']['facts'])
            check(not any('/data/facts/'+lost in p['supports'] for p in trace['proof']))
            check(reply(pair,'revoke_'+lost)['status']=='unavailable')
            check(reply(pair)['status']=='ok' and 'delta' in reply(pair)['data']['derived'])
    print('同名逐项读回，模式、两包、人数、零值、缺件、换模式、端点更名及原词已查')


def stats_test():
    q=lesson('B')['comparison_request']()
    for given,expected in (('','ok'),('stats_missing_age','unverified'),('stats_missing_civ','unverified'),
            ('stats_no_hit','unverified'),('stats_different_loss','conflict'),('stats_early','ok'),
            ('stats_wider','ok'),('stats_wrong_seat','unverified'),('stats_no_match_grant','unverified'),
            ('stats_missing_bonus','unverified'),('stats_late','unverified')):
        x,key=invoke(q,given)
        tr=read66(q,x,given,receipt=key)
        check(x['status']==expected)
        data=x['data']
        for role,base,buffed in [('unit',[40,8,1],[40,10,1]),('building',[180,5,3],[180,7,3])]:
            for field,counts in [('facts',base),('hypothesis',buffed)]:
                check([data[field][role][k]['value'] for k in ('life','attack','armor')]==counts)
        if given=='stats_missing_bonus':
            check('damage' not in data['hypothesis'] and data['facts']['sample']['damage']==quantity(16,'hp'))
        else:
            check(data['hypothesis']['damage']==quantity(16,'hp'))
        if 'sample' in tr:
            check(tr['sample_scan']['hits']==1 and tr['sample']['seat']=='P1')
            check(data['facts']['sample']['damage']==quantity(15 if expected=='conflict' else 16,'hp'))
        elif given=='stats_no_match_grant':
            check(tr['sample_scan'] is None and 'sample' not in data['facts'])
        else:
            check(tr['sample_scan']['hits']==0)
    check(reply(dict(q,epoch=6),'stats_revoked')['status']=='unavailable')
    check(reply(dict(q,reader='session-B',epoch=9),RECOVER)['data']==reply(q)['data'])
    print('并列定义、条件属性、理论命中和 OBS1 独立许可、三时钟、撤权和缺证已核')


def routes_test():
    archive=load(HERE/'12F-cases.json')
    check(stable(archive)==stable(case_messages()))
    for term in TERMS:
        receipts=[]
        rows=case_messages(term,receipts=receipts)
        check([row['expect']['status'] for row in rows]==
              ['ok']*4+['unavailable']*2+['ok']*4+['refresh_scope'])
        for row,key in zip(rows,receipts,strict=True):
            if 'data' in row['expect']:
                read66(row['request'],row['expect'],row['given'],receipt=key)
            else:
                check(key is None)
        for i in (0,6):
            find,opened,jump,back=[item['expect'] for item in rows[i:i+4]]
            check(find['data']['facts']['candidates']==[ref('GameRule','outer1')])
            check(opened['data']['cases']==[ref('Case','case1')])
            check(opened['data']['derived']['duration']==quantity(42000))
            check(jump['data']['facts']['ready_ms']==1512000 and jump['data']['facts']['window']=='FG-01/A')
            check(jump['return_key']==opened['return_key'] and opened['data']==back['data'])
            for j in (i+2,i+3):
                row=rows[j]
                check(read66(row['request'],row['expect'],row['given'],receipt=receipts[j])['original']==rows[i+1]['request'])
            check(back['position']['query']==term and back['position']['filters']==dict(type=None)
                  and back['position']['scroll']==13 and back['scopes']==[scope(1)])
        check(rows[1]['expect']['return_key']!=rows[7]['expect']['return_key'])
        other=dict(rows[1]['request'],request='different-open')
        token=reply(other,'example_enabled')['return_key']
        check(token and token!=rows[1]['expect']['return_key'])
        follow=deepcopy(rows[3]['request'])
        follow['query']['key']=token
        o,receipt=invoke(follow,'example_enabled')
        check(o['status']=='ok' and read66(follow,o,'example_enabled',receipt=receipt)['original']==other)
        view=reply(rows[1]['request'],'alias_revoked')
        check(view['status']==('unavailable' if term=='外圈' else 'ok'))
        wrong=deepcopy(rows[2]['request'])
        wrong['query']['association']='FG-02/B'
        check(reply(wrong,'example_enabled')['status']=='unavailable')
    print('四种原词×11 步查回首次窗口、原词和过滤，撤权、重发、旧键重用均符合预期')


def int_paths(node):
    if type(node) is int:
        yield ()
    if type(node) in (dict,list):
        for key,item in (node.items() if type(node) is dict else enumerate(node)):
            for path in int_paths(item):
                yield (key,*path)


def compound(items):
    requests=[r for _,_,r,_ in cases()]+[load(HERE/'resume.json')['request']]
    tested=0
    for original in requests+[map_request(),term_pair_request(),lesson('B')['comparison_request']()]:
        for path in int_paths(original):
            r=deepcopy(original)
            r['epoch']=6
            t=r
            for k in path[:-1]:
                t=t[k]
            t[path[-1]]=True
            for g in ('',REVOKE):
                out=reply(r,g)
                if out['status']!='invalid_request':
                    raise AssertionError((r['request'],path,g,out['status']))
            tested+=1
    for key in ('m1','m2','w2','m4','m6'):
        r=deepcopy(items[key])
        for no_mapping in ('build_missing','raw_code_missing',''):
            x=deepcopy(r)
            if not no_mapping:
                x['scopes'][0].update(dict.fromkeys(COMBINATION))
            y=reply(x,no_mapping)
            audit(x,y)
            check(y['status']=='build_required' and all(y['scopes'][0][k] is None for k in COMBINATION))
            if key=='m1' or no_mapping=='raw_code_missing':
                check(y['data']=={'gap':'build'} and not y['proof'])
            else:
                check(y['data']==dict(facts=dict(raw='lead')))
            check(reply(x,REVOKE)['status']=='unavailable')
        check(reply(r)['status']==('unverified' if key=='m6' else 'ok'))
        for field in COMBINATION:
            x=deepcopy(r)
            x['scopes'][0][field]=None
            check(reply(dict(x,epoch=6))['status']=='invalid_request')
    d=deepcopy(items['d1'])
    d['query']['focus']['member']['id']='old'
    for t in (7,6):
        check(reply(dict(d,epoch=t),DIRECTORIES[0])['status']=='unavailable')
    for t in ('t1','t2','t3'):
        r=deepcopy(items[t])
        r['query']['context']['state']['completed']=[ref('Technology','B')]
        check(reply(r)['status']=='conflict')
        if t=='t3':
            check(reply(r)['data']==dict(gap='completed',limitations=['actor']))
            r['query']['context']['state']['completed'].append(ref('Technology','A'))
            check(reply(r)['data']==dict(gap='actor'))
    print('构建缺失及恢复、权限叠加、无关文明冲突，嵌套整数错型数',tested,'每项叠加过期和撤权')


def refused(q,out,given,key):
    try:
        read66(q,out,given,receipt=key)
    except ValueError:
        return
    raise AssertionError('接受了不属于本次调用的凭据')


def misbound(items):
    pairs=[]
    for mode,a,b in [('standard',1,5),('standard',3,4),('custom',1,3)]:
        pairs.append((map_request(mode=mode,players=a),map_request(mode=mode,players=b),'',''))
    h=items['h5']
    other=deepcopy(h)
    other['query']['context']['target']=items['h2']['query']['context']['target']
    pairs.append((h,other,'unknown_input','unknown_input'))
    t=items['t1']
    other=deepcopy(t)
    other['query']['context']['state']['deadline_ms']=44000
    pairs.append((t,other,'',''))
    w=dict(items['w0'],return_to=None)
    a=dict(w,query=dict(w['query'],term='外圈'))
    b=dict(w,query=dict(w['query'],term='outer'))
    pairs.extend([(a,b,'','alias_revoked'),(b,b,'','alias_revoked')])
    s=lesson('B')['comparison_request']()
    s['query']['context']['state']['effective_ms']=4999
    other=deepcopy(s)
    other['query']['context']['at_ms']=5001
    pairs.extend([(s,other,'',''),(s,s,'','stats_wider')])
    for left,right,g,h in pairs:
        x,a1=invoke(left,g)
        y,a2=invoke(right,h)
        check(stable(x)==stable(y) and a1 is not a2)
        for req,env,out,key,alt in ((left,g,x,a1,a2),(right,h,y,a2,a1)):
            refused(req,out,env,alt)
            tr=read66(req,out,env,receipt=key)
            check(tr['request']==req and tr['environment']==env)
            tr['selector'].clear()
            check(read66(req,out,env,receipt=key)['selector']==req['query'])
    request=deepcopy(items['h1'])
    out,key=invoke(request,'C4')
    for other in (dict(items['h2'],request=out['request']),dict(request,epoch=6)):
        refused(other,out,'C4',key)
    for invalid in (None,object(),{},deepcopy(key)):
        refused(request,out,'C4',invalid)
    original,public=deepcopy(request),deepcopy(out)
    request['query'].clear()
    refused(request,out,'C4',key)
    out['proof'].clear()
    refused(original,out,'C4',key)
    second,k2=invoke(original,'C4')
    check(k2 is not key and second==public)
    check(read66(original,public,'C4',receipt=key)==read66(original,second,'C4',receipt=k2))
    o,k=invoke(a)
    check(reply(a,'alias_revoked')['status']=='unavailable')
    refused(a,o,'alias_revoked',k)
    check(read66(a,o,receipt=k)['selector']['term']=='外圈')
    again=dict(a,epoch=9,reader='session-B')
    now,fresh=invoke(again,RECOVER)
    check(now['status']=='ok' and fresh is not k)
    refused(again,now,RECOVER,k)
    check(read66(again,now,RECOVER,receipt=fresh)['epoch']==9)
    r=lesson('B')['comparison_request']()
    old,receipt=invoke(r)
    for wrong in ('stats_wider','stats_different_loss','stats_no_match_grant'):
        refused(r,old,wrong,receipt)
    print('交叉拒绝同号同值',len(pairs),'对，拒绝伪造、变更、无据和跨授权，原证与重试分别可查')


def rights_test(items):
    # 已核来源清单允许单独核验可见身份，不能补出发布版本。
    s=items['s2']
    member=dict(s,ref=ref('Technology','t1'),query=dict(s['query'],mode='entry',field='definition'))
    for valid in (items['w0'],member,map_request(),map_request(mode='custom')):
        r=deepcopy(valid)
        r['scopes'][0].update(dict.fromkeys(COMBINATION))
        check(reply(r)['status']=='build_required')
        check(reply(dict(r,epoch=6))['status']=='refresh_scope')
        for epoch in (7,6):
            lost=dict(r,epoch=epoch,ref=dict(r['ref'],revision=999))
            check(reply(lost)['status']=='unavailable')
            env={'Technology':'hidden_tech','Map':'map_denied','GameRule':REVOKE}[r['ref']['kind']]
            check(reply(dict(r,epoch=epoch),env)['status']=='unavailable')
    for obj in (member,items['w0'],map_request()):
        for missing in (False,True):
            r=deepcopy(obj)
            if missing:
                r['scopes'][0].update(dict.fromkeys(COMBINATION))
            loc=dict(comeback('wiki',r['ref']),query=r['query']['term'],filters=dict(type=None))
            r['return_to']=loc
            for epoch in (7,6):
                for bad in (dict(loc,query='未登记'),dict(loc,ref=dict(r['ref'],revision=999))):
                    check(reply(dict(r,return_to=bad,epoch=epoch))['status']=='unavailable')
    for n in ('w0','w1','w3'):
        r=deepcopy(items[n])
        r['return_to']['query']='外圈'
        saved=frozen(r,'alpha',4)
        check(reopen(saved,r,'alpha',4)['status']=='ok')
        r['scopes'][0].update(dict.fromkeys(COMBINATION))
        ok=deepcopy(r)
        ok['return_to']['query']='outer'
        for epoch in (6,7):
            check(reply(dict(r,epoch=epoch),'alias_revoked')['status']=='unavailable')
            check(reopen(saved,dict(ok,epoch=epoch),'alpha',4,'alias_revoked')['status']=='unavailable')
        check(reply(ok,'alias_revoked')['status']=='build_required')
    def references(x):
        if type(x) is list:
            for value in x:
                yield from references(value)
        elif type(x) is dict:
            if 'kind' in x:
                yield x
            else:
                for value in x.values():
                    yield from references(value)
    count=0
    for r in list(items.values())+[member,term_pair_request(),map_request(),
                                  lesson('B')['comparison_request'](),load(HERE/'resume.json')['request']]:
        q=deepcopy(r)
        for side in q['scopes']:
            side.update(dict.fromkeys(COMBINATION))
        for obj in references(q):
            value=obj['revision']
            obj['revision']=999
            for epoch in (6,7):
                result,key=invoke(dict(q,epoch=epoch))
                check(key is None and result==dict(schema=1,request=q['request'],status='unavailable'))
            obj['revision']=value
            count+=1
    print('空组合显式修订逐处改错',count,'项，分别核当代与旧代，回位与原词同验')


def observation_test():
    req=lesson('B')['comparison_request']()
    for env in ('','stats_early','stats_wider','stats_wider_fixed','stats_different_loss',
                'stats_order_missing','stats_cutoff_order_missing','stats_precedes','stats_late'):
        wide=env.startswith('stats_wider')
        fixed=env=='stats_wider_fixed'
        cutoff=5003 if wide else 5001
        effective=4999 if fixed else 5000
        available=wide or env in ('','stats_early','stats_different_loss')
        for at in (4999,5000,5001):
            for activate in (4999,5000):
                q=deepcopy(req)
                c=q['query']['context']
                c['at_ms']=at
                c['state']['effective_ms']=activate
                x,key=invoke(q,env)
                edge=read66(q,x,env,receipt=key)
                scan=edge['sample_scan']
                hit=available and at==5000 and activate==effective
                check(scan['selector']==c and scan['conditions']==env)
                check(scan['point_ms']==at and scan['window']==[at,at+1])
                check(scan['cutoff_ms']==cutoff and scan['hits']==int(hit))
                check(('sample' in edge)==hit and (scan['source'] is not None)==hit)
                if hit:
                    s=edge['sample']
                    check(s['at_ms']==at and s['source']['id']==scan['actual_source']==scan['source'])
                    check((s['at_ms'],s['event_seq'])<(s['known_ms'],s['known_seq'])<
                          (s['cutoff_ms'],s['cutoff_seq']))
    q=deepcopy(req)
    q['query']['context']['state']['effective_ms']=4999
    original,k=invoke(q,'stats_wider')
    for env,hits in [('stats_wider_fixed',1),('stats_wider',0),('stats_wider_fixed',1)]:
        x,key=invoke(q,env)
        tr=read66(q,x,env,receipt=key)
        check(tr['sample_scan']['hits']==hits and tr['sample_scan']['cutoff_ms']==5003)
        if hits:
            check(any(p['locator']=='/variants/OBS1-late-fix' for p in x['proof']))
            refused(q,x,env,k)
        check(read66(q,original,'stats_wider',receipt=k)['sample_scan']['hits']==0)
    blocked,key=invoke(q,'stats_hit_revoked')
    check(blocked['status']=='unavailable' and key is None)
    print('受控观察 54 组点读与区间、同刻序、实际截止、空读补件与撤回复核')



def ferry_test(items):
    # 先从原表和口径独立判，再查 E 实际交付的两种读取及回查定位。
    e=lesson('E')
    protocol=BASE/'outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md'
    lines=protocol.read_text(encoding='utf-8').splitlines()
    check('采用指在安全时段内经外路启动' in lines[6] and '允许等时' in lines[6])
    check('FG-02 / B' in lines[12] and '途中受阻' in lines[12])
    with (W/'opportunities.csv').open(encoding='utf-8',newline='') as f:
        rows={r['match']+'/'+r['opportunity']:r for r in csv.DictReader(f)}
    check(len(rows)==7)
    b='FG-02/B'
    q=items['w3']
    out,key=invoke(q)
    edge=read66(q,out,receipt=key)['counter_scan']
    check(edge['source']=='opportunities.csv#4' and edge['outcome']['point_ms']==3000)
    check(edge['choice']['window']==[-46000,-41999] and edge['choice']['point_ms'] is None)
    check(edge['choice']==e['rejudge']()['rows'][b]['reads']['frozen'])
    for env in ('counter_no_choice','counter_no_protocol','counter_hidden',
                'counter_no_arrival','counter_no_task'):
        x,k=invoke(q,env)
        check('counter' not in x['data']['facts'] and 'requires' in x['data']['facts'])
        check(not any(p['ref']['id']=='counter' for p in x['proof']))
        check(read66(q,x,env,receipt=k)['counter_scan'] is None)
        refused(q,x,env,key)
    check(reply(dict(q,reader='session-B',epoch=9),RECOVER)['data']==out['data'])
    for delay in (0,1,4000,4001,6000,6001,7000,7001,18001):
        for all_windows,shared in ((False,False),(False,True),(True,False)):
            actual=e['rejudge'](delay,all_windows=all_windows,shared=shared)
            for k,r in rows.items():
                lo,hi=int(r['ready_rel_s'])*1000,-int(r['outer_s'])*1000
                shifted=hi-(delay if all_windows or k=='FG-01/A' else 0)
                qualifies=lo<=shifted
                mark=r['adopt']
                label=('unknown' if mark=='yes' and shifted<hi else mark) if qualifies else None
                got=actual['rows'][k]
                check(got['eligible']==qualifies and got['original']==mark and got['timely']==label)
                check(got['arrived_rel_ms']==(int(r['arrive_rel_s'])*1000 if r['arrive_rel_s'] else None))
                choice=got['reads']['frozen']
                check(choice['window']==[lo,hi+1] and choice['purpose']=='frozen')
                current=got['reads']['revised']
                if qualifies:
                    check(current['purpose']=='revised' and current['window']==[lo,shifted+1])
                    check(choice['fingerprint']!=current['fingerprint'])
                else:
                    check(current is None and got['window'] is None)
            old,new=actual['frozen'],actual['revised']
            if not delay:
                for view in (old,new):
                    check(view['adopt']==[4,6] and view['occurrence']==[3,5])
            elif not all_windows and delay>6000:
                for view in (old,new):
                    check(view['adopt']==[4,5] and view['occurrence']==[3,4])
            elif all_windows and delay in (6001,7001):
                n=4 if delay==6001 else 3
                check(old['adopt']==old['occurrence']==[3,n])
                check(new['adopt']==new['occurrence']==[0,n-3])
                check(new['bounds']==new['game_bounds']==[[0,n],[3,n]])
                check(new['unknown']==['FG-02/A','FG-03/A','FG-04/A'])
                check(new['unknown_games']==['FG-02','FG-03','FG-04'])
            elif all_windows and delay==18001:
                check(new['bounds'] is None and new['game_bounds'] is None)
    for point,wait,outcome in [(-43000,4000,'yes'),(-42000,3000,'no'),(-41000,2000,None)]:
        check(point+int(rows[b]['outer_s'])*1000+wait==int(rows[b]['arrive_rel_s'])*1000)
        try:
            updated=e['rejudge'](1,exact={b:point})['rows'][b]
        except ValueError:
            check(outcome is None)
            continue
        check(outcome and updated['timely']==outcome)
        check(updated['reads']['supplement']['point_ms']==point)
        restored=e['rejudge'](1,exact={b:point},revoked=[b])['rows'][b]
        check(restored['timely']=='unknown' and restored['original']=='yes')
    for params in ({'protocol':False},{'withdrawn':[b]}):
        blocked=e['rejudge'](0,**params)['rows'][b]
        check(blocked['timely']==blocked['original']=='unknown' and blocked['arrived_rel_ms']==3000)
    print('七窗三种重切与重判，九个增时值，按期启动的反例、补证、撤证与恢复已核')



def side_test(items):
    # 保持原请求结构，只改一侧的原件、发布组合或读者代次。
    def expect(req,env,status):
        x,key=invoke(req,env)
        if x['status']!=status:
            raise AssertionError((req['request'],env,req['scopes'],x['status'],status))
        if status in ('unavailable','refresh_scope','invalid_request'):
            check(key is None and x==dict(schema=1,request=req['request'],status=status))
        else:
            check(read66(req,x,env,receipt=key)['inputs']==x['scopes'])
    archive=case_messages()
    selection=[(r,g) for k,g,r,_ in cases() if k in ('success','port') and r['request'] not in
               ('s1','s2','d6','m7','m9','w9')]
    selection+=[(r,'') for r in (load(HERE/'resume.json')['request'],lesson('B')['comparison_request'](),
                                term_pair_request())]
    for route in ('outer','short'):
        state=dict(route=route,terrain=ref('TerrainType','road'),clear=True,party=4,same_speed=True)
        c=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),at_ms=1512000,
               scenario_mode='hypothetical',state=state)
        q=dict(items['h1'],request='travel1',ref=ref('GameRule',route+'1'),
               query=dict(mode='evaluate',field='route.travel_ms',context=c))
        selection.append((q,''))
        q_travel=q
    selection+=[(row['request'],row['given']) for row in archive if row['expect']['status']=='ok'
                and row['request']['query']['mode'] in ('case','return')]
    selection+=[(dict(items['w'+str(i)],return_to=None),'') for i in range(6)]
    wrong=0
    for r,env in selection:
        old=r['epoch']
        for i,registered in enumerate(r['scopes']):
            for alternate in (scope(1),scope(2),map_scope(),scope(1,True)):
                if alternate['source']==registered['source']:
                    continue
                for kind in ('keep','switch','missing'):
                    for epoch in (old,old-1):
                        q=deepcopy(dict(r,epoch=epoch))
                        side=q['scopes'][i]
                        side.update(source=alternate['source'],source_sha256=alternate['source_sha256'])
                        if kind=='switch':
                            side.update({k:alternate[k] for k in COMBINATION})
                        if kind=='missing':
                            side.update(dict.fromkeys(COMBINATION))
                        expect(q,env,'unavailable')
                        wrong+=1
            q=deepcopy(r)
            side=q['scopes'][i]
            other=scope(2 if registered['build']==scope(1)['build'] else 1)
            side.update({k:other[k] for k in COMBINATION})
            expect(q,env,'refresh_scope')
            side.update(dict.fromkeys(COMBINATION))
            expect(q,env,'build_required')
            expect(dict(q,epoch=old-1),env,'refresh_scope')
            expect(q,REVOKE,'unavailable')
            expect(q,'revoke_right' if i else 'revoke_left','unavailable')
            side['source']['revision']=999
            expect(q,env,'unavailable')
            expect(dict(q,epoch=old-1),env,'unavailable')
    for mode in ('standard','custom'):
        for uid in ('coast1','coast2'):
            base=map_request(uid,mode=mode)
            for issued in (scope(1),scope(2),map_scope()):
                for blank in (True,False):
                    for epoch in (6,7):
                        q=dict(base,scopes=[deepcopy(issued)],epoch=epoch)
                        if blank:
                            q['scopes'][0].update(dict.fromkeys(COMBINATION))
                        if issued['source']==scope(2)['source']:
                            answer='unavailable'
                        elif epoch==6 or mode!=mode_of(issued):
                            answer='refresh_scope'
                        else:
                            answer='build_required' if blank else reply(base)['status']
                        expect(q,'',answer)
                        expect(q,'map_denied','unavailable')
    for registered in (scope(1),scope(2),map_scope()):
        q=dict(items['s1'],scopes=[deepcopy(registered)],
               query=dict(mode='search',term='未收录',type=None,examples=False))
        expect(q,'','ok')
        q['scopes'][0].update(dict.fromkeys(COMBINATION))
        expect(q,'','build_required')
    for r in [items['t1'],items['h1'],load(HERE/'resume.json')['request'],
              lesson('B')['comparison_request'](),q_travel]:
        expect(r,REVOKE,'unavailable')
        restored=dict(r,reader='session-B',epoch=9)
        expect(restored,RECOVER,'ok')
    print('六端逐侧错源',wrong,'次均拒，不签凭据。合法缺版、错配、共享地图、重授与空查分验')



def research_test(items):
    # 用当期两座初闲实验室和手算的串、并行工期作对照。不给求值器传预期。
    def solve(actor=None,done='',at=0,food=90,gold=100,deadline=45000,env=''):
        r=deepcopy(items['t3'])
        c=r['query']['context']
        c.update(actor=ref('Civilization',actor) if actor else None,at_ms=at)
        c['state'].update(food=food,gold=gold,deadline_ms=deadline,
                          completed=[ref('Technology',t) for t in done])
        out,key=invoke(r,env)
        trace=read66(r,out,env,receipt=key)
        s=trace['route_scan']
        check(stable(s['selector'])==stable(c) and s['conditions']==env)
        check(s['catalog_complete']==(env!='route_open'))
        check(s['exhaustive']==(actor is not None or env!='route_open'))
        check(set(s['candidates'])==({actor} if actor else {'a','b'}))
        check(set(s['completed'])==set(done))
        check('route-open' in s['reads'] if env=='route_open' else 'route-catalog' in s['reads'])
        for uid,read in s['reads'].items():
            check(read['ref']==ref('Evidence',uid) and read['consumers'])
            src=BASE/read['file']
            if uid=='work-cost':
                check(src==W/'vectors.json')
                expected=deref(load(src),'/tech')
                expected.pop('expected')
            else:
                check(src==HERE/'12B-route.json')
                expected=deref(load(src),'/teaching/'+uid)
            check(stable(read['value'])==stable(expected))
        supports={p['ref']['id']:[t.removeprefix('/data/') for t in p['supports']] for p in out['proof']}
        check(supports==s['supports'])
        check(all(paths==['/query/context','/ref'] for paths in trace['parameters'].values()))
        check('route_scan' not in out)
        return r,out,key,s

    for done,reason in [('B',{'a':'missing_prerequisite','b':'missing_prerequisite'}),
                        ('ABCD',{'a':'forbidden_D','b':'exclusive_BC'})]:
        r,o,key,trace=solve(done=done)
        check(o['status']=='conflict' and o['data']==dict(gap='completed',limitations=['actor']))
        check(trace['common_missing']==({'B':['A']} if done=='B' else {}))
        check(not o['proof'] and 'parameters' not in o and not trace['decision']['compatible'])
        for actor in ('a','b'):
            row=trace['candidates'][actor]
            check(reason[actor] in row['reasons'] and 'finish_ms' not in row)
            check('tech-'+actor in trace['reads'] and 'route-'+actor not in trace['reads'])
            single=solve(actor,done)[1]
            check(single['status']=='conflict' and single['data']=={'gap':'completed'})
        check('tech-common' in trace['reads'] and 'work-cost' not in trace['reads'])
        if done=='B':
            original,first,old=r,o,key
        else:
            check(o==first)
            refused(r,o,'',old)
            refused(original,first,'',key)
    check(solve(done='B',env='route_open')[1]['status']=='conflict')
    check(solve(done='ABCD',env='route_open')[1]['data']=={'gap':'actor'})
    check(solve(done='AB')[1]['data']=={'gap':'actor'})
    check(solve(done='D',food=0,gold=0,deadline=0)[3]['candidates']['b']['finish_ms']==0)

    count=0
    for actor in (None,'a','b'):
        for done in ('','A','AB','AC'):
            for at,deadline in ((3000,45000),(3001,45000),(0,41999),(0,42000),(0,45000),(0,None)):
                for food,gold in ((90,100),(90,60),(0,0),(0,100)):
                    r,o,key,trace=solve(actor,done,at,food,gold,deadline)
                    expected={}
                    for name,item in trace['candidates'].items():
                        if name=='a':
                            span={'':42000,'A':30000,'AB':30000,'AC':20000}[done]
                            due=dict(food={'':90,'A':50,'AB':0,'AC':50}[done],gold=0 if done=='AC' else 60)
                        else:
                            span=45000
                            due=dict(food=0,gold=100)
                        late=deadline is not None and at+span>deadline
                        short=food<due['food'] or gold<due['gold']
                        expected[name]=(not (late or short),late,short)
                        check(item['finish_ms']==at+span and item['due']==due)
                        check(item['within_deadline']==(None if deadline is None else not late))
                        check(item['affordable']==(not short))
                    result=o['data']
                    if actor:
                        viable,late,short=expected[actor]
                        check(o['status']=='ok' and result['hypothesis']['feasible']==viable)
                        if short:
                            check(('shortage' in result['hypothesis']) and
                                  (result['hypothesis'].get('within_deadline') is False)==late)
                    else:
                        known=dict(gap='actor')
                        if not any(x[0] for x in expected.values()):
                            joint=dict(feasible=False)
                            if all(x[1] for x in expected.values()):
                                joint['within_deadline']=False
                            if all(x[2] for x in expected.values()):
                                joint['affordable']=False
                            known['hypothesis']=joint
                        check(o['status']=='unverified' and result==known)
                    count+=1
    # 甲恰到但缺食，乙够钱但迟。两者不能共用一条否决理由。
    check(solve(at=3000,food=89)[1]['data']==dict(gap='actor',hypothesis=dict(feasible=False)))
    check(solve(at=3001,env='route_open')[1]['data']=={'gap':'actor'})
    check(solve(actor='b',at=3001,env='route_open')[1]['data']['hypothesis']['feasible'] is False)
    check(solve(done='ABC',at=1,deadline=0)[1]['data']['hypothesis']['within_deadline'] is False)
    print('同次排程、两类冲突、未穷尽目录与合并否决，文明、起点、截止、先修和余额组合',count)



def control_test(items):
    # 授权变化先对实际涉及的读取侧判定。其余情况必须照原范围取件。
    queries=[items[k] for k in ('w0','w1','w2','w3','w4','w5','t1','t2','t3','t4','h1','s2','d1','m1')]
    queries+=[term_pair_request(),map_request(),map_request(mode='custom'),
              lesson('B')['comparison_request'](),load(HERE/'resume.json')['request']]
    checked=0
    for req in queries:
        n=len(req['scopes'])
        for bits in range(2**n):
            for missing in (False,True):
                q=deepcopy(req)
                for i,s in enumerate(q['scopes']):
                    s['read_mode']='historical' if bits & (1<<i) else 'current'
                    if missing:
                        s.update(dict.fromkeys(COMBINATION))
                baseline=reply(q)
                check('data' in baseline)
                for env,denied,refresh in (('current_changed',False,bits!=2**n-1),
                           ('right_changed',False,n==2 and not bits&2),
                           ('history_denied',bits!=0,False),
                           ('revoke_right',n==2,False),('revoke_left',True,False),
                           ('expired_rights',True,False)):
                    for epoch in (6,7):
                        r=dict(q,epoch=epoch)
                        out,key=invoke(r,env)
                        if denied or refresh or epoch==6:
                            expected='unavailable' if denied else 'refresh_scope'
                            check(key is None and out==dict(schema=1,request=r['request'],status=expected))
                        else:
                            check(stable(out)==stable(baseline))
                            trace=read66(r,out,env,receipt=key)
                            check(trace['environment']==env)
                            for name in ('sample_scan','route_scan','resume_scan'):
                                if name in trace:
                                    check(trace[name]['conditions']==env)
                            if q['query'].get('field')=='map.options' and not missing:
                                check(trace['map_scenario']=='base')
                        checked+=1
                for reader,epoch,env in (('session-B',9,RECOVER),('session-C',12,RESTORE)):
                    r=dict(q,reader=reader,epoch=epoch)
                    out,key=invoke(r,env)
                    check(out['status']==baseline['status'] and out.get('data')==baseline['data'])
                    check(read66(r,out,env,receipt=key)['epoch']==epoch)
                    refused(r,out,'',key)
    for food in (49,50):
        r=load(HERE/'resume.json')['request']
        c=r['query']['context']
        c['state']['food']=food
        out,key=invoke(r,'C1-resume')
        tr=read66(r,out,'C1-resume',receipt=key)
        scan=tr['resume_scan']
        check(tr['resume_funded']==(food==50))
        check(scan['due']=={'food':50,'gold':60} and scan['selector']==c)
        check(scan['work']=={'A':12000,'B':20000,'C':30000})
        check('work-cost' in scan['reads'] and 'tech-common' in scan['reads'])
        check(('finish_ms' in out['data']['hypothesis'])==(food==50))
    print('当前与历史侧控制变化',checked,'次，另外复验两种重获权及在研实取费用')



def correction_test(items):
    # 从事件指向的原登记及字段倒查同次凭据，不能从公开 proof 猜测排除过程。
    applications={}
    for label,code,completed in [('甲','t1',''),('乙','t2',''),('两路','t3',''),
                                 ('先修','t3','B'),('互斥','t3','ABCD'),('续排','resume','')]:
        req=deepcopy(items[code]) if code!='resume' else load(HERE/'resume.json')['request']
        req['query']['context']['state']['completed']=[ref('Technology',x) for x in completed]
        out,receipt=invoke(req)
        applications[label]=(req,out,receipt)
    def dependents(uid):
        affected={}
        for label,(q,out,receipt) in applications.items():
            record=read66(q,out,receipt=receipt)
            scan=record.get('route_scan') or record['resume_scan']
            read=scan['reads'].get(uid)
            if read:
                check(scan['book']['recording']=='book1' and scan['book']['revision']==1)
                check(read['ref']==ref('Evidence',uid) and read['consumers'])
                affected[label]=read['consumers']
        return affected
    check(set(dependents('tech-common'))==set(applications))
    check(set(dependents('tech-b'))=={'乙','两路','先修','互斥'})
    check(set(dependents('route-b'))=={'乙','两路'})
    check(set(dependents('work-cost'))=={'甲','乙','两路','续排'})
    check(set(dependents('slots'))=={'甲','乙','两路','续排'})
    print('从六份原读取分别倒查共同先修、乙限制、乙路线、费用与槽，受影响项 6/4/2/4/4')


def name_checks(items):
    conflicts={'left','right','repeat','disagree','title','title_right','stat','stat_right','mixed'}
    uncertain={'missing','mapping_denied','unscoped','homonym'}
    word_only={'alias','index','word'}
    scenarios=conflicts|uncertain|word_only|{'no_name','no_stat','continued','restored'}
    material=lesson('A')
    check({'name_'+s for s in scenarios}<=material['NAME_CASES'])
    pair=term_pair_request()
    old=name_entry()
    tech=items['s2']
    index=items['s1']
    unit=dict(index,query=dict(index['query'],type='UnitType'))
    left=items['d5']
    focus=dict(side=1,member=ref('UnitType','u2'))
    right=dict(left,query=dict(left['query'],focus=focus))
    proof='/units/titleProof'
    count=0
    def take(x,g):
        nonlocal count
        out,key=invoke(x,g)
        manifest=read66(x,out,g,receipt=key)
        scan=manifest['name_scan']
        uses=scan['uses']
        check(scan['conditions']==g and uses[0]['start']==0)
        check(all(step['start']<step['end'] for step in uses))
        check(all(a['end']==b['start'] for a,b in zip(uses,uses[1:])))
        check(uses[-1]['end']==len(scan['events']))
        check('name_scan' not in out)
        count+=1
        return out,scan

    for case in sorted(scenarios):
        g='name_'+case
        status='conflict' if case in conflicts else 'unverified' if case in uncertain else 'ok'
        pairing='continued' if case=='continued' else 'renamed'
        names,scan=take(pair,g)
        data=names['data']
        pstatus='unverified' if case=='no_stat' else status
        check(names['status']==pstatus)
        values=data['facts']
        check(values['left']['value']==30)
        if case in ('mixed','no_stat'):
            check('right' not in values)
        else:
            check(values['right']['value']==35)
        check(('names' in values)==(case not in
              ('title','title_right','stat','stat_right','no_stat','no_name')))
        if pstatus=='ok':
            check(data['derived']['delta']['value']==5 and data['derived']['mapping']==pairing)
        else:
            check('derived' not in data)
        check(any(p['ref']['id']=='titleProof' for p in names['proof'])==(pstatus=='ok'))
        diff=[e for e in scan['events'] if e['op']=='diff']
        check(diff)
        for e in diff:
            if case=='mapping_denied':
                for path in (proof,'/units/edges'):
                    check(path not in e['reads'] and e['skipped'][path]=='not_authorized')
            else:
                read=e['reads'][proof]
                check(read['present'] and read['locator']==proof and read['file']=='12A-origin.json')
                rows=read['value']
                check(len(rows)==(2 if case in ('repeat','disagree')
                                  else 0 if case in ('missing','homonym') else 1))
                if case in ('left','right'):
                    check(rows[0][2:] == (['旧卫','先遣'] if case=='left' else ['斥候','新卫']))
        wrong=dict(pair,query=dict(pair['query'],unit='ms'))
        no_delta,why=take(wrong,g)
        check(no_delta['status']==('conflict' if status=='conflict' else 'unverified'))
        check('derived' not in no_delta['data'] and why['unit_mismatch'])
        check(no_delta['data']['facts']==values and 'unit' in no_delta['data']['gap'])
        if case=='mixed':
            check(set(no_delta['data']['gap'])=={'unit','mapping','profile'})

        for x in (left,right,items['d7']):
            directory,history=take(x,g)
            check(directory['status']==status)
            changes=directory['data']['facts']['changes']
            links=[row for row in changes if any(obj['id'] in ('u1','u2')
                                               for obj in row['left']+row['right'])]
            check(links and all(row['change']==(pairing if status=='ok' else 'unpaired')
                                for row in links))
            check(any(p['ordinal']==2 for p in history['pairs'])==(status=='ok'))
            if case=='mixed':
                check(set(directory['data']['gap'])=={'lineage_conflict','lineage_unproven'})
        for key,change in [('d1','added'),('d2','removed')]:
            other,_=take(items[key],g)
            if key=='d2' and case=='unscoped':
                check(other['status']=='unverified')
            else:
                check(other['status']=='ok' and other['data']['facts']['changes'][0]['change']==change)

        present=(case not in conflicts|uncertain|word_only or case=='homonym')
        a,sc=take(tech,g)
        check(a['data']['facts']['candidates']==[ref('Technology','t1')])
        check(not any(proof in e['reads'] for e in sc['events']))
        a,sc=take(index,g)
        check(a['status']==('choose_identity' if present else 'ok'))
        a,sc=take(unit,g)
        check(a['data']['facts']['candidates']==([old['ref']] if present else []))
        if case in ('homonym','continued'):
            check(not any(proof in e['reads'] for e in sc['events']))
        back=frozen(old,'class',7)
        result=reopen(back,old,'class',7,g)
        if present:
            opened,used=take(old,g)
            check(result['return_to']==old['return_to'])
            check(opened['data']['facts']['name']==('斥候' if case in ('homonym','continued') else '先遣'))
            check([u['consumer'] for u in used['uses']]==['entry','return_to','definition'])
        else:
            check(result=={'status':'unavailable'})
            for epoch in (6,7):
                failed,key=invoke(dict(old,epoch=epoch),g)
                check(failed['status']=='unavailable' and len(failed)==3 and key is None)
        if case not in ('homonym','continued','word','index'):
            direct=name_entry('先遣')
            ok,seen=take(direct,g)
            check(ok['status']=='ok' and not any(proof in e['reads'] for e in seen['events']))
            via_alias=dict(direct,return_to=old['return_to'])
            check((reply(via_alias,g)['status']=='ok')==present)
    print('名称两端、两向焦点、全册和旧称',len(scenarios),'组，同次有据调用',count)


def name_pages_test(items):
    pages=0
    d=items['d7']
    search=items['s1']
    pair=term_pair_request()
    root=name_entry()
    for r,key in ((d,'changes'),(search,'candidates')):
        for given in ('','name_left','name_mixed','name_continued','name_homonym',
                      'name_mapping_denied','name_unscoped','name_no_name','name_restored'):
            whole=reply(r,given)
            target=whole['data']['facts'][key]
            for size in (1,2,3):
                x=dict(r,page_size=size)
                seen=[]
                while True:
                    out,token=invoke(x,given)
                    scan=read66(x,out,given,receipt=token)['name_scan']
                    page=scan['page']
                    rows=out['data']['facts'][key]
                    check(page['start']==len(seen) and page['end']==len(seen)+len(rows))
                    check(page['total']==len(target) and page['last']==rows[-1])
                    check(out['status']==whole['status'] and out==reply(x,given))
                    if key=='changes':
                        for i,row in enumerate(rows):
                            path=f'/data/facts/changes/{i}/change'
                            ids=[p['ref']['id'] for p in out['proof']
                                 if path in p['supports'] and p['ref']['id'].startswith('pair-')]
                            wanted={'added':0,'removed':1,'continued':2,'renamed':2}.get(row['change'])
                            check(ids==([] if wanted is None else [f'pair-d7-{wanted}']))
                    seen.extend(rows)
                    pages+=1
                    if not out['next']:
                        break
                    check(len(seen)<len(target))
                    x=dict(x,request='next',cursor=out['next'])
                check(seen==target)
        first=dict(r,page_size=1)
        follow=dict(first,cursor=reply(first)['next'])
        check(follow['cursor'])
        check(reply(follow,'name_no_name')['status']=='refresh_scope')
        check(reply(dict(follow,epoch=6))['status']=='refresh_scope')
        check(reply(dict(follow,page_size=2))['status']=='refresh_scope')
        check(reply(follow,REVOKE)['status']=='unavailable')
        check(reply(dict(follow,epoch=9,reader='session-B'),RECOVER)['status']=='refresh_scope')
        historical=dict(first,scopes=[dict(s,read_mode='historical') for s in first['scopes']])
        cont=dict(historical,cursor=reply(historical)['next'])
        check(reply(cont,'current_changed')==reply(cont))
        check(reply(cont,'history_denied')['status']=='unavailable')

    for r,g,h in ((pair,'name_left','name_right'),(d,'name_repeat','name_disagree'),
                  (root,'','name_no_name'),(search,'name_missing','name_mapping_denied')):
        a,ak=invoke(r,g)
        b,bk=invoke(r,h)
        check(a==b)
        v=position66(r,a,g,receipt=ak)
        w=position66(r,b,h,receipt=bk)
        check(v!=w)
        check(reopen(frozen(r,'class',v),r,'class',w,h)==dict(status='refresh_scope'))
        refused(r,a,h,ak)
        refused(r,b,g,bk)
    for x in (search,pair,d,root,items['d5']):
        normal=reply(x)
        for g in ('name_typo',REVOKE,'revoke_left','expired_rights'):
            denied,key=invoke(dict(x,epoch=6),g)
            check(key is None and denied['status']=='unavailable' and len(denied)==3)
        if x['op']=='diff':
            check(reply(x,'revoke_right')['status']=='unavailable')
        for epoch,reader,g in [(9,'session-B',RECOVER),(12,'session-C',RESTORE)]:
            fresh=dict(x,epoch=epoch,reader=reader)
            out,token=invoke(fresh,g)
            check(normal['data']==out['data'] and normal['status']==out['status'])
            check(read66(fresh,out,g,receipt=token)['epoch']==epoch)
            check(reply(x,g)['status']=='refresh_scope')
            refused(fresh,out,'',token)
    print('名称全册和词表分页',pages,'页，等答异据、回位、受限、换件与新权分别核验')


def directory_evidence_test(items):
    # 隔离的课堂副本，删除登记项后仍从原 F 入口实查，不改外部模块或磁盘上的原件。
    isolated=runpy.run_path(str(HERE/'12F.py'))
    local=isolated['lesson']('A')
    use=isolated['invoke']
    source=local['name_fixture'].__globals__
    initial=source['origin']
    current=initial()
    source['origin']=lambda:deepcopy(current)
    first=dict(items['d7'],page_size=1)
    old,token=use(first)
    old_page=dict(first,cursor=old['next'])
    for side,member in enumerate(('old','new')):
        current=initial()
        current['units']['released'][side].remove(member)
        check(use(old_page)[0]['status']=='refresh_scope')
        for x in (items['d5'],items['d7']):
            for focus in (None,dict(side=0,member=ref('UnitType','u1')),
                           dict(side=1,member=ref('UnitType','u2'))):
                q=dict(x,page_size=1,query=dict(x['query'],focus=focus))
                g=DIRECTORIES[int(x['request'][-1])-1]
                seen=[]
                for _ in range(2):
                    out,key=use(q,g)
                    info=isolated['read66'](q,out,g,receipt=key)['name_scan']
                    check(info['membership']['sides']==current['units']['released'])
                    seen.extend(p for p in out['proof'] if p['ref']['id'].startswith('pair-'))
                    if not out['next']:
                        break
                    q=dict(q,cursor=out['next'])
                only,=seen
                expected='pair-d5' if x['request']=='d5' else 'pair-d7-2'
                check(only['ref']==ref('Evidence',expected))
                check(only['supports']==['/data/facts/changes/0/change'])
        missing=items['d2' if not side else 'd1']
        check(use(dict(missing,epoch=6))[0]['status']=='unavailable')
    for side,member in enumerate(('u1','u2')):
        current=initial()
        current['units']['released'][side].remove(member)
        for epoch in (6,7):
            for x in (term_pair_request(),name_entry()):
                out,key=use(dict(x,epoch=epoch))
                check(out['status']=='unavailable' and key is None)
    current=initial()
    check(use(first)[0]==old)
    check(isolated['read66'](first,old,receipt=token)['hits']==1)
    print('删去先序项，两个目录各试三种焦点并逐页核原依据。删去任一主体，旧称和差值均停止')


def mode_test():
    # 隔离副本。以教学原行独立拼装不同输入次序，不预置返回值。
    f=runpy.run_path(str(HERE/'12F.py'))
    a=f['lesson']('A')
    context=a['name_fixture'].__globals__
    original=context['origin']()
    current=deepcopy(original)
    member=ref('Map','coast1')
    i,=[n for n,v in enumerate(original['words']['G1']) if v['id']=='coast1']
    row=original['words']['G1'][i]
    standard,custom=[dict(row,modes=[m],meaning=m+' 教学释义') for m in ('standard','custom')]
    calls=0
    def read():
        nonlocal calls
        calls+=1
        return deepcopy(current)
    context['origin']=a['origin']=read
    def set_book(records):
        nonlocal current
        current=deepcopy(original)
        current['words']['G1'][i:i+1]=deepcopy(records)
    def request(mode,term,field):
        r=map_request(mode=mode)
        r['query'].update(term=term,field=field)
        if field=='definition':
            del r['query']['setting']
        r['return_to']=dict(comeback('wiki',member),query='海岸',filters=dict(type='Map'),field=field)
        return r
    def read_once(q,g=''):
        before=calls
        out,token=f['invoke'](q,g)
        check(calls==before+1)
        record=f['read66'](q,out,g,receipt=token)
        return out,record['name_scan'],token
    def row_at(scan,position):
        ptr='/words/G1/'+str(i+position)
        for e in scan['events']:
            if e['op']=='search':
                check([m['word'] for m in e['decision']['selected'] if m['ref']==member]==[ptr])
                check(e['reads'][ptr]['value']==current['words']['G1'][i+position])
            elif e['op'] in ('definition','map_query'):
                check(e['decision']['word']==ptr)
        return ptr
    wrong_revision=dict(row,revision=True,meaning='错修订')
    trials=[
        ([row],0,0),
        ([standard,custom],0,1),([custom,standard],1,0),
        ([standard,standard,custom],None,2),([custom,custom,standard],2,None),
        ([standard],0,None),([custom],None,0),
        ([wrong_revision,row],1,1),([dict(row,modes=None),row],1,1),
        ([dict(row,modes='standard'),row],1,1),([dict(row,modes=['unknown']),row],1,1),
        ([dict(standard,meaning=''),standard,custom],None,2),
        ([dict(custom,code='bad'),custom,standard],2,None),
    ]

    count=0
    for records,s,c in trials:
        set_book(records)
        for mode,pos in [('standard',s),('custom',c)]:
            for term in ('海岸','coast'):
                point=request(mode,term,'definition')
                options=request(mode,term,'map.options')
                search=dict(point,ref=None,return_to=None,
                            query=dict(mode='search',term=term,type='Map',examples=False))
                lst,scan,_=read_once(search)
                check((member in lst['data']['facts']['candidates'])==(pos is not None))
                check(ref('Map','coast2') in lst['data']['facts']['candidates'])
                direct=a['definition']('G1',term,member,mode=mode,raw=current)
                count+=1
                if pos is None:
                    check(direct==('unavailable',None))
                    for q in (point,options):
                        for epoch in (6,7):
                            out,t=f['invoke'](dict(q,epoch=epoch))
                            check(out['status']=='unavailable' and len(out)==3 and t is None)
                    continue
                ptr=row_at(scan,pos)
                out,trace,key=read_once(point)
                row_at(trace,pos)
                chosen=records[pos]
                facts={k:chosen[k] for k in ('code','name','meaning','modes')}
                check(direct==('ok',dict(facts=facts)) and out['data']==direct[1])
                check(out['proof'][0]['locator']==ptr)
                event,=[e for e in trace['events'] if e['op']=='definition']
                check(event['reads'][ptr]['value']==chosen)
                view=f['position66'](point,out,receipt=key)
                mark=f['frozen'](point,'class',view)
                check(f['reopen'](mark,point,'class',view)['return_to']==point['return_to'])
                mapped,history,_=read_once(options)
                row_at(history,pos)
                match,=[e for e in history['events'] if e['op']=='map_query']
                choices=mapped['data']['facts']['options']
                expected=[('small',100),('wide',160)] if mode=='standard' else [('c1',0)]
                check([(v['option'],v['food']['value']) for v in choices]==expected)
                check(mapped['proof'][0]['locator']=='/maps/coast1')
                paths=['/maps/coast1/profiles/'+str(n) for n in ([0,1] if mode=='standard' else [2])]
                check(match['decision']['profiles']==paths)

    set_book([standard,custom])
    point=request('standard','海岸','definition')
    first=dict(request('standard','海岸','map.options'),page_size=1)
    opened,_,key=read_once(point)
    view=f['position66'](point,opened,receipt=key)
    back=f['frozen'](point,'class',view)
    one,_,_=read_once(first)
    check(one['next'] and one['data']['facts']['options'][0]['option']=='small')
    nxt=dict(first,cursor=one['next'])
    second,_,_=read_once(nxt)
    check(second['next'] is None and second==f['reply'](nxt))
    check(second['data']['facts']['options'][0]['option']=='wide')
    check(f['reply'](dict(nxt,scopes=[map_scope()]))['status']=='refresh_scope')
    check(f['reply'](dict(nxt,query=dict(nxt['query'],setting=dict(nxt['query']['setting'],mode='custom'))))['status']=='refresh_scope')
    for q in (point,nxt):
        check(f['invoke'](q,REVOKE)[0]['status']=='unavailable')
        check(f['reply'](dict(q,epoch=9,reader='session-B'),RECOVER)['status']==
              ('ok' if q is point else 'refresh_scope'))
    check(f['reopen'](back,point,'class',view,REVOKE)=={'status':'unavailable'})
    set_book([custom,standard])
    moved,_,mkey=read_once(point)
    check(moved['data']==opened['data'] and moved['proof']!=opened['proof'])
    other=f['position66'](point,moved,receipt=mkey)
    check(f['reopen'](back,point,'class',other)=={'status':'refresh_scope'})
    check(f['reply'](nxt)['status']=='refresh_scope')
    set_book([standard,custom])
    current['maps']['coast1']['foodTotal']['w']=167
    check(f['reply'](nxt)['status']=='refresh_scope')
    fresh,_,_=read_once(first)
    check(f['reply'](dict(nxt,cursor=fresh['next']))['data']['facts']['options'][0]['food']['value']==167)
    set_book([standard,standard,custom])
    check(f['reply'](nxt)['status']=='unavailable')
    check(f['reopen'](back,point,'class',view)=={'status':'unavailable'})
    set_book([standard,custom])
    check(f['reply'](point)==opened)
    # 受控词条改动只影响该册实际涉及的条目，配置仍取本册。未知给定态不得回退。
    adjacent=sorted(a['NAME_CASES']|{'alias_revoked','hidden_tech','rename_G2'})
    for mode in ('standard','custom'):
        req=request(mode,'海岸','map.options')
        expected=f['reply'](req)
        for given in adjacent:
            out,trace,t=read_once(req,given)
            check(out==expected and trace['conditions']==given)
            check(f['read66'](req,out,given,receipt=t)['map_scenario']=='base')
        for given in ('map_typo','name_typo','other','map_denied'):
            for epoch in (6,7):
                out,t=f['invoke'](dict(req,epoch=epoch),given)
                check(out['status']=='unavailable' and t is None)
        check(f['reply'](dict(req,epoch=6),'map_food_missing')['status']=='refresh_scope')
        gap,trace,_=read_once(req,'map_food_missing')
        check(gap['data']['gap']=='food')
        check(all('food' not in v for v in gap['data']['facts']['options']))
        check(any(e['op']=='map_query' and e['decision']['simulated'] for e in trace['events']))
    print('独立词情境与两个模式的配置',2*len(adjacent),'次，未知场景与失权均拒绝')
    print('模式登记、行序、释义与配置',count,'组。逐次核实同册读取、精确原行、续查与回位')


def fixed_test(items):
    # 在独立实例改原件副本。保留外侧登记、规则、对应表、词条四种不同的核验义务。
    f=runpy.run_path(str(HERE/'12F.py'))
    a=f['lesson']('A')
    ctx=a['origin'].__globals__
    original=a['origin']()
    source=ctx['read']
    fixture=source(W/'fixture.json')
    current=deepcopy(original)
    ctx['origin']=a['origin']=lambda:deepcopy(current)
    ctx['read']=lambda p:deepcopy(fixture) if p.name=='fixture.json' else source(p)
    def ask(r,g=''):
        out,t=f['invoke'](r,g)
        if t is None:
            check('data' not in out and len(out)==3)
            return out,[]
        evidence=f['read66'](r,out,g,receipt=t)
        scan=evidence.get('layout_scan',{})
        if not scan:
            return out,[]
        check(scan['conditions']==g)
        events=scan['events']
        start=0
        for part in scan['uses']:
            check(part['start']==start and part['end']>start)
            start=part['end']
        check(start==len(events))
        for e in events:
            for ptr,item in e['reads'].items():
                check(ptr==item['locator'])
                file={'fixture.json':fixture,'12A-origin.json':current}[item['file']]
                if item['present']:
                    actual=deref(file,ptr)
                    if type(actual) is dict and 'fields' in item:
                        actual={k:actual[k] for k in item['fields'] if k in actual}
                    check(stable(actual)==stable(item['value']))
        return out,[e['op'] for e in events]

    count=0
    for build in ('G1','G2'):
        for change in ('duplicate','omit','language','code','id','move_code','another'):
            current=deepcopy(original)
            rows=current['vocabulary']
            words=current['words'][build]
            row,=[v for v in rows if v[:2]==[build,'GameRule'] and v[3]=='outer']
            word,=[v for v in words if v['id']==row[2]]
            if change=='duplicate':
                rows.append(row.copy())
            elif change=='omit':
                words.remove(word)
            elif change=='language':
                row[4]='xx'
            elif change=='code':
                row[3]='else'
            elif change=='id':
                row[2]=word['id']='another'
            elif change=='move_code':
                row[3]=word['code']='outer-new'
            else:
                rows.append(row.copy())
                rows[-1][2]='another'
                words.append(dict(word,id='another'))
            for key in ('w0','w1','w2','w3','w4','w5','m1','m2','m3','m4'):
                req=items[key]
                answer,ops=ask(req)
                stopped=(build=='G1' and change not in ('move_code','another') and key in ('w0','w1','w3'))
                if stopped:
                    check(answer['status']=='unavailable')
                    if key!='w0':
                        check(ask(dict(req,return_to=None))[0]['status']=='ok')
                else:
                    check(answer['status']=='ok' and 'layout' in ops)
                    check(answer==reply(req))
                count+=1

    for state in ('missing','duplicate','wrong_unit'):
        current=deepcopy(original)
        if state=='missing':
            current['routePairs']=[]
        elif state=='duplicate':
            current['routePairs']*=2
        else:
            current['routePairs'][0][2]='ms'
        for key in ('w1','w5'):
            out,ops=ask(items[key])
            check('pair' in ops and not any(p['ref']['id']=='pair' for p in out['proof']))
            check(out['status']==('unverified' if state=='missing' else 'conflict'))
            check(out['data']['gap']==(('mapping' if key=='w1' else 'mapping_missing')
                                       if state=='missing' else 'mapping_conflict'))
            if key=='w1':
                check('derived' not in out['data'] and set(out['data']['facts'])=={'left','right'})
            else:
                check('hypothesis' not in out['data'] and out['data']['derived']['base_slack']['value']==6000)

    def travel(road,clear):
        fields=dict(route=road,terrain=ref('TerrainType','road'),clear=clear,party=4,same_speed=True)
        context=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),at_ms=1512000,
                     scenario_mode='hypothetical',state=fields)
        return dict(items['h1'],request='travel',ref=ref('GameRule',road+'1'),
                    query=dict(mode='evaluate',field='route.travel_ms',context=context))
    graph=items['w3']
    counter=dict(graph,query=dict(graph['query'],relations=['counter']))
    for side in ('outer1','outer2','short1'):
        current=deepcopy(original)
        current['routeMembers']=[e for e in current['routeMembers'] if e['ref']['id']!=side]
        if side!='short1':
            for tag in ('w1','w5'):
                for epoch in (6,7):
                    check(ask(dict(items[tag],epoch=epoch))[0]['status']=='unavailable')
        if side=='outer1':
            for row in case_messages()[1:4]:
                check(ask(row['request'],row['given'])[0]['status']=='unavailable')
            for tag in ('m1','m2','w2','w4'):
                check(ask(items[tag])[0]['status']=='unverified')
            partial,_=ask(graph)
            check(partial['status']=='unverified' and set(partial['data']['facts'])=={'current','counter'})
            check(ask(counter)[1]==[] and ask(graph,'contradictory_conditions')[1]==[])
        for road in ('outer','short'):
            for clear in (True,False):
                out,ops=ask(travel(road,clear))
                if side==road+'1':
                    check(out['status']=='unavailable')
                elif clear:
                    check(out['status']=='ok' and 'route' in ops)
                else:
                    check(out['status']=='inapplicable' and ops==['member'])
    current=deepcopy(original)
    for issue in ('speed','speed_conflict','distance','distance_conflict'):
        fixture=source(W/'fixture.json')
        if issue=='speed':
            del fixture['rules']['speed_u_per_s']
        elif issue=='speed_conflict':
            fixture['rules']['speed_u_per_s']=True
        elif issue=='distance':
            del fixture['layouts']['G1']['outer_u']
        else:
            fixture['layouts']['G1']['outer_u']=False
        status='conflict' if issue.endswith('conflict') else 'unverified'
        out,_=ask(items['w0'])
        check(out['status']==status and 'derived' not in out['data'])
        pair,_=ask(items['w1'])
        if issue.startswith('speed'):
            check(out['data']['facts']['distance']['value']==84)
            check(pair['status']=='ok' and ask(items['m1'])[0]['status']=='ok')
        else:
            check(pair['status']==status and pair['data']['facts']['right']['value']==100)
        for tag in ('w2','w4','w5'):
            out,_=ask(items[tag])
            check(out['status']==status and out['data']['facts']=={'ready_ms':1512000})
    fixture=source(W/'fixture.json')
    check(ask(items['w5'])[0]==reply(items['w5']))
    print('两册显示词变化',count,'次。固定登记、配对、封路、反例及原件缺项分别重验')


def position_test(items):
    # 回位视图只在有实际词条依据的课堂请求中使用。其他领域仍须另核完整的业务版本。
    for q in (items['w2'],items['w4'],items['w5'],items['m1'],items['h1'],
              dict(items['w1'],return_to=None),dict(items['w3'],return_to=None)):
        out,t=invoke(q)
        check(position66(q,out,receipt=t) is None)
        mark=frozen(q,'class',None)
        check(reopen(mark,q,'class',None)==dict(status='refresh_scope'))
        check(reopen(mark,q,'class',None,REVOKE)==dict(status='unavailable'))
    for key,scenario in (('w0','speed_missing'),('w1','right_missing'),('w3','counter_hidden'),
                         ('w3','counter_no_protocol'),('w3','contradictory_conditions')):
        q=items[key]
        old,t=invoke(q)
        prior=position66(q,old,receipt=t)
        mark=frozen(q,'class',prior)
        check(reopen(mark,q,'class',prior)['status']=='ok')
        check(reopen(mark,q,'class',None)==dict(status='refresh_scope'))
        now,k=invoke(q,scenario)
        current=position66(q,now,scenario,receipt=k)
        check(now!=old and current!=prior)
        check(reopen(mark,q,'class',current,scenario)==dict(status='refresh_scope'))
        if scenario in ('counter_hidden','counter_no_protocol'):
            check(prior['counter'] and current['counter'] is None)
        other=dict(q,request='same')
        response,key2=invoke(other)
        check(position66(other,response,receipt=key2)==prior)
    f=runpy.run_path(str(HERE/'12F.py'))
    a=f['lesson']('A')
    raw=a['origin']()
    q=items['w3']
    one,k=f['invoke'](q)
    view=f['position66'](q,one,receipt=k)
    raw['routeMembers'].reverse()
    context=a['origin'].__globals__
    a['origin']=context['origin']=lambda:deepcopy(raw)
    two,t=f['invoke'](q)
    moved=f['position66'](q,two,receipt=t)
    check(one==two and view['layout']!=moved['layout'])
    check(f['reopen'](f['frozen'](q,'class',view),q,'class',moved)['status']=='refresh_scope')
    print('原词回位仅用有据视图。七个域外请求、五项答复变化和同答换件逐一核验')


def mixed_test(items):
    # 单独的课堂副本。A 的布局规则与 F 的原局记录分别改，一次只读一个冻结版本。
    f=runpy.run_path(str(HERE/'12F.py'))
    a=f['lesson']('A')
    t=a['origin'].__globals__
    old=t['read']
    base=old(W/'fixture.json')
    fixture=deepcopy(base)
    t['read']=lambda p:deepcopy(fixture) if p.name=='fixture.json' else old(p)
    raw=a['origin']()
    t['origin']=a['origin']=lambda:deepcopy(raw)
    fc=f['invoke'].__globals__
    origin_load=fc['load']
    track=deepcopy(base)
    fc['load']=lambda p:deepcopy(track) if p.name=='fixture.json' else origin_load(p)
    def take(q,g=''):
        out,token=f['invoke'](q,g)
        audit(q,out)
        return out, f['read66'](q,out,g,receipt=token) if token else {}
    fields=('rounding','party','endpoint','motion','speed_u_per_s','preparation_ms')
    for absent in fields:
        for bad in fields:
            if absent==bad:
                continue
            fixture=deepcopy(base)
            rules=fixture['rules']
            del rules[absent]
            rules[bad]=False
            for key in ('w0','w1','w2','w3','w4','w5','m1','m2','m3','m4'):
                out,e=take(items[key])
                scan=e['layout_scan']
                if key in ('w1','w3','m1'):
                    check(out['status']=='ok' and all('/rules' not in z['reads'] for z in scan['events']))
                    continue
                check(out['status']=='conflict')
                check(out['data']['gap']==sorted(['rules.'+absent,'rules.'+bad]))
                check({(v['field'],v['status']) for v in out['data']['items']}==
                      {('G1.outer.rules.'+absent,'unverified'),('G1.outer.rules.'+bad,'conflict')})
                check({v['source'] for v in scan['issues']}=={'/rules/'+absent,'/rules/'+bad})
    out,e=take(items['w0'],'speed_missing')
    check(out['data']['gap']=='speed' and 'items' not in out['data'])
    check(all('/rules' not in z['reads'] for z in e['layout_scan']['events']))
    for key in ('m5','m6'):
        out,e=take(items[key])
        check(out['status']=='conflict' and tactic_gap(items[key]['query']) in out['data']['gap'])
    fixture=deepcopy(base)
    fixture['layouts']['G1']['outer_u']=95
    fixture['rules']['speed_u_per_s']=3
    road=dict(route='outer',terrain=ref('TerrainType','road'),clear=True,party=4,same_speed=True)
    context=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),at_ms=1512000,
                 scenario_mode='hypothetical',state=road)
    travel=dict(items['h1'],request='travel',ref=ref('GameRule','outer1'),
                query=dict(mode='evaluate',field='route.travel_ms',context=context))
    check(take(travel)[0]['data']['hypothesis']['duration']['value']==31667)
    check(take(items['w0'])[0]['data']['derived']['duration']['value']==31667)
    check(take(items['w4'])[0]['data']['derived']['margin']['value']==16333)
    print('六项规则两两缺错互换，十问合计 300 次。另验整件未取、战术独立缺件及 95÷3')
    fixture=deepcopy(base)
    for length in (0,None,84):
        fixture['layouts']['G1']['outer_u']=length
        for key in ('w2','w4','w5','m2','m3','m4','m5','m6'):
            for mode in ('current','historical'):
                req=deepcopy(items[key])
                for side in req['scopes']:
                    side['read_mode']=mode
                answers=[]
                for when,g in ((None,''),(1512001,''),(1512000,'known_after_cut'),
                               (1511999,'missing_group_ready'),(1512000,'missing_formation')):
                    track['match']['ready_ms']=when
                    out,e=take(req,g)
                    check(e['readiness']['status']=='unverified')
                    if key!='w4':
                        check(not any(x['op'] in ('layout','route')
                                      for x in e.get('layout_scan',{}).get('events',[])))
                    answers.append(stable(out))
                check(len(set(answers))==1)
                track['match']['ready_ms']=False
                out,e=take(req)
                check(out['status']=='conflict' and any(i['field']=='FG-01.match.ready_ms' and
                      i['status']=='conflict' for i in out['data']['items']))
                check(stable(take(req,'known_after_cut')[0])==answers[0])
                check(take(req,'revoke_left')[0]['status']=='unavailable')
    track['match']['ready_ms']=1511999
    for key in ('w2','w4','w5','m2'):
        out,e=take(items[key])
        for p in out['proof']:
            if p['track']=='observed':
                check(p['at_ms']==p['known_ms']==(1512000 if p['ref']['id']=='choice35' else 1511999))
    print('三种布局、八问、现行与历史共 48 组。每组五种视野内无值同答，另核错时、撤权与独立的 35 时刻')
    q=dict(items['w3'],page_size=1)
    first,ev=take(q)
    later=dict(q,cursor=first['next'])
    second,ev2=take(later)
    check(first['next'] and second['next'] is None and take(later)[0]==second)
    for out,edge,kind,proof in ((first,ev,'requires','layout1'),(second,ev2,'counter','counter')):
        check(edge['graph_scan']['visible']==[kind] and edge['hits']==1)
        check([p['ref']['id'] for p in out['proof']]==['clause',proof])
    for g in ('counter_hidden','requires_hidden','counter_no_protocol','contradictory_conditions'):
        check(take(later,g)[0]['status']=='refresh_scope')
    check(take(later,'revoke_left')[0]['status']=='unavailable')
    for g,visible in (('counter_hidden','requires'),('requires_hidden','counter')):
        out,e=take(q,g)
        check(e['graph_scan']['visible']==[visible] and out['next'] is None)
    empty=dict(q,query=dict(q['query'],direction='in'))
    out,e=take(empty)
    check(e['graph_scan']['visible']==[] and out['next'] is None)
    raw['routeMembers'].reverse()
    check(take(later)[0]['status']=='refresh_scope')
    print('图谱首尾两页均按当页取证。读尽、撤项、改原行、改条件、空页与读权中断逐次复查')


def bounds_test(items):
    # 源记录、规则计算、已存例证三个判断逐个以原件副本重做。
    f=runpy.run_path(str(HERE/'12F.py'))
    a=f['lesson']('A')
    ctx=a['origin'].__globals__
    original=a['origin']()
    raw=deepcopy(original)
    rd=ctx['read']
    base=rd(W/'fixture.json')
    fixture=deepcopy(base)
    ctx['origin']=a['origin']=lambda:deepcopy(raw)
    ctx['read']=lambda p:deepcopy(fixture) if p.name=='fixture.json' else rd(p)
    def take(q,g=''):
        out,token=f['invoke'](q,g)
        audit(q,out)
        return out,f['read66'](q,out,g,receipt=token) if token else {}
    limit=2**63-1
    for value,expected in [('missing','unverified'),(None,'unverified'),(-1,'conflict'),
                          (0,'conflict'),(False,'conflict'),(True,'conflict'),(0.5,'conflict'),
                          ('1','conflict'),(limit+1,'conflict')]:
        fixture=deepcopy(base)
        if value=='missing':
            del fixture['layouts']['G1']['outer_u']
        else:
            fixture['layouts']['G1']['outer_u']=value
        fixture['rules'].update(party=3,speed_u_per_s=0)
        for key in ('w0','w1','w2','w3','w4','w5','m1','m2','m3','m4'):
            out,e=take(items[key])
            check(out['status']==expected)
            events=e['layout_scan']['events']
            check(all('/rules' not in event['reads'] for event in events))
            read=next(event['reads']['/layouts/G1/outer_u'] for event in events
                      if '/layouts/G1/outer_u' in event['reads'])
            check(read['present']==(value!='missing'))
            if key=='w1':
                check(out['data']['facts']=={'right':quantity(100,'illustrative_distance')})
            if key=='w3':
                check(set(out['data']['facts'])=={'current','counter'})
    for broken in [None,[],False,{},'bad']:
        for side in (False,True):
            fixture=deepcopy(base)
            if side:
                fixture['layouts']['G1']=broken
            else:
                fixture['layouts']=broken
            out,e=take(items['w1'])
            check(out['status']==('unverified' if broken is None or broken=={} else 'conflict'))
            check(set(out['data']['facts'])==({'right'} if side else set()))
    print('九类缺距或错距叠加规则问题各十问，均未读规则。另查总表和单侧十种异常')
    fixture=deepcopy(base)
    for value in (1,84,limit):
        fixture['layouts']['G1']['outer_u']=value
        fixture['rules']['speed_u_per_s']=limit if value==limit else 2
        out,e=take(items['w0'])
        check(out['data']['derived']['duration']['value']==(1000 if value==limit else value*500))
    for value in (0,True,limit+1):
        fixture['rules']['speed_u_per_s']=value
        out,e=take(items['w0'])
        check(out['status']=='conflict' and out['data']['facts']['distance']['value']==limit)
    fixture['rules']['speed_u_per_s']=999
    for key in ('w0','w1','w2','w3','w4','w5','m1','m2','m3','m4','m5','m6'):
        req=items[key]
        out,e=take(req)
        scan=e['layout_scan']
        if key in ('w1','w3','m1'):
            check('calculations' not in scan and out['status']=='ok')
            if key=='w1':
                check(out['data']['derived']['delta']['value']==100-limit)
        else:
            check(out['status']=='unverified' and 'duration_out_of_range' in out['data']['gap'])
            calc,=scan['calculations']
            check(calc['issues']==['duration_out_of_range'] and calc['blocked']==calc['required'][1:])
            check(all(v is None for v in calc['results'].values()))
            check('derived' not in out['data'] and 'hypothesis' not in out['data'])
            if key=='w0':
                check(out['data']['facts']['distance']['value']==limit)
            if key=='w5':
                check(all(x['consumer']!='replacement' for x in scan['uses']))
        check(take(req,'revoke_left')[0]['status']=='unavailable')
    fixture['rules']['speed_u_per_s']=1000
    for key in ('w2','w4','w5','m2','m3','m4'):
        out,e=take(items[key])
        calc=e['layout_scan']['calculations'][0]
        check(out['status']=='ok' and calc['results']['duration_ms']==limit)
        check('arrival_ms' not in calc['required'] and not calc['issues'])
    for key in ('w4','w5','m3'):
        req=deepcopy(items[key])
        req['query']['deadline_ms']=1511999
        out,e=take(req)
        check(e['layout_scan']['calculations'][0]['results']['margin_ms']==-limit-1)
        req['query']['deadline_ms']-=1
        out,e=take(req)
        check(out['data']['gap']=='margin_out_of_range')
        if key=='w4':
            check(out['data']['derived']==dict(latest_ms=1511998-limit))
        elif key=='m3':
            check(out['data']['derived']==dict(M=dict(duration=quantity(limit))))
        else:
            check('hypothesis' not in out['data'])
        req['query']['deadline_ms']=limit+1
        check(take(req)[0]['status']=='invalid_request')
    print('原值、乘法中间量、耗时、最迟启动与余量逐层查界。耗时合格时无关的到达溢出不阻断')
    fixture=deepcopy(base)
    whole=deepcopy(items['w5'])
    whole['query'].update(mode='ruleset',replace=[dict(field='bundle',to=ref('Recording','book2'),
                                                    **{'from':ref('Recording','book1')})])
    for src in (items['w5'],whole):
        req=deepcopy(src)
        req['query']['deadline_ms']=0
        fixture['layouts']['G2']['outer_u']=limit
        for speed in (999,1000):
            fixture['rules']['speed_u_per_s']=speed
            out,e=take(req)
            hypothesis=out['data']['hypothesis']
            check(out['status']=='unverified' and hypothesis['outer']['value']==limit)
            check(set(hypothesis)==({'outer'} if speed==999 else {'outer','duration'}))
            check([c['consumer'] for c in e['layout_scan']['calculations']]==['baseline','replacement'])
            check(take(req,'revoke_right')[0]['status']=='unavailable')
        fixture['rules']['speed_u_per_s']=limit
        out,e=take(req,'double_right_speed')
        if src is whole:
            check(out['data']['gap']=='speed_out_of_range' and
                  set(out['data']['hypothesis'])=={'outer'})
        else:
            check(out['status']=='ok' and out['data']['hypothesis']['duration']['value']==1000)
    for road in ('outer','short'):
        fixture['layouts']['G1'][road+'_u']=limit
        fixture['rules']['speed_u_per_s']=999
        state=dict(route=road,terrain=ref('TerrainType','road'),clear=True,party=4,same_speed=True)
        context=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),at_ms=limit,
                     scenario_mode='hypothetical',state=state)
        req=dict(items['h1'],request='travel',ref=ref('GameRule',road+'1'),
                 query=dict(mode='evaluate',field='route.travel_ms',context=context))
        out,e=take(req)
        check(out['data']==dict(gap='duration_out_of_range'))
        check(e['layout_scan']['calculations'][0]['issues']==['duration_out_of_range'])
        state['clear']=False
        out,e=take(req)
        check(out['status']=='inapplicable' and 'calculations' not in e['layout_scan'])
        state['clear']=True
        fixture['rules']['speed_u_per_s']=1000
        check(take(req)[0]['data']['hypothesis']['duration']==quantity(limit))
    fixture=deepcopy(base)
    source=case_messages()[1:4]
    for case in ('distance','same_duration','order','speed','restored'):
        fixture=deepcopy(base)
        raw=deepcopy(original)
        if case=='distance':
            fixture['layouts']['G1']['outer_u']=85
        if case=='same_duration':
            fixture['layouts']['G1']['outer_u']=168
            fixture['rules']['speed_u_per_s']=4
        if case=='order':
            raw['routeMembers'].reverse()
        if case=='speed':
            fixture['rules']['speed_u_per_s']=3
        values=[take(v['request'],v['given'])[0] for v in source]
        check(bool(values[0]['data']['cases'])==(case=='restored'))
        check(all(v['status']==('ok' if case=='restored' else 'refresh_scope') for v in values[1:]))
    print('替换倍速、换距、近路与封路各查实取。旧案例遇同耗时异料、原行移动、距离或速度变化均停用，恢复后重取')


if __name__=='__main__':
    entries=replay()
    resume_test()
    edge_tests(entries)
    editions()
    session_tests(entries)
    partial_test()
    teaching()
    rooms_test()
    dictionary_test(entries)
    stats_test()
    routes_test()
    compound(entries)
    misbound(entries)
    rights_test(entries)
    observation_test()
    ferry_test(entries)
    side_test(entries)
    research_test(entries)
    control_test(entries)
    correction_test(entries)

    name_checks(entries)
    name_pages_test(entries)
    directory_evidence_test(entries)
    mode_test()
    fixed_test(entries)
    position_test(entries)
    mixed_test(entries)
    bounds_test(entries)
